import { useCallback, useEffect, useMemo, useState } from "react";
import { ArrowLeft, BookOpen, CalendarDays, Layers, ListTree, Play, Plus, RotateCcw, Search, X } from "lucide-react";
import { useApp } from "../lib/app";
import { type Family, lineLabel } from "../lib/catalog";
import { dueInfo, isDue } from "../lib/memory";
import { refreshStudy, useStudy, type StudyBatch } from "../lib/study";
import type { RepertoireLine } from "../lib/practiceApi";
import { OpeningTree, passTone, type LineState } from "./OpeningTree";
import { MemoryChart } from "./LearningCharts";
import { OpeningPreview } from "./LearnPage";
import { SideDot, fmtDate, plural, sideName } from "./common";

const gradeClass = { Again: "g1", Hard: "g2", Good: "g3", Easy: "g4" } as const;

/** The repertoire (Repertoire record, R26): one card per opening, or one opening's lines when `family` is given. */
export function RepertoirePage({ family }: { family?: string }) {
  const study = useStudy();
  useEffect(() => { void refreshStudy().catch(() => undefined); }, []);
  return family ? <OpeningLines name={family} batches={study?.batches ?? []} walks={study?.walks ?? {}} />
    : <RepertoireOpenings batches={study?.batches ?? []} />;
}

/** What one opening asks of the player today, and how much of it is learned (R26, section 3). */
function openingState(family: Family, lines: RepertoireLine[], batches: StudyBatch[], now: number) {
  const id = family.lines[0]?.family_id;
  const learned = lines.filter((line) => line.family_id === id);
  const relearn = learned.filter((line) => line.to_relearn);
  const due = learned.filter((line) => !line.to_relearn && isDue(line, now));
  const inStudy = batches.filter((batch) => batch.family_id === id && batch.status === "in_study");
  const studyDue = inStudy.filter((batch) => batch.next_counts_today);
  const studyIds = new Set(inStudy.flatMap((batch) => batch.items.map((item) => item.line_id)).filter((lineId) => lineId != null));
  const tested = learned.filter((line) => !line.to_relearn && line.pass_chance != null);
  const weakest = tested.length ? tested.reduce((low, line) => (line.pass_chance! < low.pass_chance! ? line : low)) : undefined;
  const nextReview = Math.min(...learned.filter((line) => !line.to_relearn).map((line) => Date.parse(line.next_review_at)));
  return { family, id, learned, relearn, due, inStudy, studyDue, studyCount: studyIds.size, weakest, nextReview };
}
type OpeningState = ReturnType<typeof openingState>;

/** Most urgent first (R26, "Relearn, reviews, study"): lines to relearn, then reviews due, then a study session due. */
function urgency(state: OpeningState) {
  return state.relearn.length ? 0 : state.due.length ? 1 : state.studyDue.length ? 2 : 3;
}

