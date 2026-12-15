import { DAY, passChance } from "../lib/memory";
import type { Repertoire, RepertoireLine } from "../lib/practiceApi";
import { useNarrow } from "./OpeningTree";
import { fmtDate } from "./common";

/** The four stations of the loop every batch goes round (Learning overview, Figure 3), clockwise from the top left. */
const LOOP = [
  { mode: "Learning", title: "Ask for a batch", text: "Tap “Learn a new batch”: the app suggests the next part of the opening, the main line first." },
  { mode: "Learning", title: "Study it on 3 days", text: "Study session 1: see the moves, then less and less help. Sessions 2 and 3: play them from memory." },
  { mode: "Repeating", title: "Repeating keeps it", text: "Each line comes back for a review when its pass chance falls to 90%; the gaps grow longer." },
  { mode: "Learning", title: "Next batch, if you want", text: "Nothing is prepared until you tap again; the app never asks. Your opening gets a new branch." },
];
const FLOW = ["you start it", "after session 3", "when you are ready", "and again"];

/** The learning loop as the Learning overview draws it; a list on narrow screens or when `compact`. */
export function LearningLoop({ compact = false }: { compact?: boolean }) {
  const narrow = useNarrow();
  if (compact || narrow) {
    return <section className="card loop-card" aria-label="How Learning works">
      <p className="eyebrow">HOW LEARNING WORKS</p>
      <ol className="loop-list">{LOOP.map((step, index) => <li key={step.title} className={step.mode === "Repeating" ? "rep" : ""}>
        <span className="loop-n">{index + 1}</span><div><small>{step.mode}</small><b>{step.title}</b><p>{step.text}</p></div></li>)}</ol>
      <p className="loop-back"><span aria-hidden="true">↺</span> then back to 1 for the next batch</p>
    </section>;
  }
  const cards = [[24, 22], [686, 22], [686, 352], [24, 352]] as const;
  const flows = [["M314 96C424 48 576 48 686 96", 500, 44, "middle"], ["M846 222C870 270 870 312 846 352", 878, 292, "start"],
    ["M686 448C576 496 424 496 314 448", 500, 512, "middle"], ["M154 352C130 312 130 270 154 222", 122, 292, "end"]] as const;
  return <figure className="card loop-fig">
    <svg viewBox="0 0 1000 540" role="img" aria-label="A loop of four steps around an opening: 1 ask for a batch, 2 study it on three days, 3 Repeating keeps it, 4 the next batch, only if you ask, then back to 1. In the middle the opening grows: batch 1 is in Repeating, batch 2 is being studied and the later parts, dotted, are not prepared yet.">
      <defs><marker id="loop-ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path className="loop-ahead" d="M0 0L10 5L0 10Z" /></marker></defs>
      {flows.map(([d, x, y, anchor], index) => <g key={d}><path className="loop-flow" d={d} markerEnd="url(#loop-ah)" />
        <text className="loop-flowt" x={x} y={y} textAnchor={anchor}>{FLOW[index]}</text></g>)}
      <text className="loop-head" x={500} y={142} textAnchor="middle">Your opening</text>
      <path className="loop-br later" d="M400 300C440 300 470 176 600 172" />
      <path className="loop-br later" d="M560 300C595 300 605 372 650 372" />
      <path className="loop-br study" d="M470 300C510 300 525 238 640 236" />
      <path className="loop-br rep" d="M335 300H665" />
      {[335, 400, 470, 560, 665].map((x) => <circle key={x} className="loop-nd" cx={x} cy={300} r={6} />)}
      <text className="loop-brt rep" x={335} y={334}>batch 1 · in Repeating</text>
      <text className="loop-brt study" x={640} y={222} textAnchor="end">batch 2 · in study</text>
      <text className="loop-brt later" x={650} y={402} textAnchor="end">later parts · not prepared yet</text>
      {LOOP.map((step, index) => {
        const [x, y] = cards[index];
        const h = index < 2 ? 200 : 176;
        return <g key={step.title}>
          <rect className={`loop-box ${step.mode === "Repeating" ? "rep" : ""}`} x={x} y={y} width={290} height={h} rx={14} />
          <circle className="loop-num" cx={x + 30} cy={y + 32} r={16} /><text className="loop-numt" x={x + 30} y={y + 38} textAnchor="middle">{index + 1}</text>
          <text className="loop-mode" x={x + 56} y={y + 28}>{step.mode}</text>
          <text className="loop-title" x={x + 56} y={y + 50}>{step.title}</text>
          <foreignObject x={x + 18} y={y + 64} width={256} height={h - 70}><p className="loop-text">{step.text}</p></foreignObject>
        </g>;
      })}
    </svg>
    <figcaption className="loop-legend"><span className="rep"><i />learned, kept by Repeating</span><span className="study"><i />the batch in study</span><span className="later"><i />later parts, prepared only when you ask</span></figcaption>
  </figure>;
}

