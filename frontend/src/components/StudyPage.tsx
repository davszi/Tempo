import { useEffect, useMemo, useRef, useState } from "react";
import type { Square } from "chess.js";
import { ArrowLeft, Check, ChevronLeft, ChevronRight, ChevronsLeft, CornerDownRight, Eye, Lightbulb, Play } from "lucide-react";
import { useApp } from "../lib/app";
import { lineLabel } from "../lib/catalog";
import { positionAt } from "../lib/learning";
import { completeRelearn, completeStudySession, isOwnPly, refreshStudy, relearnAttempt, sessionStarts, sharedPrefix, studyAttempt, useStudy, type Step } from "../lib/study";
import { ChessBoard } from "./ChessBoard";
import { numbered } from "./OpeningTree";
import { FamilyTree } from "./FamilyTree";
import { ExtendedTag, fmtDate, plural } from "./common";

const stepName: Record<Step, string> = { show: "Show", fading: "Fading help", recall: "Recall without help" };
const stepHelp: Record<Step, string> = {
  show: "An arrow shows each new move. Play it; the opponent replies. You can step back and forward to look again.",
  fading: "No arrow. Try first: it comes back after a wrong move, or when you ask for it.",
  recall: "No help. After a wrong move the right one is shown and the line goes on; your mistakes are shown again when the line ends.",
};
/** One line of a study session: where it is in the batch, which step, and where it starts (R15). */
type Task = { position: number; line_id: number | null; name: string; moves: string[]; step: Step; start: number; branch: number };
type Miss = { ply: number; played: string };

/**
 * A study session of a batch (Studying record: R12 to R16), or a relearn session of one line (Relearn record,
 * section 4; R27). Session 1 takes each line through show, fading help and recall; sessions 2 and 3 are recall
 * only. Every move is saved on the server with its batch, session number and step; the server decides whether
 * the session counts (one a day) and, after the last one, puts the batch's lines into Repeating.
 */