function RepertoireOpenings({ batches }: { batches: StudyBatch[] }) {
  const { repertoire, families, now, go, startReviewOpening } = useApp();
  const [query, setQuery] = useState("");
  const [side, setSide] = useState<"all" | "white" | "black">("all");
  const [hovered, setHovered] = useState<string | null>(null);
  const head = <header className="page-head"><p className="eyebrow">REPERTOIRE</p><h1>Your openings, at a glance.</h1>
    <p className="lead">What you have learned, what needs reviewing and what needs relearning, one card per opening.</p></header>;
  if (!repertoire || !families.length) return <>{head}<div className="skel-grid" aria-label="Loading">{[0, 1, 2, 3].map((n) => <div key={n} className="skel-card" />)}</div></>;

  const states = families.map((family) => openingState(family, repertoire.lines, batches, now))
    .filter((state) => state.learned.length || state.inStudy.length)
    .sort((a, b) => urgency(a) - urgency(b) || b.relearn.length - a.relearn.length || b.due.length - a.due.length
      || a.nextReview - b.nextReview || a.family.name.localeCompare(b.family.name));
  const today = {
    relearn: states.reduce((sum, state) => sum + state.relearn.length, 0),
    reviewOpenings: states.filter((state) => state.due.length).length,
    reviews: states.reduce((sum, state) => sum + state.due.length, 0),
    study: states.reduce((sum, state) => sum + state.studyDue.length, 0),
  };
  const term = query.trim().toLowerCase();
  const shown = states.filter((state) => (side === "all" || state.family.side === side)
    && (!term || `${state.family.name} ${state.family.eco}`.toLowerCase().includes(term)));
  const start = <button className="fam start-opening" onClick={() => go("#/learn")}><Plus size={22} /><b>Start an opening</b><small>Pick one in Learning</small></button>;

  if (!states.length) {
    return <>{head}<div className="card"><div className="steps">
      <div><span className="step-n">1</span><b>Learn a batch</b><small>Pick an opening in Learning and study its first batch on three days.</small></div>
      <div><span className="step-n">2</span><b>It lands here</b><small>Each learned line with its chance to pass a review today.</small></div>
      <div><span className="step-n">3</span><b>Review in time</b><small>A line comes back when that chance falls to 90%.</small></div></div>
      <div style={{ textAlign: "center", marginTop: 18 }}><button className="btn primary" onClick={() => go("#/learn")}><BookOpen size={16} /> Start an opening</button></div></div></>;
  }

  return <>{head}
    <section className="today-row" aria-label="What today asks">
      <div className={`today-item ${today.relearn ? "bad" : ""}`}><b>{today.relearn}</b><span>{today.relearn === 1 ? "line" : "lines"} to relearn</span></div>
      <div className={`today-item ${today.reviews ? "warn" : ""}`}><b>{today.reviews}</b><span>{today.reviews === 1 ? "review" : "reviews"} due in {plural(today.reviewOpenings, "opening")}</span></div>
      <div className={`today-item ${today.study ? "study" : ""}`}><b>{today.study}</b><span>{today.study === 1 ? "study session" : "study sessions"} due</span></div>
    </section>
    <div className="controls">
      <label className="search"><Search size={18} /><span className="sr">Search your openings</span>
        <input type="search" placeholder="Search by opening or ECO" value={query} onChange={(event) => setQuery(event.target.value)} autoComplete="off" /></label>
      <div className="chips">{([["all", "All sides"], ["white", "White"], ["black", "Black"]] as const).map(([value, label]) =>
        <button key={value} className={`fchip ${side === value ? "on" : ""}`} onClick={() => setSide(value)}>{label}</button>)}</div>
    </div>
    <div className="fam-grid rep-cards">{shown.map((state) => {
      const { family, learned, relearn, due, inStudy, studyDue, studyCount, weakest } = state;
      const total = family.lines.length;
      const learnedShare = (learned.length / total) * 100, studyShare = (studyCount / total) * 100;
      const open = () => go(`#/repertoire/${encodeURIComponent(family.name)}`);
      return <article key={family.name} className="fam rep-card" onPointerEnter={(event) => { if (event.pointerType !== "touch") setHovered(family.name); }} onPointerLeave={() => setHovered(null)}>
        <button className="rep-card-board" onClick={open} aria-label={`Show the lines of ${family.name}`}>
          <OpeningPreview line={family.root} flipped={family.side === "black"} playing={hovered === family.name} /></button>
        <div className="fam-body"><h3>{family.name}</h3>
          <div className="fam-meta"><span className="side-tag"><SideDot side={family.side} />{sideName(family.side)}</span><span>{family.eco}</span></div>
          <div className="state-chips">
            {inStudy.length > 0 && <span className="chip study">In study</span>}
            {learned.length > 0 && <span className="chip plain">In Repeating</span>}
            {relearn.length > 0 && <span className="chip bad">{relearn.length} to relearn</span>}
            {due.length > 0 && <span className="chip warn">{due.length} due</span>}</div>
          <div className="batch-bar" aria-label={`${learned.length} learned, ${studyCount} in study, ${total - learned.length - studyCount} not learned of ${total} lines`}>
            <i className="learned" style={{ width: `${learnedShare}%` }} /><i className="study" style={{ width: `${studyShare}%` }} /></div>
          <small className="muted">{learned.length} learned · {studyCount} in study · {total - learned.length - studyCount} not learned</small>
          {weakest && <small className={`weak p-${passTone(weakest.pass_chance)}`}>Weakest line {Math.round(weakest.pass_chance! * 100)}% to pass now</small>}
          <p className="next-step">{relearn.length ? `Relearn ${relearn.length === 1 ? "a line" : `${relearn.length} lines`} you missed twice.`
            : due.length ? `${plural(due.length, "line")} due for review.`
            : studyDue.length ? `Study session ${studyDue[0].next_session} is ready today.`
            : inStudy.length ? "The next study session counts from tomorrow."
            : learned.length && Number.isFinite(state.nextReview) ? `Next review ${fmtDate(state.nextReview)}.` : ""}</p>
          <div className="row rc-actions">
            {due.length > 0 && <button className="btn sm primary" onClick={() => void startReviewOpening(state.id!)}><RotateCcw size={14} /> Review opening</button>}
            {!due.length && studyDue.length > 0 && <button className="btn sm primary" onClick={() => go(`#/study/${studyDue[0].batch_id}`)}><Play size={14} /> Study session {studyDue[0].next_session}</button>}
            <button className="btn sm ghost" onClick={open}><ListTree size={14} /> Show lines</button></div>
        </div></article>;
    })}{start}</div>
    {!shown.length && <div className="empty">No opening matches.</div>}
  </>;
}

