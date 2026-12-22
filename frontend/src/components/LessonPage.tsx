import { useEffect, useMemo, useRef, useState, type PointerEvent as ReactPointerEvent } from "react";
import type { Square } from "chess.js";
import { ArrowLeft, BookOpen, Check, ChevronRight, ChevronUp, CircleHelp, Lightbulb, Play, RotateCcw, Undo2 } from "lucide-react";
import { useApp } from "../lib/app";
import { closestLines, lineLabel, playerMoveCount, playerMovesIn } from "../lib/catalog";
import { positionAt } from "../lib/learning";
import { MAX_RESPONSE_MS, gradeExplanation } from "../lib/grading";
import { clearProgress, saveProgress } from "../lib/progress";
import { firstReviewWhen, isDue } from "../lib/memory";
import { leaveReview, playerTimeZone, practiceRequest, type Corrections, type Grade, type OpeningLine, type RepertoireLine, type Session, type Side } from "../lib/practiceApi";
import { usesSwipeFeed } from "../lib/platform";
import { arrivedBySwipe, clearArrivedBySwipe, dragOffset, markArrivedBySwipe, swipeOutcome } from "../lib/swipe";
import { forgetSkip, markSkipped, nextDueLine, nextEarlyLine, otherDueCount, pastCard, rememberCard, reviewedThisVisit, type PastCard } from "../lib/reviewQueue";
import { playSound, savedSound } from "../lib/sound";
import { PositionBar } from "./PositionBar";
import { ChessBoard } from "./ChessBoard";
import { ExtendedTag, LineTitle, fmtDate, plural, sideName } from "./common";

