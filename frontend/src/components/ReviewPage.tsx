import { BookOpen, Play } from "lucide-react";
import { useApp } from "../lib/app";
import { dayDiff, dayStart, dueAt, isDue } from "../lib/memory";
import type { RepertoireLine } from "../lib/practiceApi";
import { LoadingRows, MemRow, fmtDate, plural } from "./common";

/** Repeating mode: the review queue and what comes up next, as one timeline from now into the coming days. */
export function ReviewPage() {
  const { repertoire, now, go, startReview } = useApp();
  const lines = repertoire?.lines ?? [];
  const head = <header className="page-head"><p className="eyebrow">REPEATING MODE</p><h1>Recall without hints.</h1>
    <p className="lead">Play your side from memory. A wrong move gets one more try, with no hint. Missing a move twice, pressing I don't remember, or more mistakes than the line allows ends the review as Again. The moves you missed are shown when it ends.</p></header>;
  if (!repertoire) return <>{head}<LoadingRows label="Loading your repertoire" /></>;
  if (!lines.length) return <>{head}<div className="empty"><h3>Your repertoire is empty</h3>Lines appear here automatically after you learn them.<br />
    <button className="btn primary" onClick={() => go("#/learn")}><BookOpen size={16} /> Learn your first line</button></div></>;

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
      <div className="q-when"><h2>Now</h2><span>{plural(due.length, "line")} ready · most overdue first</span><span className="spacer" />
        <button className="btn primary" onClick={() => void startReview()}><Play size={16} /> Start review</button></div>
      {lineRows(due)}</div>
      : <div className="q-node now idle"><span className="q-dot" />
        <div className="q-when"><h2>Now</h2><span>Nothing is due. You're all caught up.</span><span className="spacer" />
          {groups.length > 0 && <button className="btn ghost" onClick={() => void startReview(groups[0].lines[0].line_id)}><Play size={16} /> Review early</button>}</div>
        <p className="muted small" style={{ margin: 0 }}>Want to practise anyway? Pick any line below. It is graded and rescheduled the same way.</p></div>}
    {shown.map(groupRow)}
    {rest > 0 && <details className="more"><summary>Show {plural(rest, "more line")} scheduled later</summary>
      {later.map(groupRow)}</details>}
  </section></>;
}
