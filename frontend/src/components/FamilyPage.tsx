import { useCallback, useEffect, useMemo, useState } from "react";
import { ArrowLeft, BookOpen, Check, GitMerge, Layers, Minus, Play, Plus, Repeat2, RotateCcw, Undo2, X } from "lucide-react";
import { useApp } from "../lib/app";
import { lineLabel } from "../lib/catalog";
import { checkBatch, refreshStudy, startBatch, suggestBatch, useStudy, type BatchCheck, type BatchItem, type Suggestion, type Warning } from "../lib/study";
import { OpeningTree, lineKindLabel, numbered, type LineState } from "./OpeningTree";
import { LearningLoop } from "./LearningCharts";
import { ExtendedTag, SideDot, fmtDate, plural, sideName } from "./common";

/** The batch being prepared, kept while the player moves around the app (R9: prepared only on request). */
type Draft = { suggestion: Suggestion; items: BatchItem[]; check: BatchCheck };
const DRAFTS = "tempo-batch-drafts";
const drafts = new Map<number, Draft>((() => {
  try { return JSON.parse(sessionStorage.getItem(DRAFTS) ?? "[]") as [number, Draft][]; } catch { return []; }
})());
function saveDrafts() {
  try { sessionStorage.setItem(DRAFTS, JSON.stringify([...drafts])); } catch { /* kept in memory */ }
}

const itemKey = (item: { moves: string[] }) => item.moves.join(" ");

/**
 * One opening in Learning (Batching, Opening tree, Studying and Starting more records): the opening as a tree, its
 * batches in study, and a next batch prepared only when the player asks. The server suggests and checks every
 * batch; the browser lets the player adjust it within rules 1 to 3, then starts the study sessions.
 */
