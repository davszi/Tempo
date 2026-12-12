import { useEffect, useMemo, useState } from "react";
import { AlertTriangle, ArrowLeft, BookOpen, CalendarDays, Check, Layers, Minus, Play, Plus, Repeat2, RotateCcw, X } from "lucide-react";
import { useApp } from "../lib/app";
import { lineLabel, playerMoveCount } from "../lib/catalog";
import { BATCH_CAP, batchSize, conflictAt, depthFirstOrder, mainLine, ownChoices, suggestBatch } from "../lib/batches";
import { MAX_OPENINGS_IN_STUDY, STUDY_SESSIONS, studyState, type Batch } from "../lib/study";
import { dropBatch, putBatch, setDayOffset, studyToday, useStudy } from "../lib/studyStore";
import { isDue } from "../lib/memory";
import type { OpeningLine } from "../lib/practiceApi";
import { OpeningTree, treeStatusLabel, type TreeStatus } from "./OpeningTree";
import { SideDot, fmtDate, plural, sideName } from "./common";

type Warning = { title: string; body: string };

/**
 * One opening in Learning, as the batch proposal draws it (docs/open/learning-repeating-redesign.md, R1–R11):
 * the opening's graph, the batch being studied, and a next batch prepared only when the player asks for one.
 * Local prototype: batches live in this browser; the proposal is pending team confirmation.
 */
