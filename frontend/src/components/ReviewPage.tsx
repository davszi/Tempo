import { BookOpen, Play } from "lucide-react";
import { useApp } from "../lib/app";
import { dayDiff, dayStart, dueAt, isDue } from "../lib/memory";
import type { RepertoireLine } from "../lib/practiceApi";
import { LineTitle, MemRow, fmtDate, plural } from "./common";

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
  const lineRows = (items: RepertoireLine[]) => <>
    {items.slice(0, 5).map((line) => <MemRow key={line.line_id} line={line} />)}
    {items.length > 5 && <details className="more">
      <summary>Show {plural(items.length - 5, "more line")}</summary>
      {items.slice(5).map((line) => <MemRow key={line.line_id} line={line} />)}
    </details>}
  </>;
  const groupRow = (group: { day: number; lines: RepertoireLine[] }) => <div className="q-node later" key={group.day}><span className="q-dot" />
    <div className="q-when"><h2>{when(group.day)}</h2><span>{fmtDate(group.day, { weekday: "long", day: "numeric", month: "short" })} · {plural(group.lines.length, "line")}</span></div>
    {lineRows(group.lines)}</div>;

  return <>{head}<section className="card queue" aria-label="Review queue">
    {due.length ? <div className="q-node now"><span className="q-dot" />
      <div className="q-when"><h2>Now</h2><span>{plural(due.length, "line")} ready{suggestedName ? ` · ${suggestedName} first: ${plural(due.filter((line) => line.family_id === suggested).length, "due line")}` : ""}</span><span className="spacer" />
        <button className="btn primary" onClick={() => void (suggested != null ? startReviewOpening(suggested) : startReview())}><Play size={16} /> Review {suggestedName ?? "now"}</button></div>
      {lineRows(due)}</div>
      : <div className="q-node now idle"><span className="q-dot" />
        <div className="q-when"><h2>Now</h2><span>Nothing is due. You're all caught up.</span></div>
        <p className="muted small" style={{ margin: 0 }}>Want to practise anyway? Pick any line below. It is graded and rescheduled the same way.</p></div>}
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