/** "Show lines" (R26, section 4): the opening as a tree, learned lines with their pass chance, never their moves. */
function OpeningLines({ name, batches, walks }: { name: string; batches: StudyBatch[]; walks: Record<string, number[]> }) {
  const { repertoire, families, now, go, startReview, startReviewOpening } = useApp();
  const [picked, setPicked] = useState<number | null>(null);
  useEffect(() => setPicked(null), [name]);
  const family = families.find((item) => item.name === name);
  const state = useMemo(() => family && repertoire ? openingState(family, repertoire.lines, batches, now) : null, [family, repertoire, batches, now]);
  const lineState = useCallback((lineId: number): LineState => {
    const rep = state?.learned.find((line) => line.line_id === lineId);
    if (rep) return rep.to_relearn ? { kind: "relearn" } : { kind: "learned", pass: rep.pass_chance };
    if (state?.inStudy.some((batch) => batch.items.some((item) => item.line_id === lineId))) return { kind: "study" };
    return { kind: "later" };
  }, [state]);
  if (!family || !repertoire || !state) {
    return families.length && repertoire ? <div className="empty"><h3>Opening not found</h3>
      <button className="btn ghost" onClick={() => go("#/repertoire")}>Back to your repertoire</button></div>
      : <div className="empty">Loading your repertoire…</div>;
  }
  const { learned, relearn, due, inStudy, studyDue } = state;
  const walk = walks[String(state.id)] ?? family.lines.map((line) => line.line_id);
  const selected = picked != null ? learned.find((line) => line.line_id === picked) : undefined;
  const pick = (lineId: number) => {
    setPicked(learned.some((line) => line.line_id === lineId) ? lineId : null);
    if (window.innerWidth < 1400) requestAnimationFrame(() => document.querySelector(".line-menu")?.scrollIntoView({ behavior: "smooth", block: "nearest" }));
  };

  return <>
    <button className="back" onClick={() => go("#/repertoire")}><ArrowLeft size={16} /> Your repertoire</button>
    <header className="page-head fam-head"><div><p className="eyebrow">REPERTOIRE · {family.eco}</p><h1>{family.name}</h1>
      <p className="lead">{learned.length} of {plural(family.lines.length, "line")} learned{due.length ? ` · ${due.length} due` : ""}{relearn.length ? ` · ${relearn.length} to relearn` : ""}{inStudy.length ? " · a batch in study" : ""}</p></div>
      <span className="side-badge"><SideDot side={family.side} />You play {sideName(family.side)}</span></header>
    <div className="row" style={{ marginBottom: 18 }}>
      {due.length > 0 && <button className="btn primary" onClick={() => void startReviewOpening(state.id!)}><RotateCcw size={16} /> Review opening ({due.length} due)</button>}
      {studyDue.length > 0 && <button className={`btn ${due.length ? "ghost" : "primary"}`} onClick={() => go(`#/study/${studyDue[0].batch_id}`)}><Play size={16} /> Study session {studyDue[0].next_session}</button>}
      <button className="btn ghost" onClick={() => go(`#/family/${encodeURIComponent(family.name)}`)}><Layers size={16} /> Learn a new batch</button>
    </div>
    {relearn.length > 0 && <section className="card relearn-list" aria-label="To relearn">
      <h2>To relearn</h2>
      <p className="muted small">Failed in two reviews in a row. Their reviews pause until you relearn them.</p>
      <ul>{relearn.map((line) => <li key={line.line_id}><span>{lineLabel(line)}</span>
        <button className="btn sm primary" onClick={() => go(`#/study/relearn-${line.line_id}`)}><BookOpen size={14} /> Relearn</button></li>)}</ul>
    </section>}
    <div className="fam-layout tree-page">
      <section className="card" aria-label="The opening's lines">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 8 }}><h2>Your lines</h2><span className="muted small">tap a learned line</span></div>
        <div className="lb-legend"><span className="ot-learned"><i />Learned</span><span className="ot-relearn"><i />To relearn</span>
          <span className="ot-study"><i />In study</span><span><i />Not learned</span></div>
        <OpeningTree lines={family.lines} walk={walk} side={family.side} state={lineState} picked={picked} onPick={pick}
          label={`The lines of the ${family.name}: learned lines with their chance to pass now`} />
        <p className="muted small" style={{ margin: "10px 0 0" }}>Learned lines show their chance to pass a review today; the rest are grey. The moves are never shown here, so the view cannot give the answers away.</p>
      </section>
      <div className="stack">{selected ? <LineMenu line={selected} onClose={() => setPicked(null)} onReview={() => void startReview(selected.line_id)}
        onRelearn={() => go(`#/study/relearn-${selected.line_id}`)} />
        : <section className="card muted small" style={{ padding: 18 }}>Tap a learned line on the tree to review it, relearn it or see how its memory fades.</section>}</div>
    </div>
  </>;
}