export function StudyPage({ arg }: { arg: string }) {
  const { families, lineById, repertoire, go, showToast, refreshRepertoire } = useApp();
  const study = useStudy();
  useEffect(() => { if (!study) void refreshStudy().catch((failure: Error) => showToast(failure.message)); }, [study, showToast]);
  const relearnId = arg.startsWith("relearn-") ? Number(arg.slice(8)) : null;
  const batch = relearnId == null ? study?.batches.find((item) => item.batch_id === Number(arg)) : undefined;
  const relearnLine = relearnId != null ? lineById.get(relearnId) : undefined;
  const forced = relearnId != null && !!repertoire?.lines.find((line) => line.line_id === relearnId)?.to_relearn;
  const familyName = relearnLine?.opening_family ?? (batch ? families.find((family) => family.lines[0]?.family_id === batch.family_id)?.name : undefined);
  const family = families.find((item) => item.name === familyName);
  const sessionNumber = relearnId != null ? 1 : batch ? Math.min(batch.sessions_done + 1, batch.sessions_total) : 1;
  const counts = relearnId == null && !!batch?.next_counts_today && batch.status === "in_study";
  const firstSession = relearnId != null || (batch?.sessions_done ?? 0) === 0;

  const tasks = useMemo<Task[] | null>(() => {
    if (!family) return null;
    const items = relearnId != null
      ? (relearnLine ? [{ position: 0, line_id: relearnId, moves: relearnLine.moves_uci.split(" ") }] : [])
      : batch?.items ?? [];
    if (!items.length) return null;
    const name = (item: { line_id: number | null; moves: string[] }) => item.line_id != null && lineById.get(item.line_id)
      ? lineLabel(lineById.get(item.line_id)!) : `Own line to ${numbered(item.moves, Math.max(0, item.moves.length - 2), item.moves.length)}`;
    // What the player already knows of this opening: learned lines, other than the ones studied here.
    const ids = new Set(items.map((item) => item.line_id));
    const known = (repertoire?.lines ?? []).filter((line) => line.family_id === family.lines[0]?.family_id && !ids.has(line.line_id)).map((line) => line.moves_uci.split(" "));
    const paths = items.map((item) => item.moves);
    const starts = sessionStarts(paths);                       // R15: from the last position shared with a line played before
    const branches = paths.map((moves, index) => Math.min(moves.length - 1, Math.max(0, ...[...known, ...paths.slice(0, index)].map((other) => sharedPrefix(moves, other)))));
    return items.flatMap((item, index) => {
      const base = { position: item.position, line_id: item.line_id, name: name(item), moves: item.moves, branch: branches[index] };
      return firstSession
        ? [{ ...base, step: "show" as Step, start: branches[index] }, { ...base, step: "fading" as Step, start: starts[index] },
           { ...base, step: "recall" as Step, start: starts[index] }]
        : [{ ...base, step: "recall" as Step, start: starts[index] }];
    });
    // The session's plan is fixed when it opens.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [family?.name, batch?.batch_id, relearnId, !!relearnLine, firstSession]);

  const [queue, setQueue] = useState<Task[]>([]);
  useEffect(() => { if (tasks && !queue.length) setQueue(tasks); }, [tasks, queue.length]);
  const [index, setIndex] = useState(0);
  const task = queue[index];
  const moves = task?.moves ?? [];
  const side = family?.side ?? "white";
  const [ply, setPly] = useState(0);
  const [view, setView] = useState<number | null>(null);   // show step: looking back at an earlier move
  const [help, setHelp] = useState(false);                   // fading help: the arrow is back for this move
  const [helped, setHelped] = useState(false);
  const [misses, setMisses] = useState<Miss[]>([]);
  const [lineDone, setLineDone] = useState(false);
  const [shake, setShake] = useState(0);
  const [selected, setSelected] = useState<Square | null>(null);
  const finishing = useRef(false);
  const [finished, setFinished] = useState<null | { counted: boolean; finished: boolean; nextDay?: string | null; next?: string; session?: number }>(null);
  const moveStarted = useRef(Date.now());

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
    moveStarted.current = Date.now();
  }, [ply, moves, side, task, lineDone, view]);

  if (!family || !tasks || (relearnId == null && !batch)) {
    return study || relearnId != null ? <div className="empty"><h3>This study session is not available</h3>
      <button className="btn ghost" onClick={() => go("#/learn")}>Back to Learning</button></div> : <div className="empty">Loading…</div>;
  }
  if (!task && !finished) return <div className="empty">Loading…</div>;

  const backHash = `#/family/${encodeURIComponent(family.name)}`;
  const shownPly = view ?? ply;
  const game = positionAt(moves, shownPly);
  const yourTurn = !!task && !lineDone && view == null && ply < moves.length && isOwnPly(ply, side);
  const expected = moves[ply];
  const arrowMove = view != null ? (view < moves.length && isOwnPly(view, side) ? moves[view] : null)
    : yourTurn && (task.step === "show" || help) ? expected : null;
  const arrows = arrowMove ? [{ from: arrowMove.slice(0, 2) as Square, to: arrowMove.slice(2, 4) as Square, promotion: arrowMove[4] }] : [];
  const legal = game.moves({ verbose: true });
  const ownTotal = moves.filter((_, i) => isOwnPly(i, side) && i >= (task?.start ?? 0)).length;
  const ownDone = moves.filter((_, i) => isOwnPly(i, side) && i >= (task?.start ?? 0) && i < ply).length;

  function save(move: string) {
    const fields = { step: task.step, move_index: ply, move_uci: move, response_time_ms: Math.min(3_600_000, Date.now() - moveStarted.current) };
    const request = relearnId != null ? relearnAttempt({ line_id: relearnId, ...fields })
      : studyAttempt({ batch_id: batch!.batch_id, session_number: sessionNumber, position: task.position, ...fields });
    request.catch((failure: Error) => showToast(failure.message));   // R16: every attempt is saved
  }

  function play(move: string) {
    if (!yourTurn) return;
    setSelected(null);
    save(move);
    if (move === expected) { setHelp(false); setPly(ply + 1); return; }
    setShake((count) => count + 1);
    if (task.step === "show") return;
    if (task.step === "fading") { setHelp(true); setHelped(true); return; }
    // Recall: note the miss, show the right move at once and go on (R12 step 3, R13).
    setMisses((list) => [...list, { ply, played: move }]);
    setHelp(true);
    window.setTimeout(() => { setHelp(false); setPly((current) => (current === ply ? current + 1 : current)); }, 900);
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
    if (finishing.current) return;
    // A line with a mistake in recall comes back later in the session, from move 1 (R12, R13).
    const again = task.step === "recall" && misses.length > 0;
    const list = again ? [...queue, { ...task, start: 0 }] : queue;
    if (again) setQueue(list);
    if (index + 1 < list.length) { setIndex(index + 1); return; }
    // Saving the session: a second tap must not send it again.
    finishing.current = true;
    try {
      if (relearnId != null) {
        const done = await completeRelearn(relearnId);
        await refreshRepertoire();
        setFinished({ counted: done.forced, finished: true, next: done.next_review_at });
      } else {
        const done = await completeStudySession(batch!.batch_id);
        if (done.finished) await refreshRepertoire();
        setFinished({ counted: done.counted, finished: done.finished, nextDay: done.batch.window_end_day, session: sessionNumber });
      }
    } catch (failure) { finishing.current = false; showToast((failure as Error).message); }
  }

  if (finished) {
    const lines = batch?.items.filter((item) => item.line_id != null).length ?? 0;
    return <>
      <button className="back" onClick={() => go(backHash)}><ArrowLeft size={16} /> {family.name}</button>
      <div className="card lb-finish">
        <div className="done-icon" aria-hidden="true"><Check size={22} /></div>
        <h2>{relearnId != null ? "Relearned" : finished.finished ? "The batch has finished studying" : finished.counted ? `Study session ${finished.session ?? sessionNumber} done` : "Practice done"}</h2>
        <p className="muted">{relearnId != null
          ? finished.counted ? `It is off “To relearn”. Its next review comes like a newly studied line's${finished.next ? `, ${fmtDate(finished.next)}` : ""}.`
            : "A relearn you choose is for you only: nothing was recorded, and the line's next review is unchanged."
          : finished.finished ? `${plural(lines, "line")} joined Repeating. Each comes back for its first review on your next day.`
          : finished.counted ? `Study session ${(finished.session ?? sessionNumber) + 1} counts from tomorrow${finished.nextDay ? `, best done by ${fmtDate(`${finished.nextDay}T12:00:00`)}` : ""}.`
          : "It is saved, but only one study session a day counts towards the three."}</p>
        <div className="row" style={{ justifyContent: "center", marginTop: 12 }}>
          <button className="btn primary" onClick={() => go(backHash)}>Back to {family.name}</button>
          {(finished.finished || relearnId != null) && <button className="btn ghost" onClick={() => go("#/repertoire")}>Open your repertoire</button>}</div>
      </div></>;
  }

  // A relearn belongs to Repeating, which does not show the tag.
  const taggedLine = relearnId == null && task.line_id != null ? lineById.get(task.line_id) : undefined;
  const title = relearnId != null ? (forced ? "Relearn" : "Relearn · not recorded") : `Study session ${sessionNumber} of ${batch!.sessions_total}${counts ? "" : " · practice, not counted"}`;
  const steps: Step[] = firstSession ? ["show", "fading", "recall"] : ["recall"];
  return <>
    <button className="back" onClick={() => go(backHash)}><ArrowLeft size={16} /> {family.name}</button>
    <div className="session-head"><div><p className="eyebrow">{family.name} · {title}</p><h1>{task.name}</h1>
      {taggedLine && <ExtendedTag line={taggedLine} explain />}</div>
      <span className="badge">Line {Math.min(index + 1, queue.length)} of {queue.length}</span></div>
    <div className="session">
      <div className="board-col">
        <div className="lb-phases" role="list" aria-label="Steps of this session">{steps.map((item) =>
          <span key={item} role="listitem" className={item === task.step ? "on" : ""}>{stepName[item]}</span>)}</div>
        <div className="board-frame">
          <ChessBoard fen={game.fen()} flipped={side === "black"} arrows={arrows} shake={shake} selected={selected}
            lastMove={game.history({ verbose: true }).at(-1)} disabled={!yourTurn} onSquareClick={click}
            onPieceDrop={(from, to) => { if (yourTurn) attempt(from, to); }}
            canDrag={(square) => yourTurn && legal.some((move) => move.from === square)} /></div>
        <p className="feedback" role="status">{lineDone ? "Line complete." : view != null ? `Looking back at move ${Math.floor(view / 2) + 1}. Nothing to play.`
          : yourTurn ? (task.step === "recall" && help ? "Not this move: here is the right one." : arrows.length ? "Follow the arrow." : "Your move.") : "Opponent to move…"}</p>
      </div>
      <div className="stack">
        <div className="card">
          <p className="eyebrow">{stepName[task.step]}</p>
          <p className="muted small" style={{ marginTop: 0 }}>{stepHelp[task.step]}</p>
          {task.start > 0 && <p className="small"><CornerDownRight size={13} /> {task.step === "show" ? "Leaves what you know" : "Starts"} after {numbered(moves, task.start - 1, task.start)}.</p>}
          <div className="progress-head"><span>This line</span><b>{ownDone}/{plural(ownTotal, "move")}</b></div>
          <div className="bar"><i style={{ width: `${ownTotal ? ownDone / ownTotal * 100 : 100}%` }} /></div>
          {task.step === "show" && !lineDone && <div className="lb-look" role="group" aria-label="Look back">
            <button className="btn sm quiet" disabled={(view ?? ply) <= 0} onClick={() => setView(0)} title="Start" aria-label="Back to the start"><ChevronsLeft size={15} /></button>
            <button className="btn sm quiet" disabled={(view ?? ply) <= 0} onClick={() => setView((view ?? ply) - 1)} title="Back" aria-label="One move back"><ChevronLeft size={15} /></button>
            <button className="btn sm quiet" disabled={view == null} onClick={() => setView(view! + 1 >= ply ? null : view! + 1)} title="Forward" aria-label="One move forward"><ChevronRight size={15} /></button>
            {view != null && <button className="btn sm ghost" onClick={() => setView(null)}>Return to move {Math.floor(ply / 2) + 1}</button>}
          </div>}
          {task.step === "fading" && yourTurn && !help && <button className="btn sm ghost" style={{ marginTop: 12 }} onClick={() => { setHelp(true); setHelped(true); }}><Lightbulb size={14} /> Show the move</button>}
          {task.step === "recall" && !lineDone && <p className="muted small" style={{ marginTop: 12 }}>{misses.length ? `${plural(misses.length, "move")} to look at when this line ends` : "No mistakes so far."}</p>}
          <h3 style={{ margin: "14px 0 8px" }}>The line so far</h3>
          <div className="moves">{positionAt(moves, shownPly).history().map((move, i) => <span key={i} className={`mv ${misses.some((miss) => miss.ply === i) ? "miss" : ""}`}>{i % 2 === 0 && <small>{i / 2 + 1}.</small>}{move}</span>)}</div>
        </div>
        {lineDone && <div className="card lb-linedone">
          {misses.length ? <>
            <h3>Moves to remember</h3>
            <ul className="list" style={{ margin: "8px 0 0" }}>{misses.map((miss) => <li key={miss.ply} className="small">
              <b>{numbered(moves, miss.ply, miss.ply + 1)}</b><span className="muted"> · you played {(() => { try { return positionAt(moves, miss.ply).move(miss.played).san; } catch { return miss.played; } })()}</span></li>)}</ul>
            <p className="muted small">This line comes back later in the session, until you play it right once.</p>
          </> : <p style={{ margin: 0 }}><Check size={15} /> {task.step === "recall" ? "Right on your own." : task.step === "fading" && helped ? "Done, with some help." : "Done."}</p>}
          <button className="btn primary full" style={{ marginTop: 12 }} onClick={() => void next()}>
            {index + 1 < queue.length || (task.step === "recall" && misses.length) ? <><Play size={15} /> {task.step === "recall" ? "Next line" : "Next step"}</> : <><Eye size={15} /> Finish the session</>}</button>
        </div>}
        {family.lines[0] && <div className="card study-tree">
          <h3 style={{ margin: "0 0 4px" }}>Where this line is</h3>
          <div className="lb-legend"><span className="ot-batch"><i />This line</span><span className="ot-study"><i />In study</span><span className="ot-learned"><i />Learned</span></div>
          <FamilyTree familyId={family.lines[0].family_id} mark={task.line_id != null ? [task.line_id] : []} markLabel="This line" current={task.line_id}
            label={`The lines of the ${family.name}, with the line you are playing marked`} />
        </div>}
      </div>
    </div>
  </>;
}
