import { useEffect, useMemo, useRef, useState } from "react";
import type { Square } from "chess.js";
import { ArrowLeft, Check, ChevronLeft, ChevronRight, ChevronsLeft, CornerDownRight, Eye, Lightbulb, Play } from "lucide-react";
import { useApp } from "../lib/app";
import { lineLabel } from "../lib/catalog";
import { depthFirstOrder, isOwnPly, mainLine, sessionStarts } from "../lib/batches";
import { STUDY_SESSIONS, recordSession, studyState } from "../lib/study";
import { putBatch, studyToday, useStudy } from "../lib/studyStore";
import { positionAt } from "../lib/learning";
import { playerTimeZone, practiceRequest, type OpeningLine, type Session } from "../lib/practiceApi";
import { ChessBoard } from "./ChessBoard";
import { fmtDate, plural } from "./common";

/** The three steps of session 1 (R12); sessions 2 and 3 are recall only (R13). */
type Phase = "show" | "fade" | "recall";
const phaseName: Record<Phase, string> = { show: "Show", fade: "Less help", recall: "On your own" };
const phaseHelp: Record<Phase, string> = {
  show: "The arrow shows your move. Play it; the opponent replies and the next arrow appears.",
  fade: "No arrow unless you need it. Try first; after a wrong move the arrow comes back for that move.",
  recall: "No help. A wrong move is noted, the line goes on from the right move, and you see what you missed at the end.",
};
type Task = { line: OpeningLine; phase: Phase; start: number };
type Miss = { ply: number; played: string };

/** Ply label such as "6…Nc6". */
function plyLabel(moves: string[], ply: number) {
  const san = positionAt(moves, ply + 1).history().at(-1) ?? moves[ply];
  return `${Math.floor(ply / 2) + 1}${ply % 2 ? "…" : "."}${san}`;
}

/** Build the queue of one study session: show, less help and recall for session 1, recall alone after it. */
function buildTasks(lines: OpeningLine[], first: boolean, known: OpeningLine[]): Task[] {
  const pass = (phase: Phase, already: OpeningLine[] = []) => {
    const starts = sessionStarts(lines, already);
    return lines.map((line, index) => ({ line, phase, start: starts[index] }));
  };
  return first ? [...pass("show", known), ...pass("fade"), ...pass("recall")] : pass("recall");
}

/**
 * A study session of a batch, or a relearn of one line (proposal R12–R15, R27), played in the browser.
 * Local prototype: study moves are not sent to the backend; when the last session of a batch is done,
 * each line is played once through the app's Learning endpoint so it joins Repeating.
 */