export function FamilyPage({ name }: { name: string }) {
  const { families, repertoire, go, startReview, showToast } = useApp();
  const study = useStudy();
  const family = families.find((item) => item.name === name);
  const familyId = family?.lines[0]?.family_id;
  const [draft, setDraft] = useState<Draft | null>(() => (familyId != null ? drafts.get(familyId) ?? null : null));
  const [picked, setPicked] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const [dialog, setDialog] = useState<{ warnings: Warning[]; anyway: string; onAnyway: () => void } | null>(null);

  useEffect(() => { if (!study) void refreshStudy().catch(() => undefined); }, [study]);
  useEffect(() => { setPicked(null); setDialog(null); setDraft(familyId != null ? drafts.get(familyId) ?? null : null); }, [familyId]);
  const keep = useCallback((next: Draft | null) => {
    if (familyId == null) return;
    if (next) drafts.set(familyId, next); else drafts.delete(familyId);
    saveDrafts();
    setDraft(next);
  }, [familyId]);

  const batches = useMemo(() => (study?.batches ?? []).filter((batch) => batch.family_id === familyId), [study, familyId]);
  const inStudy = batches.filter((batch) => batch.status === "in_study");
  const repLines = useMemo(() => (repertoire?.lines ?? []).filter((line) => line.family_id === familyId), [repertoire, familyId]);
  const walk = familyId != null ? study?.walks[String(familyId)] ?? [] : [];
  const mainLineId = familyId != null ? study?.main_lines[String(familyId)] : undefined;

  const state = useCallback((lineId: number): LineState => {
    const rep = repLines.find((line) => line.line_id === lineId);
    if (rep) return { kind: rep.to_relearn ? "relearn" : "learned", pass: rep.to_relearn ? null : rep.pass_chance };
    if (inStudy.some((batch) => batch.items.some((item) => item.line_id === lineId))) return { kind: "study" };
    const index = draft?.items.findIndex((item) => item.line_id === lineId) ?? -1;
    if (index >= 0) return { kind: "batch", step: index + 1 };
    if (draft?.check.greyed.some((line) => line.line_id === lineId)) return { kind: "greyed" };
    return { kind: "later" };
  }, [repLines, inStudy, draft]);

  const byId = useMemo(() => new Map((family?.lines ?? []).map((line) => [line.line_id, line])), [family]);
  const itemName = (item: { line_id: number | null; moves: string[] }) => item.line_id != null && byId.get(item.line_id)
    ? lineLabel(byId.get(item.line_id)!) : `Own line: ${numbered(item.moves, Math.max(0, item.moves.length - 3), item.moves.length)}`;
  const extendedTag = (lineId: number | null) => lineId != null && byId.has(lineId) ? <ExtendedTag line={byId.get(lineId)!} /> : null;
  const pickedLine = picked != null ? byId.get(picked) : undefined;
  // The line the player tapped, and what adding, dropping or swapping it would do to the batch.
  const [preview, setPreview] = useState<{ lineId: number; total: number; blocked: boolean; swapOut: string[]; items: BatchItem[] } | null>(null);
  useEffect(() => {
    setPreview(null);
    if (!draft || !pickedLine) return;
    const kind = state(pickedLine.line_id).kind;
    if (kind !== "later" && kind !== "greyed" && kind !== "batch") return;
    const moves = pickedLine.moves_uci.split(" ");
    const candidate: BatchItem = { kind: "line", line_id: pickedLine.line_id, moves, cost: 0 };
    let cancelled = false;
    (async () => {
      if (kind === "batch") {
        const items = draft.items.filter((item) => item.line_id !== pickedLine.line_id);
        const check = items.length ? await checkBatch(familyId!, items) : null;
        if (!cancelled) setPreview({ lineId: pickedLine.line_id, total: check?.total ?? 0, blocked: false, swapOut: [], items });
        return;
      }
      // The line first: the batch's own moves that clash with it are the ones a swap replaces.
      const alone = await checkBatch(familyId!, [candidate]);
      if (alone.conflicts.length) { if (!cancelled) setPreview({ lineId: pickedLine.line_id, total: 0, blocked: true, swapOut: [], items: draft.items }); return; }
      const first = await checkBatch(familyId!, [candidate, ...draft.items]);
      const out = new Set(first.conflicts.map((conflict) => conflict.index - 1));
      const items = [...draft.items.filter((_, index) => !out.has(index)), candidate];
      const after = await checkBatch(familyId!, items);
      if (!cancelled) setPreview({ lineId: pickedLine.line_id, total: after.total, blocked: false, swapOut: draft.items.filter((_, index) => out.has(index)).map(itemName), items });
    })().catch(() => undefined);
    return () => { cancelled = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [picked, draft?.items]);

  if (!family || familyId == null) {
    return families.length ? <div className="empty"><h3>Opening not found</h3><button className="btn ghost" onClick={() => go("#/learn")}>Back to openings</button></div>
      : <div className="empty">Loading openings…</div>;
  }
  const settings = study?.settings;
  const cap = settings?.batch_cap ?? 15;
  const learnedCount = repLines.length;
  const studyCount = new Set(inStudy.flatMap((batch) => batch.items.map((item) => item.line_id))).size;
  const left = family.lines.filter((line) => state(line.line_id).kind === "later" || state(line.line_id).kind === "greyed").length;
  /** Suggestions, never gates (R11): show what the app recommends, then let the player choose. */
  function withWarnings(warnings: Warning[], anyway: string, action: () => void) {
    if (warnings.length) setDialog({ warnings, anyway, onAnyway: () => { setDialog(null); action(); } });
    else action();
  }

  async function prepare() {
    setBusy(true);
    try {
      const suggestion = await suggestBatch(familyId!);
      if (!suggestion.items.length) { showToast("Every line of this opening is learned or in study."); return; }
      const ready = async () => {
        const check = await checkBatch(familyId!, suggestion.items);
        keep({ suggestion, items: suggestion.items, check });
        setPicked(null);
      };
      withWarnings(suggestion.warnings, "Prepare it anyway", () => void ready());
    } catch (failure) { showToast((failure as Error).message); } finally { setBusy(false); }
  }

  async function adjust(items: BatchItem[]) {
    if (!draft) return;
    setBusy(true);
    try { keep({ ...draft, items, check: await checkBatch(familyId!, items) }); }
    catch (failure) { showToast((failure as Error).message); } finally { setBusy(false); }
  }

  async function begin() {
    if (!draft || !draft.items.length) return;
    const go2 = async () => {
      setBusy(true);
      try {
        const batch = await startBatch(familyId!, draft.items);
        keep(null);
        go(`#/study/${batch.batch_id}`);
      } catch (failure) { showToast((failure as Error).message); } finally { setBusy(false); }
    };
    withWarnings(draft.suggestion.warnings.filter((warning) => warning.code === "batch_in_study"), "Start studying anyway", () => void go2());
  }

  let detail = null;
  if (pickedLine) {
    const info = state(pickedLine.line_id);
    const rep = repLines.find((line) => line.line_id === pickedLine.line_id);
    const moves = pickedLine.moves_uci.split(" ");
    const p = preview && preview.lineId === pickedLine.line_id ? preview : null;
    detail = <section className="card lb-detail" aria-label="Selected line">
      <div className="row" style={{ justifyContent: "space-between" }}><p className="eyebrow" style={{ margin: 0 }}>{pickedLine.eco} · {lineKindLabel[info.kind]}</p>
        <button className="btn sm quiet" aria-label="Close" onClick={() => setPicked(null)}><X size={14} /></button></div>
      <h3 style={{ margin: "6px 0 4px" }}>{lineLabel(pickedLine)}</h3>
      <ExtendedTag line={pickedLine} explain />
      {info.kind !== "learned" && info.kind !== "relearn" && <p className="muted small mono" style={{ margin: "0 0 8px" }}>{numbered(moves, 0, moves.length)}</p>}
      {info.kind === "learned" || info.kind === "relearn" ? <>
        <p className="muted small">{info.kind === "relearn" ? "Failed twice in a row: reviews of it pause until you relearn it."
          : rep?.pass_chance != null ? `${Math.round(rep.pass_chance * 100)}% chance to pass a review now.` : "Not reviewed yet."}</p>
        <div className="row">
          {info.kind === "learned" && <button className="btn primary sm" onClick={() => void startReview(pickedLine.line_id)}><RotateCcw size={14} /> Review</button>}
          <button className={`btn sm ${info.kind === "relearn" ? "primary" : "ghost"}`} onClick={() => go(`#/study/relearn-${pickedLine.line_id}`)}><BookOpen size={14} /> Relearn</button></div>
      </> : info.kind === "study" ? <p className="muted small">In a batch you are studying. It joins Repeating after the batch's last study session.</p>
      : !draft ? <p className="muted small">Press <b>Learn a new batch</b> to prepare the next batch; you can then add, drop or swap lines here.</p>
      : !p ? <p className="muted small">Checking…</p>
      : p.blocked ? <p className="muted small">You already learned another move at a position of this line. One position keeps one own move (rule 1), so it cannot join a batch.</p>
      : <>
        <p className="muted small">{info.kind === "batch" ? `Dropping it leaves ${p.total} of ${cap} new moves.`
          : p.swapOut.length ? `Swaps your move: replaces ${p.swapOut.join(", ")}. The batch would have ${p.total} of ${cap} new moves.`
          : `Adding it makes ${p.total} of ${cap} new moves.`}{p.total > cap && info.kind !== "batch" ? " That is over the recommendation: a bigger batch brings more reviews in the next days." : ""}</p>
        <button className={`btn sm ${info.kind === "batch" ? "ghost" : "primary"}`} disabled={busy || (info.kind === "batch" && !p.items.length)} onClick={() => void adjust(p.items)}>
          {info.kind === "batch" ? <><Minus size={14} /> Drop from the batch</> : p.swapOut.length ? <><Repeat2 size={14} /> Swap into the batch</> : <><Plus size={14} /> Add to the batch</>}</button>
      </>}
    </section>;
  }

  const studyCards = inStudy.map((batch) => {
    const number = batches.indexOf(batch) + 1;
    return <section key={batch.batch_id} className="card lb-study" aria-label={`Batch ${number} in study`}>
      <p className="eyebrow">In study · batch {number}</p>
      <h2>{plural(batch.items.length, "line")} · {batch.total_new_own_moves} new moves</h2>
      <div className="lb-dots" aria-label={`${batch.sessions_done} of ${batch.sessions_total} study sessions done`}>{Array.from({ length: batch.sessions_total }, (_, index) =>
        <span key={index} className={index < batch.sessions_done ? "done" : index === batch.sessions_done ? "next" : ""}>{index < batch.sessions_done ? <Check size={13} /> : index + 1}</span>)}</div>
      <p className="muted small" style={{ margin: "10px 0 14px" }}>{batch.sessions_done === 0 ? "Study session 1 shows each move, then helps only when you need it, then asks you alone."
        : batch.next_counts_today ? `Study session ${batch.next_session} is ready: every line from memory, mistakes shown at the end of each line.`
        : `Study session ${batch.sessions_done} done today. Session ${batch.next_session} counts from tomorrow; one study session a day counts.`}
        {batch.window_end_day && !batch.window_passed ? ` Best done by ${fmtDate(`${batch.window_end_day}T12:00:00`)}.` : ""}
        {batch.window_passed ? " The four days have passed: the sessions you did still count, and a new window starts with the next one." : ""}</p>
      <button className={`btn ${batch.next_counts_today ? "primary" : "ghost"}`} onClick={() => go(`#/study/${batch.batch_id}`)}>
        {batch.next_counts_today ? <><Play size={16} /> Start study session {batch.next_session}</> : <><RotateCcw size={16} /> Practise again (not counted)</>}</button>
    </section>;
  });

  const batchCard = draft ? <section className="card lb-batch" aria-label="Next batch">
    <p className="eyebrow">Next batch · {batches.length + 1}</p>
    <h2>{batches.length ? "The suggested next batch" : "The suggested first batch"}</h2>
    <ol className="lb-list">{draft.items.map((item, index) => {
      const conflict = draft.check.conflicts.some((c) => c.index === index);
      return <li key={itemKey(item)} className={conflict ? "conflict" : ""}>
        <button className="lb-item" onClick={() => item.line_id != null && setPicked(item.line_id)}>
          <em>{index + 1}</em>{item.line_id == null ? <GitMerge size={14} /> : null}<span>{itemName(item)} {extendedTag(item.line_id)}</span>
          <small>{item.line_id === mainLineId ? "main line · " : ""}{plural(draft.check.costs[index] ?? 0, "new move")}</small></button>
        <button className="btn sm quiet" aria-label={`Drop ${itemName(item)}`} disabled={busy || draft.items.length < 2}
          onClick={() => void adjust(draft.items.filter((_, other) => other !== index))}><X size={13} /></button></li>;
    })}</ol>
    {draft.items.some((item) => item.line_id == null) && <p className="muted small"><GitMerge size={13} /> An own line teaches the moves up to a position you reach by another move order, once.</p>}
    <div className={`lb-meter ${draft.check.over_cap ? "over" : ""}`}><i style={{ width: `${Math.min(100, draft.check.total / cap * 100)}%` }} /></div>
    <p className={`lb-count ${draft.check.over_cap ? "over" : ""}`}>{draft.check.total} of {cap} new moves{draft.check.over_cap ? " · over the recommendation: more reviews in the next days" : ""}</p>
    {draft.check.conflicts.length > 0 && <p className="lb-warn">Two own moves at one position: drop a marked line so each position keeps one move.</p>}
    <p className="muted small" style={{ margin: "0 0 12px" }}>Only your own moves count, each once. Tap a line on the tree to add, drop or swap it.</p>
    <div className="row">
      <button className="btn primary" disabled={busy || !draft.items.length || draft.check.conflicts.length > 0} onClick={() => void begin()}><Play size={16} /> Start studying</button>
      <button className="btn ghost sm" disabled={busy} onClick={() => void adjust(draft.suggestion.items)}><Undo2 size={14} /> Back to the suggestion</button>
      <button className="btn quiet sm" onClick={() => keep(null)}>Discard</button>
    </div>
    <p className="muted small" style={{ margin: "12px 0 0" }}>{settings?.study_sessions ?? 3} short study sessions: the first today, then on two more days within {settings?.study_window_days ?? 4} days.</p>
  </section> : <section className="card lb-batch" aria-label="Next batch">
    <p className="eyebrow">Next batch</p>
    <h2>{left ? (learnedCount || studyCount ? "Learn more of this opening" : "Start with the main line") : "Every line is learned"}</h2>
    <p className="muted small" style={{ margin: "6px 0 14px" }}>{left
      ? `The app suggests about ${cap} new moves of yours: ${learnedCount || studyCount ? "the next lines of the opening, depth first from the main line" : "the main line, then the lines that branch off it nearest its end"}. You can change it before you start.`
      : "All lines of this opening are learned or in study."}</p>
    {left > 0 && <button className="btn primary" disabled={busy || !study} onClick={() => void prepare()}><Layers size={16} /> Learn a new batch</button>}
  </section>;

  return <>
    <button className="back" onClick={() => go("#/learn")}><ArrowLeft size={16} /> All openings</button>
    <header className="page-head fam-head"><div><p className="eyebrow">Learning · {family.eco}</p><h1>{family.name}</h1>
      <p className="lead">{plural(family.lines.length, "line")} · {learnedCount} learned{studyCount ? ` · ${studyCount} in study` : ""}{draft ? ` · ${draft.items.length} in the next batch` : ""}</p></div>
      <span className="side-badge"><SideDot side={family.side} />You play {sideName(family.side)}</span></header>
    <div className="fam-layout tree-page">
      <section className="card lb-graph" aria-label="The opening as a tree">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 8 }}><h2>The opening from your side</h2><span className="chip plain">{plural(family.lines.length, "line")}</span></div>
        <div className="lb-legend">
          <span className="ot-learned"><i />Learned</span><span className="ot-study"><i />In study</span>
          <span className="ot-batch"><i />This batch</span><span className="ot-greyed"><i />Your move not kept</span><span><i />A later batch</span></div>
        {walk.length ? <OpeningTree lines={family.lines} walk={walk} side={family.side} state={state} picked={picked} tag={extendedTag}
          onPick={(lineId) => { setPicked(lineId); if (window.innerWidth < 1400) requestAnimationFrame(() => document.querySelector(".lb-detail")?.scrollIntoView({ behavior: "smooth", block: "nearest" })); }} label={`The ${family.lines.length} lines of the ${family.name} as a tree`} />
          : <div className="empty">Loading the tree…</div>}
        <p className="muted small" style={{ margin: "10px 0 0" }}>Main line first, then the lines in the order batches take them. Numbers are this batch's order; percentages are learned lines' chance to pass now.</p>
      </section>
      <div className="stack">{detail}{studyCards}{batchCard}<LearningLoop compact /></div>
    </div>
    {dialog && <div className="lb-dialog-back" role="presentation" onClick={() => setDialog(null)}>
      <div className="card lb-dialog" role="alertdialog" aria-modal="true" aria-labelledby="lb-dialog-title" onClick={(event) => event.stopPropagation()}>
        <p className="eyebrow">A recommendation, not a rule</p>
        <h2 id="lb-dialog-title">Before a new batch</h2>
        {dialog.warnings.map((warning) => <p key={warning.code} className="muted">{warning.text}</p>)}
        <div className="row" style={{ marginTop: 16 }}>
          <button className="btn primary" autoFocus onClick={() => setDialog(null)}>Follow the recommendation</button>
          <button className="btn ghost" onClick={dialog.onAnyway}>{dialog.anyway}</button></div>
      </div></div>}
  </>;
}
