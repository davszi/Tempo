import { useState } from "react";
import { BookOpen, ListTree, Play } from "lucide-react";
import { useApp } from "../lib/app";
import { dayDiff, dayStart, dueAt, isDue } from "../lib/memory";
import type { RepertoireLine } from "../lib/practiceApi";
import { FamilyTree } from "./FamilyTree";
import { DueChip, LineTitle, Meter, SideDot, fmtDate, passText, plural, sideName } from "./common";

/** Repeating mode: the review queue and what comes up next, as one timeline from now into the coming days. */
export function ReviewPage() {
  const { repertoire, now, go, startReview, startReviewOpening } = useApp();
  // Lines under "To relearn" are never due: their reviews pause until they are relearned (R23).
  const lines = (repertoire?.lines ?? []).filter((line) => !line.to_relearn);
  const relearn = (repertoire?.lines ?? []).filter((line) => line.to_relearn);
  const head = <header className="page-head"><p className="eyebrow">REPEATING MODE</p><h1>Recall without hints.</h1>
    <p className="lead">Reviews go by opening: every due line of one opening, the one you are most likely to fail first. A wrong move gets one more try, with no hint; missing it twice, pressing I don't remember, or more mistakes than the line allows ends the line as Again.</p></header>;
  if (!repertoire) return <>{head}<div className="empty">Loading your repertoire…</div></>;
  if (!lines.length && !relearn.length) return <>{head}<div className="empty"><h3>Nothing to review yet</h3>A batch's lines join Repeating after its last study session.<br />
    <button className="btn primary" onClick={() => go("#/learn")}><BookOpen size={16} /> Start an opening</button></div></>;
  const suggested = repertoire.suggested_family_id;
  const suggestedName = lines.find((line) => line.family_id === suggested)?.opening_family;

  const due = lines.filter((line) => isDue(line, now)).sort((a, b) => dueAt(a) - dueAt(b));
  const groups: { day: number; lines: RepertoireLine[] }[] = [];
  lines.filter((line) => !isDue(line, now)).sort((a, b) => dueAt(a) - dueAt(b)).forEach((line) => {
    const day = dayStart(dueAt(line));
    const group = groups.find((item) => item.day === day);
    if (group) group.lines.push(line); else groups.push({ day, lines: [line] });
  });
  const shown = groups.slice(0, 6), later = groups.slice(6);
  const rest = later.reduce((sum, group) => sum + group.lines.length, 0);
  const when = (day: number) => { const days = dayDiff(day, now); return days <= 0 ? "Later today" : days === 1 ? "Tomorrow" : `In ${days} days`; };
  // One row per opening: a review is of the whole opening (R19). Its lines are listed by name under it.
  // The suggested opening comes first, then the one with the most lines.
  const lineRows = (items: RepertoireLine[]) => {
    const openings: RepertoireLine[][] = [];
    items.forEach((line) => {
      const opening = openings.find((group) => group[0].family_id === line.family_id);
      if (opening) opening.push(line); else openings.push([line]);
    });
    openings.sort((a, b) => Number(b[0].family_id === suggested) - Number(a[0].family_id === suggested) || b.length - a.length);
    return <>{openings.map((group) => <OpeningRow key={group[0].family_id} lines={group} />)}</>;
  };
  const groupRow = (group: { day: number; lines: RepertoireLine[] }) => <div className="q-node later" key={group.day}><span className="q-dot" />
    <div className="q-when"><h2>{when(group.day)}</h2><span>{fmtDate(group.day, { weekday: "long", day: "numeric", month: "short" })} · {plural(group.lines.length, "line")}</span></div>
    {lineRows(group.lines)}</div>;

  return <>{head}<section className="card queue" aria-label="Review queue">
    {due.length ? <div className="q-node now"><span className="q-dot" />
      <div className="q-when"><h2>Now</h2><span>{plural(due.length, "line")} ready in {plural(new Set(due.map((line) => line.family_id)).size, "opening")}{suggestedName ? ` · ${suggestedName} first: ${plural(due.filter((line) => line.family_id === suggested).length, "due line")}` : ""}</span><span className="spacer" />
        <button className="btn primary" onClick={() => void (suggested != null ? startReviewOpening(suggested) : startReview())}><Play size={16} /> Review {suggestedName ?? "now"}</button></div>
      {lineRows(due)}</div>
      : <div className="q-node now idle"><span className="q-dot" />
        <div className="q-when"><h2>Now</h2><span>Nothing is due. You're all caught up.</span></div>
        <p className="muted small" style={{ margin: 0 }}>Want to practise anyway? Review any opening below early. It is graded and rescheduled the same way.</p></div>}
    {shown.map(groupRow)}
    {rest > 0 && <details className="more"><summary>Show {plural(rest, "more line")} scheduled later</summary>
      {later.map(groupRow)}</details>}
  </section>
  {relearn.length > 0 && <section className="card relearn-list" aria-label="To relearn" style={{ marginTop: 18 }}>
    <h2>To relearn</h2>
    <p className="muted small">Failed in two reviews in a row: their reviews pause until you relearn them.</p>
    <ul>{relearn.map((line) => <li key={line.line_id}><span><LineTitle line={line} /></span>
      <button className="btn sm primary" onClick={() => go(`#/study/relearn-${line.line_id}`)}><BookOpen size={14} /> Relearn</button></li>)}</ul>
  </section>}</>;
}

/** An opening in the review list: how many of its lines come up, the weakest one's chance to pass,
 *  Review, which plays the opening's lines in turn (R19, R20), and those lines by name, weakest first. */
function OpeningRow({ lines }: { lines: RepertoireLine[] }) {
  const { now, startReviewOpening } = useApp();
  const [tree, setTree] = useState(false);
  const first = lines[0];
  const due = lines.some((line) => isDue(line, now));
  const order = [...lines].sort((a, b) => (a.pass_chance ?? 0) - (b.pass_chance ?? 0));
  const weakest = order[0];
  const soonest = [...lines].sort((a, b) => dueAt(a) - dueAt(b))[0];
  return <div className="mem-row"><SideDot side={first.family_side} />
    <span><b>{first.opening_family}</b><small>{sideName(first.family_side)} · {plural(lines.length, "line")}{due ? " due" : ""}</small></span>
    <span className="mem-meter"><Meter line={weakest} /><small className="muted">{lines.length > 1 && weakest.pass_chance != null ? `Weakest line ${Math.round(weakest.pass_chance * 100)}% to pass` : passText(weakest)}</small></span>
    <DueChip line={soonest} />
    <span className="or-actions">
      <button className={`btn sm ${tree ? "primary" : "ghost"}`} aria-expanded={tree} onClick={() => setTree(!tree)}><ListTree size={14} /> Tree</button>
      <button className={`btn sm ${due ? "primary" : "upcoming-review"}`} onClick={() => void startReviewOpening(first.family_id)}>{due ? "Review" : "Review early"}</button></span>
    <ul className="or-lines">{order.map((line) => <li key={line.line_id}><LineTitle line={line} />
      {line.pass_chance != null && <small>{Math.round(line.pass_chance * 100)}%</small>}</li>)}</ul>
    {tree && <div className="or-tree">
      <div className="lb-legend"><span className="ot-batch"><i />{due ? "Due now" : "Up for review"}</span><span className="ot-learned"><i />Learned</span><span className="ot-relearn"><i />To relearn</span><span className="ot-study"><i />In study</span></div>
      <FamilyTree familyId={first.family_id} mark={lines.map((line) => line.line_id)} label={`The lines of the ${first.opening_family}, with the ones up for review marked`} />
    </div>}</div>;
}