export function StudyPage({ arg }: { arg: string }) {
  const { families, lineById, now, go, showToast, markLearned, refreshRepertoire } = useApp();
  const { batches, dayOffset } = useStudy();
  const relearnId = arg.startsWith("relearn-") ? Number(arg.slice(8)) : null;
  const batch = relearnId == null ? batches.find((item) => item.id === arg) : undefined;
  const today = studyToday(now, dayOffset);
  const state = batch ? studyState(batch, today) : null;
  const firstSession = relearnId != null || (state?.done ?? 0) === 0;
  const counts = relearnId == null && !!state?.countsToday && !state.finished;
  const familyName = relearnId != null ? lineById.get(relearnId)?.opening_family : batch?.family;
  const family = families.find((item) => item.name === familyName);

  const [setup] = useState(() => {
    if (!family) return null;
    const ids = relearnId != null ? [relearnId] : batch?.lineIds ?? [];
    const lines = depthFirstOrder(family.lines.filter((line) => ids.includes(line.line_id)), mainLine(family.lines));
    const known = family.lines.filter((line) => line.learned && !ids.includes(line.line_id));
    return { lines, tasks: buildTasks(lines, firstSession, known), sessionNumber: relearnId != null ? 1 : state?.next ?? 1 };
  });
  const [queue, setQueue] = useState<Task[]>(() => setup?.tasks ?? []);
  const [index, setIndex] = useState(0);
  const task = queue[index];
  const moves = useMemo(() => task?.line.moves_uci.split(" ") ?? [], [task]);
  const side = task?.line.family_side ?? "white";
  const [ply, setPly] = useState(task?.start ?? 0);
  const [view, setView] = useState<number | null>(null);   // show step: looking back at an earlier move
  const [help, setHelp] = useState(false);                   // less help: the arrow is back for this move
  const [helped, setHelped] = useState(false);
  const [misses, setMisses] = useState<Miss[]>([]);
  const [lineDone, setLineDone] = useState(false);
  const [shake, setShake] = useState(0);
  const [selected, setSelected] = useState<Square | null>(null);
  const [finished, setFinished] = useState(false);
  const [saving, setSaving] = useState(false);
  const [joined, setJoined] = useState<number | null>(null);
  const clean = useRef(new Set<number>());   // lines played once without help or mistake in this session

  // Reset the board for each task.
  useEffect(() => {
    if (!task) return;
    setPly(task.start); setView(null); setHelp(false); setHelped(false); setMisses([]); setLineDone(false); setSelected(null);
  }, [index, task]);

  // The app plays the opponent's moves.
  useEffect(() => {
    if (!task || lineDone || view != null) return;
    if (ply >= moves.length) { setLineDone(true); return; }
    if (!isOwnPly(ply, side)) {
      const timer = window.setTimeout(() => setPly((current) => current + 1), 420);
      return () => window.clearTimeout(timer);
    }
  }, [ply, moves, side, task, lineDone, view]);

  if (!setup || !family) return <div className="empty"><h3>This study session is not available</h3>
    <button className="btn ghost" onClick={() => go("#/learn")}>Back to Learning</button></div>;

  const shownPly = view ?? ply;
  const game = positionAt(moves, shownPly);
  const yourTurn = !!task && !lineDone && view == null && ply < moves.length && isOwnPly(ply, side);
  const expected = moves[ply];
  const arrowMove = view != null ? (view < moves.length && isOwnPly(view, side) ? moves[view] : null)
    : yourTurn && (task.phase === "show" || help) ? expected : null;
  const arrows = arrowMove ? [{ from: arrowMove.slice(0, 2) as Square, to: arrowMove.slice(2, 4) as Square, promotion: arrowMove[4] }] : [];
  const legal = game.moves({ verbose: true });
  const ownTotal = moves.filter((_, i) => isOwnPly(i, side) && i >= (task?.start ?? 0)).length;
  const ownDone = moves.filter((_, i) => isOwnPly(i, side) && i >= (task?.start ?? 0) && i < ply).length;

  function play(move: string) {
    if (!yourTurn) return;
    setSelected(null);
    if (move === expected) {
      setHelp(false);
      setPly(ply + 1);
      return;
    }
    setShake((count) => count + 1);
    if (task.phase === "show") return;
    if (task.phase === "fade") { setHelp(true); setHelped(true); return; }
    // Recall: note the miss, then the line goes on from the right move (R12, R13).
    setMisses((list) => [...list, { ply, played: move }]);
    window.setTimeout(() => setPly((current) => (current === ply ? current + 1 : current)), 650);
  }
  function attempt(from: Square, to: Square) {
    const candidates = legal.filter((move) => move.from === from && move.to === to);
    if (candidates.length) play(candidates.find((move) => move.lan === expected)?.lan ?? candidates[0].lan);
  }
  function click(square: Square) {
    if (!yourTurn) return;
    const piece = game.get(square);
    if (piece?.color === game.turn()) setSelected(selected === square ? null : square);
    else if (selected) attempt(selected, square);
  }

  async function next() {
    const missed = misses.length > 0;
    if (task.phase === "recall") {
      if (!missed && !helped) clean.current.add(task.line.line_id);
      // A missed line comes back later in the same session, from move 1.
      if (missed) setQueue((list) => [...list, { ...task, start: 0 }]);
    }
    const more = index + 1 < queue.length + (task.phase === "recall" && missed ? 1 : 0);
    if (more) { setIndex(index + 1); return; }
    await finish();
  }

  async function finish() {
    setFinished(true);
    if (!batch || !counts) return;
    const updated = recordSession(batch, today, Date.now());
    putBatch(updated);
    if (updated.status !== "done") return;
    // The batch has finished studying: its lines enter Repeating (R14), through the app's Learning endpoint.
    setSaving(true);
    let added = 0;
    for (const line of setup!.lines) {
      try {
        let session = await practiceRequest<Session>("learning", { line_id: line.line_id, side: line.family_side, ...playerTimeZone() });
        const lineMoves = line.moves_uci.split(" ");
        while (session.status !== "complete") {
          session = await practiceRequest<Session>("move", { session_id: session.session_id, move_index: session.move_index, move_uci: lineMoves[session.move_index], response_time_ms: 1500 });
        }
        markLearned(line.line_id);
        added++;
      } catch (failure) { showToast((failure as Error).message); }
    }
    await refreshRepertoire();
    setJoined(added);
    setSaving(false);
  }

  const backHash = `#/family/${encodeURIComponent(family.name)}`;
  const title = relearnId != null ? "Relearn" : `Session ${setup.sessionNumber} of ${STUDY_SESSIONS}${counts ? "" : " · practice, not counted"}`;

  if (finished) {
    const after = batch ? studyState(batches.find((item) => item.id === batch.id) ?? batch, today) : null;
    return <>
      <button className="back" onClick={() => go(backHash)}><ArrowLeft size={16} /> {family.name}</button>
      <div className="card lb-finish">
        <div className="done-icon" aria-hidden="true"><Check size={22} /></div>
        <h2>{relearnId != null ? "Relearn complete" : counts ? `Session ${setup.sessionNumber} done` : "Practice done"}</h2>
        <p className="muted">{relearnId != null ? "Relearning is for you only: nothing was recorded, and the line's next review is unchanged."
          : !counts ? "Extra practice is fine, but only one session a day counts towards the three."
          : saving ? "The batch has finished studying. Adding its lines to Repeating…"
          : joined != null ? `The batch has finished studying: ${plural(joined, "line")} joined Repeating. Their first reviews follow the usual schedule.`
          : after ? `Session ${after.next} counts from tomorrow${after.windowEnd ? `, best done by ${fmtDate(`${after.windowEnd}T12:00:00`)}` : ""}.` : ""}</p>
        <div className="row" style={{ justifyContent: "center", marginTop: 12 }}>
          <button className="btn primary" disabled={saving} onClick={() => go(backHash)}>Back to {family.name}</button>
          {joined != null && <button className="btn ghost" onClick={() => go("#/repertoire")}>Open your repertoire</button>}</div>
      </div></>;
  }

  const phase = task.phase;
  return <>
    <button className="back" onClick={() => go(backHash)}><ArrowLeft size={16} /> {family.name}</button>
    <div className="session-head"><div><p className="eyebrow">STUDY · {family.name.toUpperCase()} · {title.toUpperCase()}</p><h1>{lineLabel(task.line)}</h1></div>
      <span className="badge">Line {Math.min(index + 1, queue.length)} of {queue.length}</span></div>
    <div className="session">
      <div className="board-col">
        <div className="lb-phases" role="list" aria-label="Steps of this session">{(firstSession ? ["show", "fade", "recall"] as Phase[] : ["recall"] as Phase[]).map((item) =>
          <span key={item} role="listitem" className={item === phase ? "on" : ""}>{phaseName[item]}</span>)}</div>
        <div className="board-frame">
          <ChessBoard fen={game.fen()} flipped={side === "black"} arrows={arrows} shake={shake} selected={selected}
            lastMove={game.history({ verbose: true }).at(-1)} disabled={!yourTurn} onSquareClick={click}
            onPieceDrop={(from, to) => { if (yourTurn) attempt(from, to); }}
            canDrag={(square) => yourTurn && legal.some((move) => move.from === square)} /></div>
        <p className="feedback" role="status">{lineDone ? "Line complete." : view != null ? `Looking back at move ${Math.floor(view / 2) + 1}. Nothing to play.`
          : yourTurn ? (arrows.length ? "Follow the arrow." : "Your move.") : "Opponent to move…"}</p>
      </div>
      <div className="stack">
        <div className="card">
          <p className="eyebrow">{phaseName[phase]}</p>
          <p className="muted small" style={{ marginTop: 0 }}>{phaseHelp[phase]}</p>
          {task.start > 0 && <p className="small"><CornerDownRight size={13} /> Starts after {plyLabel(moves, task.start - 1)}, where it leaves the line before.</p>}
          <div className="progress-head"><span>This line</span><b>{ownDone}/{plural(ownTotal, "move")}</b></div>
          <div className="bar"><i style={{ width: `${ownTotal ? ownDone / ownTotal * 100 : 100}%` }} /></div>
          {phase === "show" && !lineDone && <div className="lb-look" role="group" aria-label="Look back">
            <button className="btn sm quiet" disabled={(view ?? ply) <= 0} onClick={() => setView(0)} title="Start"><ChevronsLeft size={15} /></button>
            <button className="btn sm quiet" disabled={(view ?? ply) <= 0} onClick={() => setView((view ?? ply) - 1)} title="Back"><ChevronLeft size={15} /></button>
            <button className="btn sm quiet" disabled={view == null} onClick={() => setView(view! + 1 >= ply ? null : view! + 1)} title="Forward"><ChevronRight size={15} /></button>
            {view != null && <button className="btn sm ghost" onClick={() => setView(null)}>Return to move {Math.floor(ply / 2) + 1}</button>}
          </div>}
          {phase === "fade" && yourTurn && !help && <button className="btn sm ghost" style={{ marginTop: 12 }} onClick={() => { setHelp(true); setHelped(true); }}><Lightbulb size={14} /> Show the move</button>}
          {phase !== "recall" || lineDone ? null : <p className="muted small" style={{ marginTop: 12 }}>{misses.length ? `${plural(misses.length, "move")} to look at after this line` : "No mistakes so far."}</p>}
          <h3 style={{ margin: "14px 0 8px" }}>The line so far</h3>
          <div className="moves">{positionAt(moves, shownPly).history().map((move, i) => <span key={i} className={`mv ${misses.some((miss) => miss.ply === i) ? "miss" : ""}`}>{i % 2 === 0 && <small>{i / 2 + 1}.</small>}{move}</span>)}</div>
        </div>
        {lineDone && <div className="card lb-linedone">
          {misses.length ? <>
            <h3>Moves to remember</h3>
            <ul className="list" style={{ margin: "8px 0 0" }}>{misses.map((miss) => <li key={miss.ply} className="small">
              <b>{plyLabel(moves, miss.ply)}</b><span className="muted"> · you played {(() => { try { return positionAt(moves, miss.ply).move(miss.played).san; } catch { return miss.played; } })()}</span></li>)}</ul>
            <p className="muted small">This line comes back later in the session, until it is right once.</p>
          </> : <p style={{ margin: 0 }}><Check size={15} /> {phase === "recall" && !helped ? "Right on your own." : phase === "fade" && helped ? "Done, with some help." : "Done."}</p>}
          <button className="btn primary full" style={{ marginTop: 12 }} onClick={() => void next()}>
            {index + 1 < queue.length || (phase === "recall" && misses.length) ? <><Play size={15} /> Next line</> : <><Eye size={15} /> Finish the session</>}</button>
        </div>}
      </div>
    </div>
  </>;
}