export function FamilyPage({ name }: { name: string }) {
  const { families, repertoire, now, go, startReview, showToast } = useApp();
  const { batches, dayOffset } = useStudy();
  const family = families.find((item) => item.name === name);
  const [picked, setPicked] = useState<number | null>(null);
  const [warning, setWarning] = useState<{ items: Warning[]; anyway: string; onAnyway: () => void } | null>(null);
  useEffect(() => { setPicked(null); setWarning(null); }, [name]);

  const ordered = useMemo(() => family ? depthFirstOrder(family.lines, mainLine(family.lines)) : [], [family]);
  if (!family) {
    return families.length ? <div className="empty"><h3>Opening not found</h3><button className="btn ghost" onClick={() => go("#/learn")}>Back to openings</button></div>
      : <div className="empty">Loading openings…</div>;
  }

  const today = studyToday(now, dayOffset);
  const mine = batches.filter((batch) => batch.family === family.name);
  const studying = mine.find((batch) => batch.status === "studying");
  const prepared = mine.find((batch) => batch.status === "prepared");
  const repLines = (repertoire?.lines ?? []).filter((line) => line.opening_family === family.name);
  const learnedIds = new Set([...family.lines.filter((line) => line.learned).map((line) => line.line_id), ...repLines.map((line) => line.line_id)]);
  const studyIds = new Set(studying?.lineIds ?? []);
  const batchIds = new Set(prepared?.lineIds ?? []);
  const byId = new Map(family.lines.map((line) => [line.line_id, line]));
  const known = family.lines.filter((line) => learnedIds.has(line.line_id) || studyIds.has(line.line_id));
  const batchLines = (prepared?.lineIds ?? []).map((id) => byId.get(id)).filter((line): line is OpeningLine => !!line);
  const choices = ownChoices([...known, ...batchLines]);
  const knownChoices = ownChoices(known);
  const status = (line: OpeningLine): TreeStatus => learnedIds.has(line.line_id) ? "learned" : studyIds.has(line.line_id) ? "study"
    : batchIds.has(line.line_id) ? "batch" : conflictAt(line, choices) !== null ? "option" : "later";
  const pass = new Map(repLines.map((line) => [line.line_id, line.pass_chance]));
  const size = batchSize(batchLines, known);
  const batchNumber = (batch: Batch) => mine.findIndex((item) => item.id === batch.id) + 1;
  const left = family.lines.filter((line) => !learnedIds.has(line.line_id) && !studyIds.has(line.line_id));
  const overdue = repLines.filter((line) => isDue(line, now) && Date.parse(line.next_review_at) < now);
  const inStudyElsewhere = new Set(batches.filter((batch) => batch.status === "studying" && batch.family !== family.name).map((batch) => batch.family));

  /** Suggestions, not gates (R11): collect what the app would warn about, then let the player choose. */
  function suggestionsBeforeNewBatch(): Warning[] {
    const items: Warning[] = [];
    if (studying) {
      const state = studyState(studying, today);
      items.push({ title: `Batch ${batchNumber(studying)} is still in study`, body: `${plural(state.done, "session")} of ${STUDY_SESSIONS} done. Starting another batch now means two batches of this opening at once: more study today and more reviews next week.` });
    }
    if (!studying && inStudyElsewhere.size >= MAX_OPENINGS_IN_STUDY) {
      items.push({ title: `${inStudyElsewhere.size} openings are already in study`, body: `${[...inStudyElsewhere].join(", ")} each have a batch in its sessions. Another opening adds about one more session a day.` });
    }
    if (overdue.length) {
      items.push({ title: `${plural(overdue.length, "review")} overdue in this opening`, body: "New moves of an opening you are already forgetting add to the pile. We suggest reviewing them first; other openings are not affected." });
    }
    return items;
  }
  function withSuggestions(items: Warning[], anyway: string, action: () => void) {
    if (items.length) setWarning({ items, anyway, onAnyway: () => { setWarning(null); action(); } });
    else action();
  }

  function prepareBatch() {
    const lines = suggestBatch(family!.lines, known);
    if (!lines.length) { showToast("Every line of this opening is learned or in study."); return; }
    putBatch({ id: crypto.randomUUID(), family: family!.name, lineIds: lines.map((line) => line.line_id), createdAt: Date.now(), status: "prepared", sessions: [], windowStart: null });
    setPicked(null);
  }
  function backToSuggestion() {
    if (!prepared) return;
    putBatch({ ...prepared, lineIds: suggestBatch(family!.lines, known).map((line) => line.line_id) });
  }
  function setBatchLines(ids: number[]) {
    if (prepared) putBatch({ ...prepared, lineIds: ordered.filter((line) => ids.includes(line.line_id)).map((line) => line.line_id) });
  }
  function startStudying() {
    if (!prepared || !batchLines.length) return;
    const go2 = () => { putBatch({ ...prepared, status: "studying" }); go(`#/study/${prepared.id}`); };
    const items = studying ? suggestionsBeforeNewBatch().filter((item) => item.title.startsWith("Batch")) : [];
    withSuggestions(items, "Start studying anyway", go2);
  }

  const pickedLine = picked != null ? byId.get(picked) : undefined;
  let detail = null;
  if (pickedLine) {
    const kind = status(pickedLine);
    const ruleBreak = conflictAt(pickedLine, knownChoices);
    const swapOut = batchLines.filter((line) => conflictAt(pickedLine, ownChoices([line])) !== null);
    const after = kind === "batch" ? batchLines.filter((line) => line.line_id !== pickedLine.line_id)
      : kind === "option" ? [...batchLines.filter((line) => !swapOut.includes(line)), pickedLine] : [...batchLines, pickedLine];
    const afterSize = batchSize(after, known);
    detail = <section className="card lb-detail" aria-label="Selected line">
      <div className="row" style={{ justifyContent: "space-between" }}><p className="eyebrow" style={{ margin: 0 }}>{pickedLine.eco} · {plural(playerMoveCount(pickedLine), "move")}</p>
        <button className="btn sm quiet" aria-label="Close" onClick={() => setPicked(null)}><X size={14} /></button></div>
      <h3 style={{ margin: "6px 0 4px" }}>{lineLabel(pickedLine)}</h3>
      <p className={`lb-status ot-${kind}`}><i />{treeStatusLabel[kind]}{kind === "learned" && pass.get(pickedLine.line_id) != null ? ` · ${Math.round(pass.get(pickedLine.line_id)! * 100)}% chance to pass now` : ""}</p>
      {kind === "learned" ? <div className="row">
        <button className="btn primary sm" onClick={() => void startReview(pickedLine.line_id)}><RotateCcw size={14} /> Review</button>
        <button className="btn ghost sm" onClick={() => go(`#/study/relearn-${pickedLine.line_id}`)}><BookOpen size={14} /> Relearn</button></div>
      : kind === "study" ? <p className="muted small">Part of batch {studying ? batchNumber(studying) : ""}, in its study sessions.</p>
      : !prepared ? <p className="muted small">Press <b>Learn a new batch</b> to prepare the next batch; you can then add or swap lines here.</p>
      : ruleBreak !== null ? <p className="muted small">You already learned another move at this point. One position keeps one own move (Rule 1), so this line cannot join a batch.</p>
      : <>
        <p className="muted small">{kind === "batch" ? `Dropping it leaves ${afterSize} of ${BATCH_CAP} new moves.`
          : kind === "option" ? `Swaps your move: replaces ${swapOut.map(lineLabel).join(", ")}. The batch would have ${afterSize} of ${BATCH_CAP} new moves.`
          : `Adding it makes ${afterSize} of ${BATCH_CAP} new moves.`}{afterSize > BATCH_CAP && kind !== "batch" ? " That is over the recommendation: a bigger batch brings more reviews in the next days." : ""}</p>
        <button className={`btn sm ${kind === "batch" ? "ghost" : "primary"}`} onClick={() => setBatchLines(after.map((line) => line.line_id))}>
          {kind === "batch" ? <><Minus size={14} /> Drop from batch</> : kind === "option" ? <><Repeat2 size={14} /> Swap into batch</> : <><Plus size={14} /> Add to batch</>}</button>
      </>}
    </section>;
  }

  let studyCard = null;
  if (studying) {
    const state = studyState(studying, today);
    studyCard = <section className="card lb-study" aria-label="Batch in study">
      <p className="eyebrow">STUDYING · BATCH {batchNumber(studying)}</p>
      <h2>{plural(studying.lineIds.length, "line")} · session {state.next} of {STUDY_SESSIONS}</h2>
      <div className="lb-dots" aria-label={`${state.done} of ${STUDY_SESSIONS} sessions done`}>{Array.from({ length: STUDY_SESSIONS }, (_, index) =>
        <span key={index} className={index < state.done ? "done" : index === state.done ? "next" : ""}>{index < state.done ? <Check size={13} /> : index + 1}</span>)}</div>
      <p className="muted small" style={{ margin: "10px 0 14px" }}>{state.done === 0 ? "Session 1 shows each move, then helps less, then asks you alone."
        : state.countsToday ? `Session ${state.next} is ready: every line from memory, mistakes shown at the end.`
        : `Session ${state.done} done today. Session ${state.next} counts from tomorrow; only one session a day counts.`}
        {state.windowEnd && !state.windowExpired ? ` Best done by ${fmtDate(`${state.windowEnd}T12:00:00`)}.` : ""}
        {state.windowExpired ? " The four days have passed: the sessions you did still count, and a new four-day window starts today." : ""}</p>
      <div className="row">
        {state.countsToday ? <button className="btn primary" onClick={() => go(`#/study/${studying.id}`)}><Play size={16} /> Start session {state.next}</button>
          : <button className="btn ghost" onClick={() => go(`#/study/${studying.id}`)}><RotateCcw size={16} /> Practise again (not counted)</button>}
      </div>
      <div className="lb-proto"><CalendarDays size={14} /><span>Prototype: {dayOffset ? `pretending it is ${plural(dayOffset, "day")} later` : "today's date"}</span>
        <button className="btn sm quiet" onClick={() => setDayOffset(dayOffset + 1)}>Next day</button>
        {dayOffset > 0 && <button className="btn sm quiet" onClick={() => setDayOffset(0)}>Back to today</button>}</div>
    </section>;
  }

  const batchCard = prepared ? <section className="card lb-batch" aria-label="Prepared batch">
    <p className="eyebrow">NEXT BATCH · {batchNumber(prepared)}</p>
    <h2>{batchNumber(prepared) === 1 ? "Suggested first batch" : "Suggested next batch"}</h2>
    <ul className="lb-list">{batchLines.map((line) => <li key={line.line_id}>
      <button className="lb-item" onClick={() => setPicked(line.line_id)}><Check size={14} /><span>{lineLabel(line)}</span>
        <small>{line.line_id === mainLine(family.lines)?.line_id ? "main line" : plural(playerMoveCount(line), "move")}</small></button>
      <button className="btn sm quiet" aria-label={`Drop ${lineLabel(line)}`} onClick={() => setBatchLines(prepared.lineIds.filter((id) => id !== line.line_id))}><X size={13} /></button></li>)}
      {!batchLines.length && <li className="muted small">No lines yet: tap a grey line on the graph to add it.</li>}</ul>
    <div className={`lb-meter ${size > BATCH_CAP ? "over" : ""}`}><i style={{ width: `${Math.min(100, size / BATCH_CAP * 100)}%` }} /></div>
    <p className={`lb-count ${size > BATCH_CAP ? "over" : ""}`}>{size} of {BATCH_CAP} new moves{size > BATCH_CAP ? " · over the recommendation: more reviews in the next days" : ""}</p>
    <p className="muted small" style={{ margin: "0 0 12px" }}>Only your own moves count, each once. Tap a grey line on the graph to add it, a dotted one to swap your move there.</p>
    <div className="row">
      <button className="btn primary" disabled={!batchLines.length} onClick={startStudying}><Play size={16} /> Start studying</button>
      <button className="btn ghost sm" onClick={backToSuggestion}>Back to the suggestion</button>
      <button className="btn quiet sm" onClick={() => dropBatch(prepared.id)}>Discard</button>
    </div>
    <p className="muted small" style={{ margin: "12px 0 0" }}>3 short sessions: the first today, then on two more days within four days.</p>
  </section> : <section className="card lb-batch" aria-label="Next batch">
    <p className="eyebrow">NEXT BATCH</p>
    <h2>{left.length ? (known.length ? "Learn more of this opening" : "Start with the main line") : "Every line is learned"}</h2>
    <p className="muted small" style={{ margin: "6px 0 14px" }}>{left.length
      ? `The app suggests about ${BATCH_CAP} new moves: ${known.length ? "the next branch of the opening, depth first from the main line" : "the main line, then the variations closest to its end"}. You can change it on the graph before you start.`
      : "All lines of this opening are learned or in study."}</p>
    {left.length > 0 && <button className="btn primary" onClick={() => withSuggestions(suggestionsBeforeNewBatch(), "Prepare it anyway", prepareBatch)}><Layers size={16} /> Learn a new batch</button>}
  </section>;

  return <>
    <button className="back" onClick={() => go("#/learn")}><ArrowLeft size={16} /> All openings</button>
    <header className="page-head fam-head"><div><p className="eyebrow">LEARNING · {family.eco}</p><h1>{family.name}</h1>
      <p className="lead">{plural(family.lines.length, "line")} · {learnedIds.size} learned{studyIds.size ? ` · ${studyIds.size} in study` : ""}{batchIds.size ? ` · ${batchIds.size} in the next batch` : ""}</p></div>
      <span className="side-badge"><SideDot side={family.side} />You play {sideName(family.side)} in this opening</span></header>
    <p className="lb-banner"><AlertTriangle size={15} /><span><b>Prototype of the Learning proposal</b> (pending team confirmation). Batches and study sessions are kept in this browser only; a batch's lines join Repeating after session {STUDY_SESSIONS}.</span></p>
    <div className="fam-layout">
      <section className="card lb-graph" aria-label="The opening as a tree">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 10 }}><h2>The opening from your side</h2><span className="chip plain">{plural(family.lines.length, "line")}</span></div>
        <div className="lb-legend">{(["learned", "study", "batch", "option", "later"] as TreeStatus[]).map((kind) =>
          <span key={kind} className={`ot-${kind}`}><i />{treeStatusLabel[kind]}</span>)}</div>
        <OpeningTree lines={ordered} status={status} pass={pass} picked={picked} onPick={(line) => setPicked(line.line_id)} />
        <p className="muted small" style={{ margin: "10px 0 0" }}>Main line first, then each branch in the order the app suggests it. Tap a line to see it.</p>
      </section>
      <div className="stack">{detail}{studyCard}{batchCard}</div>
    </div>
    {warning && <div className="lb-dialog-back" role="presentation" onClick={() => setWarning(null)}>
      <div className="card lb-dialog" role="alertdialog" aria-modal="true" aria-labelledby="lb-dialog-title" onClick={(event) => event.stopPropagation()}>
        <p className="eyebrow">A SUGGESTION, NOT A RULE</p>
        <h2 id="lb-dialog-title">{warning.items[0].title}</h2>
        {warning.items.map((item, index) => <p key={item.title} className="muted">{index ? <b>{item.title}. </b> : null}{item.body}</p>)}
        <div className="row" style={{ marginTop: 14 }}>
          <button className="btn primary" autoFocus onClick={() => setWarning(null)}>Follow the suggestion</button>
          <button className="btn ghost" onClick={warning.onAnyway}>{warning.anyway}</button></div>
      </div></div>}
  </>;
}