/** Recall of one move `days` after the last review at stability `stability` (the FSRS-6 curve the backend uses). */
function recallAfter(stability: number, days: number, decay: number) {
  const factor = 0.9 ** (-1 / decay) - 1;
  return (1 + factor * days / stability) ** -decay;
}

/**
 * One learned line's memory (Learning overview, Figure 1, for the player's own line): its pass chance from the last
 * review on, falling until the review date at 90% and on to the forgetting date below `forget_pass`. Earlier
 * reviews are marked on the time axis with their grades.
 */
export function MemoryChart({ line, repertoire, now }: { line: RepertoireLine; repertoire: Repertoire; now: number }) {
  if (line.stability_days == null || line.last_reviewed_at == null) {
    return <p className="muted small">Its memory curve starts with its first review{line.to_relearn ? "" : `, ${fmtDate(line.next_review_at)}`}.</p>;
  }
  const start = Date.parse(line.reviews[0]?.at ?? line.last_reviewed_at);
  const last = Date.parse(line.last_reviewed_at);
  const due = Date.parse(line.next_review_at);
  const forget = line.forget_at ? Date.parse(line.forget_at) : due + 30 * DAY;
  const end = Math.max(forget + 3 * DAY, now + DAY);
  const W = 520, H = 250, L = 58, R = 505, T = 18, B = 192;
  const X = (time: number) => L + (R - L) * Math.sqrt(Math.max(0, time - start) / (end - start));
  const Y = (p: number) => B - (B - T) * p;
  const pass = (time: number) => passChance(recallAfter(line.stability_days!, Math.max(0, time - last) / DAY, repertoire.decay),
    line.moves, line.mistake_limit, repertoire.retry_chance);
  const points = Array.from({ length: 161 }, (_, i) => last + (end - last) * (i / 160) ** 2).map((time) => `${X(time).toFixed(1)},${Y(pass(time)).toFixed(1)}`).join(" ");
  const ticks = [start, last, now, due, forget].filter((time, index, all) => all.findIndex((other) => Math.abs(X(other) - X(time)) < 74) === index);
  const tone = { Again: "g1", Hard: "g2", Good: "g3", Easy: "g4" } as const;
  return <figure className="mem-chart">
    <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Chance to pass a review of this line: ${Math.round((line.pass_chance ?? 0) * 100)}% now, 90% on its review date ${fmtDate(due)}, below ${Math.round(repertoire.forget_pass * 100)}% from ${line.forget_at ? fmtDate(forget) : "later"}.`}>
      {[1, 0.5, 0].map((p) => <g key={p}><line className="mc-grid" x1={L} x2={R} y1={Y(p)} y2={Y(p)} /><text className="mc-ax" x={L - 8} y={Y(p) + 4} textAnchor="end">{p * 100}%</text></g>)}
      <line className="mc-target" x1={L} x2={R} y1={Y(repertoire.target_recall)} y2={Y(repertoire.target_recall)} />
      <text className="mc-ax target" x={L - 8} y={Y(repertoire.target_recall) + 4} textAnchor="end">90%</text>
      <line className="mc-forget" x1={L} x2={R} y1={Y(repertoire.forget_pass)} y2={Y(repertoire.forget_pass)} />
      <text className="mc-ax forget" x={L - 8} y={Y(repertoire.forget_pass) + 4} textAnchor="end">{Math.round(repertoire.forget_pass * 100)}%</text>
      <polyline className="mc-curve" points={points} />
      {line.reviews.map((review, index) => <circle key={index} className={`mc-review ${tone[review.grade]}`} cx={X(Date.parse(review.at))} cy={B + 14} r={5}><title>{fmtDate(review.at)} · {review.grade}</title></circle>)}
      <line className="mc-now" x1={X(now)} x2={X(now)} y1={T} y2={B} />
      <circle className="mc-dot due" cx={X(due)} cy={Y(pass(due))} r={6} />
      {line.forget_at && <circle className="mc-dot forget" cx={X(forget)} cy={Y(pass(forget))} r={6} />}
      <circle className="mc-dot now" cx={X(now)} cy={Y(pass(now))} r={5} />
      {ticks.map((time) => <text key={time} className="mc-ax" x={X(time)} y={H - 18} textAnchor="middle">
        {time === now ? "now" : time === due ? "review" : time === forget ? "forgotten" : fmtDate(time, { day: "numeric", month: "short" })}</text>)}
    </svg>
    <figcaption className="muted small">The chance to pass a review if you never review it again. Dots under the axis are your past reviews; the review comes at 90%{line.forget_at ? `, and from ${fmtDate(forget)} it is below ${Math.round(repertoire.forget_pass * 100)}%: most likely forgotten` : ""}.</figcaption>
  </figure>;
}
