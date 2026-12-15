import { useEffect, useMemo, useRef, useState } from "react";
import type { Square } from "chess.js";
import { ArrowLeft, BookOpen, Check, ChevronRight, CircleHelp, Lightbulb, Play, RotateCcw, Undo2 } from "lucide-react";
import { useApp } from "../lib/app";
import { closestLines, lineLabel, playerMoveCount, playerMovesIn } from "../lib/catalog";
import { positionAt } from "../lib/learning";
import { MAX_RESPONSE_MS, gradeExplanation } from "../lib/grading";
import { clearProgress, saveProgress } from "../lib/progress";
import { firstReviewWhen } from "../lib/memory";
import { leaveReview, playerTimeZone, practiceRequest, type Corrections, type Grade, type RepertoireLine, type Session, type Side } from "../lib/practiceApi";
import { PositionBar } from "./PositionBar";
import { ChessBoard } from "./ChessBoard";
import { LineTitle, fmtDate, plural, sideName } from "./common";

const promotions = { q: "Queen", r: "Rook", b: "Bishop", n: "Knight" } as const;
const gradeClass: Record<Grade, string> = { Again: "g1", Hard: "g2", Good: "g3", Easy: "g4" };

/** A running Learning or Repeating session against the backend. */
export function LessonPage({ initial, withoutHints = false, onExit }: {
  initial: Session; withoutHints?: boolean; onExit: (hash: string) => void;
}) {
  const { lineById, families, repertoire, progress, startLearning, startReview, nextInOpening, refreshRepertoire, markLearned, showToast, go } = useApp();
  const learning = initial.mode !== "repeating";
  const [session, setSession] = useState(initial);
  const line = lineById.get(session.line_id);
  const family = families.find((item) => item.name === line?.opening_family);
  const [selected, setSelected] = useState<Square | null>(null);
  const [promotion, setPromotion] = useState("");
  const [busy, setBusy] = useState(false);
  const [pendingFinalMove, setPendingFinalMove] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<{ text: string; tone: "" | "ok" | "bad" }>(() =>
    learning && initial.move_index > 0 && progress[initial.line_id] ? { text: "Welcome back. You're continuing where you left off.", tone: "ok" } : { text: "", tone: "" });
  const [mistakes, setMistakes] = useState(0);
  const [hintMove, setHintMove] = useState<string | null>(null);   // Learning without hints: the move after a mistake
  const [retrying, setRetrying] = useState(false);   // Repeating: a wrong attempt waits for its one retry
  const [shake, setShake] = useState(0);
  const [variationChange, setVariationChange] = useState(0);
  const [reviewAfter, setReviewAfter] = useState<RepertoireLine | null>();
  const [learnedLine, setLearnedLine] = useState<RepertoireLine | null>(null);   // Learning: the saved first review
  const before = useRef(repertoire?.lines.find((item) => item.line_id === initial.line_id));

  const shown = session.move_index;
  const finished = session.status === "complete";
  const game = useMemo(() => {
    const position = positionAt(session.played_moves, shown);
    if (pendingFinalMove) position.move(pendingFinalMove);
    return position;
  }, [session.played_moves, shown, pendingFinalMove]);
  const yourTurn = !finished && !pendingFinalMove;
  // Repeating: leave the review when the page goes away (grading record, section 4.2). The backend grades it
  // Again if a wrong attempt waits for its retry and discards it otherwise. The check waits a tick so that
  // React's development remount does not leave a review that is still on screen.
  const activeReview = useRef<string | null>(null);
  activeReview.current = !learning && !finished ? session.session_id : null;
  const mounted = useRef(false);
  useEffect(() => {
    mounted.current = true;
    const leave = () => { if (activeReview.current) leaveReview(activeReview.current); activeReview.current = null; };
    window.addEventListener("pagehide", leave);
    return () => {
      mounted.current = false;
      window.removeEventListener("pagehide", leave);
      setTimeout(() => { if (!mounted.current) leave(); }, 0);
    };
  }, []);
  // Move timing for grading (grading record, section 3.3): the clock starts when the player's position is ready.
  // A wrong attempt does not restart it, because only each move's first attempt is graded.
  const turnStartedAt = useRef(performance.now());
  useEffect(() => { if (yourTurn) turnStartedAt.current = performance.now(); }, [yourTurn, shown]);
  const guided = learning && !withoutHints;
  const hint = guided ? session.hint : hintMove;
  const legalMoves = useMemo(() => game.moves({ verbose: true }), [game]);
  const branchLines = guided && family ? family.lines.filter((candidate) => {
    const moves = candidate.moves_uci.split(" ");
    return moves.length > shown && session.played_moves.every((move, index) => moves[index] === move);
  }) : [];
  const branchMoves = [...new Set(branchLines.map((candidate) => candidate.moves_uci.split(" ")[shown]))];
  const hasChoice = branchMoves.length > 1;
  const visibleMoves = hasChoice ? branchMoves : hint ? [hint] : [];
  const arrows = yourTurn ? visibleMoves.map((move) => ({
    from: move.slice(0, 2) as Square, to: move.slice(2, 4) as Square, promotion: move[4],
  })) : [];
  const allowedMoves = hintMove ? legalMoves.filter((move) => move.lan === hintMove) : legalMoves;
  const nextSan = useMemo(() => {
    if (!hint) return null;
    try { return positionAt(session.played_moves, session.move_index).move(hint).san; } catch { return hint; }
  }, [hint, session]);
  const lastMove = game.history({ verbose: true }).at(-1);
  const side = session.side ?? "white";
  const total = session.total_plies;
  // Progress counts the player's own moves: 4 for a 7-half-move line as White, 3 as Black.
  const movesDone = playerMovesIn(shown, side);
  const movesTotal = playerMovesIn(total, side);
  const firstPlayerPly = side === "black" ? 1 : 0;
  const lastPlayedPly = session.move_index - 1;
  const previousPlayerPly = side === "both" || lastPlayedPly % 2 === firstPlayerPly ? lastPlayedPly : lastPlayedPly - 1;

  const closest = useMemo(() => line && family ? closestLines(line, family.lines) : [], [line, family]);
  const nextLine = closest.find((item) => !item.line.learned && item.line.line_id !== session.line_id)?.line;

  async function submit(move: string) {
    if (!yourTurn || busy || !allowedMoves.some((candidate) => candidate.lan === move)) return;
    const previous = session.move_index;
    // Confirm the final player move on the server while showing it on the board.
    const remaining = total - previous;
    if ((remaining === 1 || (side !== "both" && remaining === 2)) &&
        move === line?.moves_uci.split(" ")[previous]) {
      setPendingFinalMove(move);
    }
    setBusy(true);
    setSelected(null);
    setPromotion("");
    try {
      const responseTime = Math.min(MAX_RESPONSE_MS, Math.round(performance.now() - turnStartedAt.current));
      let active = session;
      if (guided && move !== session.hint) {
        const branch = branchLines.find((candidate) => candidate.moves_uci.split(" ")[previous] === move);
        if (branch) {
          active = await practiceRequest<Session>("learning", {
            line_id: branch.line_id, side: session.side,
            ...(previous ? { resume_at: previous } : {}), ...playerTimeZone(),
          });
          setSession(active);
        }
      }
      const next = await practiceRequest<Session>("move", {
        session_id: active.session_id, move_index: previous, move_uci: move, response_time_ms: responseTime,
      });
      setPendingFinalMove(null);
      setSession(next);
      if (next.correct) {
        const changedLine = active.line_id !== session.line_id ? lineById.get(active.line_id) : undefined;
        if (changedLine) setVariationChange((count) => count + 1);
        setHintMove(null);
        setRetrying(false);
        setFeedback(mistakes && !learning && next.status !== "complete" ? { text: "Good, keep going.", tone: "ok" } : { text: "", tone: "" });
        if (learning && next.status === "play") {
          saveProgress(next.line_id, { ply: next.move_index, total: next.total_plies, side, at: Date.now(), withoutHints });
        }
        if (next.status === "complete") await complete(next);
      } else {
        wrongMove(next);
        if (next.status === "complete") await complete(next);
      }
    } catch (failure) {
      showToast((failure as Error).message);
    } finally {
      setPendingFinalMove(null);
      setBusy(false);
    }
  }

  function wrongMove(next: Session) {
    setShake((count) => count + 1);
    const count = mistakes + 1;
    if (guided) setFeedback({ text: "Try a move shown on the board.", tone: "bad" });
    else if (learning) {
      setHintMove(next.hint ?? null);
      setFeedback({ text: "Follow the arrow to continue.", tone: "bad" });
    } else if (next.status === "complete") {
      setFeedback({ text: "Review ended. The right moves are shown beside the board.", tone: "bad" });
    } else {
      // Repeating gives no hint: one more unaided try (grading record, section 4.1).
      if (!retrying) setMistakes(count);
      setRetrying(true);
      setFeedback({ text: "Not this move. One more try.", tone: "bad" });
      return;
    }
    setMistakes(count);
  }

  async function complete(done: Session) {
    if (learning) {
      clearProgress(done.line_id);
      if (!withoutHints) {
        markLearned(done.line_id);
        const completedLine = lineById.get(done.line_id);
        showToast(`Added to your repertoire: ${completedLine ? lineLabel(completedLine) : done.name}`);
        const fresh = await refreshRepertoire();
        setLearnedLine(fresh?.lines.find((item) => item.line_id === done.line_id) ?? null);
      }
    } else {
      const fresh = await refreshRepertoire();
      setReviewAfter(fresh?.lines.find((item) => item.line_id === done.line_id) ?? null);
    }
  }

  /** Repeating: "I don't remember" ends the review as Again and shows the corrections. */
  async function giveUp() {
    if (busy) return;
    setBusy(true);
    setSelected(null);
    try {
      const done = await practiceRequest<Session>("review/give-up", { session_id: session.session_id });
      setSession(done);
      setFeedback({ text: "", tone: "" });
      await complete(done);
    } catch (failure) {
      showToast((failure as Error).message);
    } finally {
      setBusy(false);
    }
  }

  /** Repeating: play the review that just ended again, as practice that leaves the schedule alone. */
  async function replay() {
    setBusy(true);
    try {
      const next = await practiceRequest<Session>("review/replay", { session_id: session.session_id });
      setSession(next);
      setMistakes(0);
      setRetrying(false);
      setReviewAfter(undefined);
      setFeedback({ text: "Practice: this replay does not change your schedule.", tone: "" });
    } catch (failure) {
      showToast((failure as Error).message);
    } finally {
      setBusy(false);
    }
  }

  /** Leave the screen; a running review is left first so the player hears how it was saved. */
  async function exit(hash: string) {
    const running = activeReview.current;
    if (running) {
      activeReview.current = null;
      try {
        const left = await practiceRequest<{ status: string }>("review/abandon", { session_id: running });
        if (left.status === "closed") showToast("You left after a wrong move, so the review was saved as Again.");
      } catch { /* the review is gone already */ }
    }
    onExit(hash);
  }

  function attemptMove(from: Square, to: Square) {
    const candidates = allowedMoves.filter((move) => move.from === from && move.to === to);
    if (candidates.length > 1) setPromotion(from + to);
    else if (candidates.length === 1) void submit(candidates[0].lan);
  }

  async function replayLearning(replayFrom?: number, hideHints = withoutHints) {
    setBusy(true);
    try {
      await startLearning(session.line_id, { restart: replayFrom === undefined, replayFrom, withoutHints: hideHints });
    } finally {
      setBusy(false);
    }
  }
  function clickSquare(square: Square) {
    if (!yourTurn || busy) return;
    const piece = game.get(square);
    if (piece?.color === game.turn()) setSelected(selected === square || !allowedMoves.some((move) => move.from === square) ? null : square);
    else if (selected) attemptMove(selected, square);
  }

  const endedEarly = finished && session.corrections?.ended_at != null;
  const status = endedEarly ? "Review ended." : finished ? "Line complete." : pendingFinalMove ? "Finishing line…"
    : `${game.turn() === "w" ? "White" : "Black"} to move. ${hasChoice ? (selected && arrows.some(move => move.from === selected) ? "Follow an arrow or pick another marked piece." : "Pick a piece with a teal dot.") : hint ? "Follow the arrow." : "Recall the move."}`;
  // A review shows the opening only; the line's name would tell which branch comes next (R28). It shows on the result.
  const fullTitle = line ? (lineLabel(line) === "Main line" ? line.opening_family : `${line.opening_family}: ${lineLabel(line)}`) : session.name ?? "";
  const title = !learning && !finished ? session.opening ?? line?.opening_family ?? "" : fullTitle;
  const queue = initial.queue;

  let panel;
  if (finished && learning) {
    panel = <div className="card learning-complete">
      <div className="learning-complete-header">
        <div className="done-icon" aria-hidden="true"><Check size={22} /></div>
        <div><h2>{withoutHints ? "Practice complete" : "Line learned"}</h2>
          <p className="muted">{line ? <>{line.opening_family}: <LineTitle line={line} /></> : session.name}</p></div>
      </div>
      <div className="completion-review">
        <span>{withoutHints ? "Review schedule" : "Next review"}</span>
        <strong>{withoutHints ? "Unchanged by practice"
          : !learnedLine ? "Schedule unavailable"
          : Date.parse(learnedLine.next_review_at) > Date.now()
            ? firstReviewWhen(Date.parse(learnedLine.next_review_at), Date.now())
            : "Ready to review"}</strong>
      </div>
      <div className="done-actions">
        {nextLine && <button className="btn primary full" disabled={busy} onClick={() => void startLearning(nextLine.line_id)}><Play size={16} /><span>Learn next: <LineTitle line={nextLine} /></span></button>}
        <button className="btn ghost full" disabled={busy} onClick={() => void replayLearning(undefined, true)}><RotateCcw size={16} /> Practise without hints</button>
        <button className="btn quiet full" onClick={() => onExit(`#/family/${encodeURIComponent(line?.opening_family ?? "")}`)}>Back to {line?.opening_family ?? "openings"}</button>
      </div></div>;
  } else if (finished && session.practice) {
    panel = <div className="card"><p className="eyebrow">PRACTICE · NOT GRADED</p>
      <h2>{endedEarly ? "Practice ended" : "Practice complete"}</h2>
      <p className="muted">{title}</p>
      {session.grading && <p className="muted" style={{ margin: "12px 0 0", fontSize: 14 }}>{gradeExplanation(session.grading)}</p>}
      <p className="muted small">A replay right after a review is practice: your schedule is unchanged.</p>
      {session.corrections && <CorrectionList corrections={session.corrections} side={side} />}
      <div className="done-actions">
        <button className="btn primary full" disabled={busy} onClick={() => void replay()}><RotateCcw size={16} /> Play it again</button>
        <button className="btn ghost full" onClick={() => void startReview()}><Play size={16} /> Next review</button>
        <button className="btn quiet full" onClick={() => onExit("#/review")}>Done</button>
      </div></div>;
  } else if (finished) {
    const grade = session.fsrs_rating ?? "Again";
    const after = reviewAfter;
    const passBefore = before.current?.pass_chance;
    panel = <div className="card"><p className="eyebrow">REVIEW SAVED</p>
      <h2>{endedEarly ? "Review ended" : after?.reviews.length === 1 ? "First test complete" : "Review complete"}</h2>
      <p className="muted">{title}</p>
      {session.route && <p className="muted small">Played in another move order: {session.route}</p>}
      <>
        <span className={`grade ${gradeClass[grade]}`}>{grade}</span>
        <p className="muted" style={{ margin: "12px 0 0", fontSize: 14 }}>{session.grading
          ? gradeExplanation(session.grading)
          : `This review was graded ${grade}.`}</p>
        {session.corrections && <CorrectionList corrections={session.corrections} side={side} />}
        <div className="facts">
          <div className="fact"><span>Chance to pass before</span><b>{passBefore == null ? "first test" : `${Math.round(passBefore * 100)}%`}</b></div>
          <div className="fact"><span>Memory strength</span><b>{before.current?.stability_days != null ? `${before.current.stability_days.toFixed(1)} → ` : ""}{after?.stability_days != null ? `${after.stability_days.toFixed(1)} d` : "—"}</b></div>
          <div className="fact"><span>Next review</span><b>{after ? fmtDate(after.next_review_at) : "—"}</b></div>
          <div className="fact"><span>At</span><b>{after ? new Date(after.next_review_at).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" }) : "—"}</b></div>
        </div>
      </>
      {after === undefined && <p className="muted small">Loading updated schedule...</p>}
      {after?.to_relearn && <p className="chip bad" style={{ marginTop: 12 }}>Failed in two reviews in a row: it is now under “To relearn”, and its reviews pause until you relearn it.</p>}
      <div className="done-actions">
        {queue && queue.remaining > 0
          ? <button className="btn primary full" onClick={() => void nextInOpening()}><Play size={16} /> Next line of {session.opening ?? "this opening"} ({queue.remaining} left)</button>
          : <button className="btn primary full" onClick={() => void startReview()}><Play size={16} /> {queue ? "Next opening" : "Next review"}</button>}
        <button className="btn ghost full" disabled={busy} onClick={() => void replay()}><RotateCcw size={16} /> Play it again as practice</button>
        {grade === "Again" && <button className="btn ghost full" onClick={() => go(`#/study/relearn-${session.line_id}`)}><BookOpen size={16} /> Relearn this line</button>}
        <button className="btn quiet full" onClick={() => onExit("#/review")}>Done</button>
      </div></div>;
  } else {
    panel = <div className="card">
      <div className="progress-head"><span>Your progress</span><b>{Math.round(movesDone / movesTotal * 100)}%</b></div>
      <div className="bar"><i style={{ width: `${movesDone / movesTotal * 100}%` }} /></div>
      {!guided && <div className="next-move"><span className="icon">{hintMove ? <Lightbulb size={22} /> : <RotateCcw size={22} />}</span><div>
          <span>{hintMove ? "HINT" : retrying ? "ONE MORE TRY" : "YOUR NEXT MOVE"}</span><h2>{hintMove ? nextSan : "Recall the move"}</h2>
          <small className="muted">{mistakes ? `${plural(mistakes, "mistake")} so far` : "Mistakes: none yet"}</small></div></div>}
      {!learning && <button className="btn ghost full" style={{ marginBottom: 14 }} disabled={busy || !yourTurn} onClick={() => void giveUp()}>
        <CircleHelp size={16} /> I don't remember</button>}
      <h3 style={{ marginBottom: 10 }}>The line so far</h3>
      <div className="moves">{game.history().map((move, index) => <span key={index} className="mv">{index % 2 === 0 && <small>{index / 2 + 1}.</small>}{move}</span>)}
        {shown === 0 && <span className="muted small">No moves yet.</span>}</div>
      {learning && <><hr className="divider" /><span className="muted small">Progress is saved automatically.</span></>}
    </div>;
  }

  return <>
    <button className="back" onClick={() => void exit(learning ? `#/family/${encodeURIComponent(line?.opening_family ?? "")}` : "#/review")}>
      <ArrowLeft size={16} /> {learning ? line?.opening_family ?? "Openings" : "Repeating"}</button>
    <div className="session-head"><div><p className="eyebrow">{guided ? "GUIDED LEARNING" : learning ? "LEARNING · RECALL PRACTICE" : session.practice ? "REPEATING · PRACTICE" : "REPEATING"} · {sideName(side)}</p><h1>{title}</h1></div>
      <span className="badge">{movesDone} / {plural(movesTotal, "move")}</span></div>
    <div className="session">
      <div className="board-col">
        {learning && <div className="lesson-controls" role="group" aria-label="Learning controls">
          <button type="button" className="btn quiet" title="Replay previous move" aria-label="Replay previous move"
            disabled={busy || previousPlayerPly < firstPlayerPly} onClick={() => void replayLearning(previousPlayerPly)}><Undo2 size={18} /></button>
          <button type="button" className="btn quiet" title="Restart lesson" aria-label="Restart lesson"
            disabled={busy || (!finished && session.move_index <= firstPlayerPly)} onClick={() => void replayLearning()}><RotateCcw size={18} /></button>
        </div>}
        {learning && line && <div key={variationChange} className={`current-variation ${variationChange ? "changed" : ""}`}>
          <span>Current variation</span>
          <strong>{line.opening_family}: <LineTitle line={line} /></strong>
        </div>}
        <div className="evaluated-board">
        <PositionBar fen={game.fen()} flipped={side === "black"} drawn={game.isDraw()} />
        <div className="board-frame">
        <ChessBoard fen={game.fen()} flipped={side === "black"} arrows={arrows} lastMove={lastMove} selected={selected} shake={shake}
          disabled={busy || !yourTurn || !!promotion} onSquareClick={clickSquare}
          onPieceDrop={finished ? undefined : (from, to) => { setSelected(null); if (yourTurn && !busy) attemptMove(from, to); }}
          canDrag={(square) => yourTurn && !busy && allowedMoves.some((move) => move.from === square)} /></div></div>
        <p className={`feedback ${feedback.tone}`} role="status">{feedback.text || status}</p>
        {promotion && <div className="row" aria-label="Promotion piece">{Object.entries(promotions).map(([piece, label]) =>
          <button key={piece} className="btn sm ghost" disabled={busy} onClick={() => void submit(promotion + piece)}>{label}</button>)}
          <button className="btn sm quiet" onClick={() => setPromotion("")}>Cancel</button></div>}
      </div>
      <div className="stack">{panel}
        {learning && line && family && <section className="card" aria-label={`Variations of ${family.name}`}>
          <p className="eyebrow">VARIATIONS</p><h2>{family.name}</h2>
          <p className="muted small" style={{ margin: "6px 0 14px" }}>Now learning: <b style={{ color: "var(--accent)" }}><LineTitle line={line} /></b> · {line.eco}</p>
          {closest.length ? <>
            <div className="section-title" style={{ marginTop: 0 }}>Closest to this line <span className="chip plain">{Math.min(8, closest.length)}</span></div>
            <ul className="list scroll">{closest.slice(0, 8).map(({ line: other, shared }) => <li key={other.line_id}>
              <VariationItem lineId={other.line_id} shared={shared} suggested={other === nextLine} /></li>)}</ul>
            {closest.length > 8 && <details className="more"><summary>Other variations <span className="chip plain">{closest.length - 8}</span></summary>
              <ul className="list scroll" style={{ marginTop: 10 }}>{closest.slice(8).map(({ line: other }) => <li key={other.line_id}>
                <VariationItem lineId={other.line_id} suggested={false} /></li>)}</ul></details>}
          </> : <p className="muted small" style={{ margin: 0 }}>This is the only line of this opening.</p>}
        </section>}
      </div>
    </div>
  </>;
}

function VariationItem({ lineId, shared, suggested }: { lineId: number; shared?: number; suggested: boolean }) {
  const { lineById, progress, startLearning } = useApp();
  const line = lineById.get(lineId)!;
  const moves = line.moves_uci.split(" ");
  let detail = plural(playerMoveCount(line), "move");
  if (shared != null && shared < moves.length) {
    const san = positionAt(moves, moves.length).history();
    const ply = shared;
    detail = `branches at ${Math.floor(ply / 2) + 1}${ply % 2 ? "…" : "."} ${san[ply]}`;
  }
  return <button className="item" onClick={() => void startLearning(lineId)}>
    <span className="grow"><b><LineTitle line={line} /></b><small>{line.eco} · {detail}</small></span>
    {line.learned ? <span className="chip"><Check size={12} /> Learned</span> : progress[lineId] ? <span className="chip warn">In progress</span>
      : suggested ? <span className="chip warn">Suggested next</span> : null}
    <ChevronRight size={16} /></button>;
}

/** The corrections after a review (grading record, section 4.1): each missed move, then the untested rest. */
function CorrectionList({ corrections, side }: { corrections: Corrections; side: Side }) {
  const { moves, missed, ended_at } = corrections;
  const san = useMemo(() => positionAt(moves, moves.length).history(), [moves]);
  const label = (ply: number) => `${Math.floor(ply / 2) + 1}${ply % 2 ? "…" : "."} ${san[ply]}`;
  const sanAt = (ply: number, uci: string) => {
    try { return positionAt(moves, ply).move(uci).san; } catch { return uci; }
  };
  // The move the review ended on is among the missed moves; the untested rest follows it.
  const rest = ended_at == null ? [] : moves.slice(ended_at + 1).map((_, offset) => ended_at + 1 + offset);
  const own = (ply: number) => side === "both" || ply % 2 === (side === "black" ? 1 : 0);
  if (!missed.length && !rest.length) return null;
  return <div className="corrections" style={{ marginTop: 14 }}>
    {missed.length > 0 && <>
      <h3 style={{ marginBottom: 8 }}>Moves to remember</h3>
      <ul className="list" style={{ margin: 0 }}>{missed.map((miss) => <li key={miss.move_index} className="small">
        <b>{label(miss.move_index)}</b>
        <span className="muted"> {miss.played.length
          ? `you played ${miss.played.map((uci) => sanAt(miss.move_index, uci)).join(", then ")}`
          : "you did not remember it"}</span></li>)}</ul>
    </>}
    {rest.length > 0 && <>
      <h3 style={{ margin: "14px 0 8px" }}>The rest of the line</h3>
      <div className="moves">{rest.map((ply) => <span key={ply} className={`mv ${own(ply) ? "next" : ""}`}>{label(ply)}</span>)}</div>
    </>}
  </div>;
}