const promotions = { q: "Queen", r: "Rook", b: "Bishop", n: "Knight" } as const;
const gradeClass: Record<Grade, string> = { Again: "g1", Hard: "g2", Good: "g3", Easy: "g4" };
const START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
const lineTitle = (line: OpeningLine) => lineLabel(line) === "Main line" ? line.opening_family : `${line.opening_family}: ${lineLabel(line)}`;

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
    learning && initial.move_index > 0 && progress[initial.line_id] ? { text: "Continuing where you left off.", tone: "ok" } : { text: "", tone: "" });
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
  // In the app, a card reached by swiping shows the opening first; the review starts on "Review now".
  const [started, setStarted] = useState(() => !(!learning && usesSwipeFeed() && arrivedBySwipe()));
  const yourTurn = started && !finished && !pendingFinalMove;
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
        if (next.status !== "complete") playSound("move");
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
    playSound("mistake");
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
      playSound(savedSound(done.fsrs_rating ?? "Again"));
      const fresh = await refreshRepertoire();
      setReviewAfter(fresh?.lines.find((item) => item.line_id === done.line_id) ?? null);
    }
  }

  // Repeating in the app works like Reels: each review is a full-screen card. Swipe the card up and the
  // next due opening rises from below. Before the line is finished this skips it without a grade; it
  // stays due and comes back after the others (lib/reviewQueue.ts).
  const feed = !learning && usesSwipeFeed();
  const stage = useRef<HTMLDivElement>(null);
  const [stageHeight, setStageHeight] = useState<number | null>(null);
  const [swipeY, setSwipeY] = useState(0);
  const [swipeState, setSwipeState] = useState<"idle" | "dragging" | "leaving">("idle");
  const swipeStart = useRef<{ x: number; y: number; at: number; id: number } | null>(null);
  const canSwipe = feed && swipeState !== "leaving" && !busy && !pendingFinalMove
    && (!finished || reviewAfter !== undefined);
  // While an opening is reviewed (R19, R20), its lines are played in turn as on the website: swiping up does not
  // skip a line part-way, since the next one starts where it leaves the line just played. Looking back still works.
  const holdLine = !finished && !!initial.queue?.remaining;
  const othersDue = otherDueCount(repertoire?.lines ?? [], Date.now(), session.line_id);
  // Due openings first; once none is left, the feed goes on into early reviews, the soonest due first.
  const nextDue = feed ? nextDueLine(repertoire?.lines ?? [], Date.now(), session.line_id) : null;
  const nextId = nextDue ?? (feed ? nextEarlyLine(repertoire?.lines ?? [], Date.now(), session.line_id) : null);
  const nextIsEarly = nextDue == null && nextId != null;
  const upNext = nextId != null ? lineById.get(nextId) : undefined;
  // Reviewing an opening (R19, R20): swiping up goes on to the opening's next line before any other opening.
  const openingLeft = feed ? initial.queue?.remaining ?? 0 : 0;
  useEffect(() => { if (finished && feed) forgetSkip(session.line_id); }, [finished, feed, session.line_id]);

  // The card fills the screen between its top and the bottom menu.
  useEffect(() => {
    if (!feed) return;
    const fit = () => {
      const top = stage.current?.getBoundingClientRect().top ?? 0;
      const nav = document.querySelector<HTMLElement>(".bottom-nav")?.offsetHeight ?? 0;
      setStageHeight(Math.max(320, window.innerHeight - top - nav));
    };
    fit();
    window.scrollTo({ top: 0 });
    window.addEventListener("resize", fit);
    return () => window.removeEventListener("resize", fit);
  }, [feed]);

  // Swiping down shows the cards left behind earlier in this visit, read-only; `back` counts how far.
  const [back, setBack] = useState(0);
  const viewing = feed && back > 0 ? pastCard(back) : null;
  const earlier = feed ? pastCard(back + 1) : null;

  // The card being left goes into the history, as reviewed or skipped (a skipped one stays due).
  function leaveLiveCard() {
    if (!finished) markSkipped(session.line_id);
    rememberCard({
      lineId: session.line_id, title, side, fen: game.fen(), status: finished ? "reviewed" : "skipped",
      grade: finished ? session.fsrs_rating ?? null : null, nextReviewAt: reviewAfter?.next_review_at ?? null,
    });
  }

  const pause = (ms: number) => new Promise((done) => setTimeout(done, ms));
  async function slide(direction: 1 | -1) {
    setSwipeState("leaving");
    setSwipeY(direction * (stage.current?.clientHeight ?? window.innerHeight));
    playSound("swipe");
    await pause(260);
  }
  function settle() {
    setSwipeState("dragging");   // jump back to the resting place without animating
    setSwipeY(0);
    requestAnimationFrame(() => setSwipeState("idle"));
  }

  async function goNext() {
    if (openingLeft > 0) {
      await slide(-1);
      leaveLiveCard();
      markArrivedBySwipe("up");
      await nextInOpening();
      setSwipeState("idle");
      setSwipeY(0);
      return;
    }
    if (nextId == null) {
      showToast(finished ? "That was the last opening in your repertoire." : "This is the only opening in your repertoire.");
      setSwipeY(0);
      return;
    }
    await slide(-1);
    leaveLiveCard();
    markArrivedBySwipe("up");
    await startReview(nextId);
    setSwipeState("idle");   // only reached when the next review did not start
    setSwipeY(0);
  }

  async function reviewEarlier(lineId: number) {
    await slide(-1);
    leaveLiveCard();
    forgetSkip(lineId);
    clearArrivedBySwipe();   // the player already chose to review it: start straight away
    await startReview(lineId);
    settle();
  }

  async function showEarlier(step: 1 | -1) {
    await slide(step === 1 ? 1 : -1);
    setBack((count) => count + step);
    settle();
  }

  // A drag on a panel that scrolls belongs to the browser, so pointer swipes never see it. Touch events still
  // arrive: a long swipe down that starts with the panel at its top goes back, and one up from its bottom goes on.
  const panelSwipe = useRef({ up: () => {}, down: () => {} });
  panelSwipe.current = {
    up: () => { if (canSwipe && (viewing || !holdLine)) void (viewing ? showEarlier(-1) : goNext()); },
    down: () => { if (canSwipe && earlier) void showEarlier(1); },
  };
  useEffect(() => {
    if (!feed) return;
    let start: { x: number; y: number; atTop: boolean; atBottom: boolean; panel: HTMLElement } | null = null;
    const atTop = (panel: HTMLElement) => panel.scrollTop <= 0;
    const atBottom = (panel: HTMLElement) => panel.scrollTop + panel.clientHeight >= panel.scrollHeight - 1;
    const onStart = (event: TouchEvent) => {
      const panel = (event.target as HTMLElement).closest<HTMLElement>(".reel-stage .reel-panel");
      start = panel && event.touches.length === 1 && panel.scrollHeight > panel.clientHeight + 1
        ? { x: event.touches[0].clientX, y: event.touches[0].clientY, atTop: atTop(panel), atBottom: atBottom(panel), panel } : null;
    };
    const onEnd = (event: TouchEvent) => {
      const began = start;
      start = null;
      const touch = event.changedTouches[0];
      if (!began || !touch) return;
      const dx = touch.clientX - began.x, dy = touch.clientY - began.y;
      if (Math.abs(dy) < 90 || Math.abs(dx) > Math.abs(dy)) return;
      if (dy > 0 && began.atTop && atTop(began.panel)) panelSwipe.current.down();
      else if (dy < 0 && began.atBottom && atBottom(began.panel)) panelSwipe.current.up();
    };
    document.addEventListener("touchstart", onStart, { passive: true });
    document.addEventListener("touchend", onEnd, { passive: true });
    return () => { document.removeEventListener("touchstart", onStart); document.removeEventListener("touchend", onEnd); };
  }, [feed]);

  function swipeDown(event: ReactPointerEvent<HTMLDivElement>) {
    if (!canSwipe || event.pointerType === "mouse") return;
    const target = event.target as HTMLElement;
    // A drag that starts on one of your pieces is a move, never a swipe.
    if (!finished && !viewing && target.closest(".sq.mine")) return;
    // Inside the info panel, a drag scrolls the panel when it has more to show.
    const panelBox = target.closest<HTMLElement>(".reel-panel");
    if (panelBox && panelBox.scrollHeight > panelBox.clientHeight + 1) return;
    swipeStart.current = { x: event.clientX, y: event.clientY, at: performance.now(), id: event.pointerId };
    setSwipeState("dragging");
  }
  function swipeMove(event: ReactPointerEvent<HTMLDivElement>) {
    const start = swipeStart.current;
    if (!start || start.id !== event.pointerId) return;
    const dy = dragOffset(0, event.clientY - start.y).y;
    // Downward drags follow the finger only when there is an earlier card to show.
    setSwipeY(dy > 0 && earlier ? event.clientY - start.y : dy);
  }
  function swipeEnd(event: ReactPointerEvent<HTMLDivElement>) {
    const start = swipeStart.current;
    if (!start || start.id !== event.pointerId) return;
    swipeStart.current = null;
    const box = event.currentTarget.getBoundingClientRect();
    const outcome = event.type === "pointercancel" ? "cancel"
      : swipeOutcome(event.clientX - start.x, event.clientY - start.y, performance.now() - start.at, box.width, box.height);
    if (outcome === "up" && (viewing || !holdLine)) { void (viewing ? showEarlier(-1) : goNext()); return; }
    if (outcome === "down" && earlier) { void showEarlier(1); return; }
    setSwipeState("idle");
    setSwipeY(0);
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
  const status = !started ? "Tap Review now when you're ready." : endedEarly ? "Review ended." : finished ? "Line complete." : pendingFinalMove ? "Finishing line…"
    : `${game.turn() === "w" ? "White" : "Black"} to move. ${hasChoice ? (selected && arrows.some(move => move.from === selected) ? "Follow an arrow or pick another marked piece." : "Pick a piece with a teal dot.") : hint ? "Follow the arrow." : "Recall the move."}`;
  // A review shows the opening only; the line's name would tell which branch comes next (R28). It shows on the result.
  const fullTitle = line ? lineTitle(line) : session.name ?? "";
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
    panel = <div className="card"><p className="eyebrow">Practice · Not graded</p>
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
    panel = <div className="card"><p className="eyebrow">Review saved</p>
      <h2>{endedEarly ? "Review ended" : after?.reviews.length === 1 ? "First test complete" : "Review complete"}</h2>
      <p className="muted">{title}</p>
      {session.route && <p className="muted small">Played in another move order: {session.route}</p>}
      <>
        <div className={`grade-hero ${gradeClass[grade]}`} aria-hidden="true">
          <b>{grade}</b>
          <span>{after ? <>Next review <strong>{fmtDate(after.next_review_at)}</strong></> : "Saving…"}</span>
        </div>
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
          : <button className="btn primary full" onClick={() => void (feed ? goNext() : startReview())}><Play size={16} /> {queue ? "Next opening" : "Next review"}</button>}
        <button className="btn ghost full" disabled={busy} onClick={() => void replay()}><RotateCcw size={16} /> Play it again as practice</button>
        {grade === "Again" && <button className="btn ghost full" onClick={() => go(`#/study/relearn-${session.line_id}`)}><BookOpen size={16} /> Relearn this line</button>}
        <button className="btn quiet full" onClick={() => onExit("#/review")}>Done</button>
      </div></div>;
  } else if (!started) {
    const recallNow = before.current?.recall;
    panel = <div className="card reel-ready"><p className="eyebrow">Ready when you are</p>
      <h2>{plural(movesTotal, "move")} to recall</h2>
      <p className="muted">{recallNow == null ? "Your first recall test of this line." : `About ${Math.round(recallNow * 100)}% chance you still remember it.`} Nothing is timed until you start.</p>
      <button className="btn primary full" onClick={() => setStarted(true)}><Play size={16} /> Review now</button>
    </div>;
  } else {
    panel = <div className="card">
      <div className="progress-head"><span>Your progress</span><b>{Math.round(movesDone / movesTotal * 100)}%</b></div>
      <div className="bar"><i style={{ width: `${movesDone / movesTotal * 100}%` }} /></div>
      {!guided && <div className="next-move"><span className="icon">{hintMove ? <Lightbulb size={22} /> : <RotateCcw size={22} />}</span><div>
          <span>{hintMove ? "Hint" : retrying ? "One more try" : "Your next move"}</span><h2>{hintMove ? nextSan : "Recall the move"}</h2>
          <small className="muted">{mistakes ? `${plural(mistakes, "mistake")} so far` : "Mistakes: none yet"}</small></div></div>}
      {!learning && <button className="btn ghost full" style={{ marginBottom: 16 }} disabled={busy || !yourTurn} onClick={() => void giveUp()}>
        <CircleHelp size={16} /> I don't remember</button>}
      <h3 style={{ marginBottom: 12 }}>The line so far</h3>
      <div className="moves line-strip" ref={(strip) => { if (strip) strip.scrollLeft = strip.scrollWidth; }}>{game.history().map((move, index) => <span key={index} className="mv">{index % 2 === 0 && <small>{index / 2 + 1}.</small>}{move}</span>)}
        {shown === 0 && <span className="muted small">No moves yet.</span>}</div>
      {learning && <><hr className="divider" /><span className="muted small">Progress is saved automatically.</span></>}
    </div>;
  }

  const board = <ChessBoard fen={game.fen()} flipped={side === "black"} arrows={arrows} lastMove={lastMove} selected={selected} shake={shake}
    disabled={busy || !yourTurn || !!promotion} onSquareClick={clickSquare}
    onPieceDrop={finished ? undefined : (from, to) => { setSelected(null); if (yourTurn && !busy) attemptMove(from, to); }}
    canDrag={(square) => yourTurn && !busy && allowedMoves.some((move) => move.from === square)} />;

  if (feed) {
    const hint = openingLeft > 0
      ? (finished ? <><ChevronUp size={16} /> Swipe up for the next line · {plural(openingLeft, "line")} left in this opening</> : `${plural(openingLeft, "more line")} of this opening after this one`)
      : othersDue === 0
      ? (nextIsEarly ? <><ChevronUp size={16} /> {finished ? "Nothing else is due · swipe up to review the next early" : "Swipe up to skip to an early review"}{earlier ? " · down for earlier" : ""}</>
        : finished ? "All caught up. Nothing else is in your repertoire." : "This is the only opening in your repertoire.")
      : <><ChevronUp size={16} /> {finished ? "Swipe up for the next" : "Swipe up to skip"} · {othersDue} more due{earlier ? " · down for earlier" : ""}</>;
    return <div className="reel-stage" ref={stage} style={stageHeight ? { height: stageHeight } : undefined}>
      <div className={`reel-track${swipeState === "dragging" ? " dragging" : ""}`} style={swipeY ? { transform: `translateY(${swipeY}px)` } : undefined}
        onPointerDown={swipeDown} onPointerMove={swipeMove} onPointerUp={swipeEnd} onPointerCancel={swipeEnd}>
        {earlier && <PastReelCard card={earlier} lines={repertoire?.lines ?? []} className="reel-peek-above" />}
        {viewing ? <PastReelCard card={viewing} lines={repertoire?.lines ?? []} onReview={(lineId) => void reviewEarlier(lineId)}
          onExit={() => onExit("#/review")} hasEarlier={!!earlier} />
          : <>
        <section className="reel-card" aria-label={`Review: ${title}`}>
            <div className="reel-top">
              <button className="back" onClick={() => void exit("#/review")}><ArrowLeft size={16} /> Repeating</button>
              <span className="badge">{movesDone} / {plural(movesTotal, "move")}</span>
            </div>
            <p className="eyebrow">Repeating · {sideName(side)}</p>
            <h1>{title}</h1>
            <div className="evaluated-board"><PositionBar fen={game.fen()} flipped={side === "black"} drawn={game.isDraw()} />
            <div className="board-frame">{board}</div></div>
            <p className={`feedback ${feedback.tone}`} role="status">{feedback.text || status}</p>
            {promotion && <div className="row" aria-label="Promotion piece">{Object.entries(promotions).map(([piece, label]) =>
              <button key={piece} className="btn sm ghost" disabled={busy} onClick={() => void submit(promotion + piece)}>{label}</button>)}
              <button className="btn sm quiet" onClick={() => setPromotion("")}>Cancel</button></div>}
            <div className="reel-panel">{panel}</div>
            {hint && <p className="swipe-hint" aria-hidden="true">{hint}</p>}
          </section>
          </>}
        <section className="reel-card reel-peek" aria-hidden="true">
          {back === 1 ? <>
            <p className="eyebrow">NOW · {sideName(side)}</p><h1>{title}</h1>
            <div className="board-frame"><ChessBoard fen={game.fen()} flipped={side === "black"} mini /></div>
          </> : back > 1 && pastCard(back - 1) ? <PastPreview card={pastCard(back - 1)!} />
          : openingLeft > 0 ? <>
            <p className="eyebrow">UP NEXT · {plural(openingLeft, "line")} left · {sideName(side)}</p>
            <h1>{session.opening ?? line?.opening_family}</h1>
            <div className="board-frame"><ChessBoard fen={START_FEN} flipped={side === "black"} mini /></div>
          </> : upNext ? <>
            <p className="eyebrow">{nextIsEarly ? "UP NEXT · EARLY REVIEW" : "UP NEXT"} · {sideName(upNext.family_side)}</p>
            <h1>{upNext.opening_family}</h1>
            <div className="board-frame"><ChessBoard fen={START_FEN} flipped={upNext.family_side === "black"} mini /></div>
          </> : <div className="reel-end"><Check size={28} /><h2>All caught up</h2><p className="muted">Nothing else is due right now.</p></div>}
        </section>
      </div>
    </div>;
  }

  return <>
    <button className="back" onClick={() => void exit(learning ? `#/family/${encodeURIComponent(line?.opening_family ?? "")}` : "#/review")}>
      <ArrowLeft size={16} /> {learning ? line?.opening_family ?? "Openings" : "Repeating"}</button>
    <div className="session-head"><div><p className="eyebrow">{guided ? "Guided learning" : learning ? "Learning · Recall practice" : session.practice ? "Repeating · Practice" : "Repeating"} · {sideName(side)}</p><h1>{title}</h1>
      {learning && line && <ExtendedTag line={line} explain />}</div>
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
        {board}</div></div>
        <p className={`feedback ${feedback.tone}`} role="status">{feedback.text || status}</p>
        {promotion && <div className="row" aria-label="Promotion piece">{Object.entries(promotions).map(([piece, label]) =>
          <button key={piece} className="btn sm ghost" disabled={busy} onClick={() => void submit(promotion + piece)}>{label}</button>)}
          <button className="btn sm quiet" onClick={() => setPromotion("")}>Cancel</button></div>}
      </div>
      <div className="stack">{panel}
        {learning && line && family && <section className="card" aria-label={`Variations of ${family.name}`}>
          <p className="eyebrow">Variations</p><h2>{family.name}</h2>
          <p className="muted small" style={{ margin: "6px 0 14px" }}>Now learning: <b style={{ color: "var(--accent)" }}><LineTitle line={line} /></b> · {line.eco}</p>
          {closest.length ? <>
            <div className="section-title" style={{ marginTop: 0 }}>Closest to this line <span className="chip plain">{Math.min(8, closest.length)}</span></div>
            <ul className="list scroll">{closest.slice(0, 8).map(({ line: other, shared }) => <li key={other.line_id}>
              <VariationItem lineId={other.line_id} shared={shared} suggested={other === nextLine} /></li>)}</ul>
            {closest.length > 8 && <details className="more"><summary>Other variations <span className="chip plain">{closest.length - 8}</span></summary>
              <ul className="list scroll" style={{ marginTop: 12 }}>{closest.slice(8).map(({ line: other }) => <li key={other.line_id}>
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
    <span className="grow"><b><LineTitle line={line} /></b><small>{line.eco} · {detail}</small><ExtendedTag line={line} /></span>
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
  return <div className="corrections" style={{ marginTop: 16 }}>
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

/** A card left behind earlier in this visit, shown read-only when the player swipes down. */
function PastReelCard({ card, lines, className = "", onReview, onExit, hasEarlier = false }: {
  card: PastCard; lines: RepertoireLine[]; className?: string;
  onReview?: (lineId: number) => void; onExit?: () => void; hasEarlier?: boolean;
}) {
  const now = lines.find((item) => item.line_id === card.lineId);
  // Any earlier opening can be reviewed again from its card: a skipped one due or early, a reviewed one early.
  const reviewedSince = card.status === "skipped" && reviewedThisVisit().includes(card.lineId);
  const canReview = card.status === "skipped" && !reviewedSince && !!now;
  const canReviewAgain = !canReview && !!now;
  const stillDue = canReview && isDue(now!, Date.now());
  const nextReview = card.nextReviewAt ?? now?.next_review_at ?? null;
  const label = card.status === "reviewed" ? "Reviewed" : reviewedSince ? "Reviewed since" : "Skipped";
  return <section className={`reel-card reel-past ${className}`} aria-hidden={onReview ? undefined : true}>
    {onExit && <div className="reel-top"><button className="back" onClick={onExit}><ArrowLeft size={16} /> Repeating</button>
      <span className="badge">Earlier</span></div>}
    <p className="eyebrow">Earlier · {label} · {sideName(card.side)}</p>
    <h1>{card.title}</h1>
    <div className="board-frame"><ChessBoard fen={card.fen} flipped={card.side === "black"} mini={!onReview} /></div>
    <div className="reel-past-result">
      {card.grade && <span className={`grade ${gradeClass[card.grade]}`}>{card.grade}</span>}
      <p className="muted">{stillDue ? "Skipped. It is still due and comes back after the others."
        : canReview ? `Skipped. Not due until ${fmtDate(now!.next_review_at)}, but you can review it early.`
        : nextReview ? `Next review ${fmtDate(nextReview)}.` : "Saved."}</p>
      {canReview && onReview && <button className="btn primary" onClick={() => onReview(card.lineId)}><Play size={16} /> Review it now</button>}
      {canReviewAgain && onReview && <button className="btn ghost" onClick={() => onReview(card.lineId)}><RotateCcw size={16} /> Review it again</button>}
    </div>
    {onReview && <p className="swipe-hint"><ChevronUp size={16} /> Swipe up to go back{hasEarlier ? " · down for earlier" : ""}</p>}
  </section>;
}

function PastPreview({ card }: { card: PastCard }) {
  return <>
    <p className="eyebrow">Earlier · {card.status === "reviewed" ? "reviewed" : "skipped"} · {sideName(card.side)}</p>
    <h1>{card.title}</h1>
    <div className="board-frame"><ChessBoard fen={card.fen} flipped={card.side === "black"} mini /></div>
  </>;
}