/** The menu of one learned line (R26 section 4): Review and Relearn, or only Relearn under "To relearn". */
function LineMenu({ line, onClose, onReview, onRelearn }: { line: RepertoireLine; onClose: () => void; onReview: () => void; onRelearn: () => void }) {
  const { repertoire, now } = useApp();
  if (!repertoire) return null;
  const info = dueInfo(line, now, repertoire.target_recall);
  return <aside className="card line-menu" aria-label="Selected line">
    <div className="row" style={{ justifyContent: "space-between" }}><p className="eyebrow" style={{ margin: 0 }}>{line.eco} · {plural(line.moves, "move")}</p>
      <button className="btn sm quiet" aria-label="Close" onClick={onClose}><X size={14} /></button></div>
    <h2>{lineLabel(line)}</h2>
    {line.to_relearn ? <p className="chip bad">To relearn: its reviews are paused</p>
      : <div className="big-status"><b className={`p-${passTone(line.pass_chance)}`}>{line.pass_chance == null ? "Not reviewed yet" : `${Math.round(line.pass_chance * 100)}% chance to pass now`}</b><small>{info.long}</small></div>}
    <div className="detail-actions">
      {!line.to_relearn && <button className="btn primary" onClick={onReview}><RotateCcw size={16} /> Review</button>}
      <button className={`btn ${line.to_relearn ? "primary" : "ghost"}`} onClick={onRelearn}><BookOpen size={16} /> Relearn</button></div>
    <p className="muted small">{line.to_relearn ? "Relearning takes it off “To relearn”; its next review then comes like a newly studied line's."
      : "Review is a normal review of this line alone. Relearn is one short session like study session 1; you choosing it is not recorded."}</p>
    {!line.to_relearn && <><h3 style={{ marginTop: 14 }}>How its memory fades</h3><MemoryChart line={line} repertoire={repertoire} now={now} /></>}
    <div className="facts">
      <div className="fact"><span>Learned</span><b>{fmtDate(line.learned_at, { day: "numeric", month: "short" })}</b></div>
      <div className="fact"><span>Next review</span><b>{line.to_relearn ? "Paused" : isDue(line, now) ? "Now" : fmtDate(line.next_review_at, { day: "numeric", month: "short" })}</b></div>
      <div className="fact"><span><CalendarDays size={12} /> Forgotten from</span><b>{line.forget_at && !line.to_relearn ? fmtDate(line.forget_at, { day: "numeric", month: "short" }) : "—"}</b></div>
      <div className="fact"><span>Reviews</span><b>{line.reviews.length ? line.reviews.slice(-5).map((review) => <span key={review.at} className={`gt${gradeClass[review.grade].slice(1)}`}>{review.grade[0]}</span>) : "None yet"}</b></div>
    </div>
  </aside>;
}
