/* What the player sees about a learned line's memory. "Days until you forget" (OPEN.md product to-do 1)
   is defined as the days until the scheduled review: next_review_at - now, the moment the line's
   predicted pass chance falls to the scheduler's target of 90%. */
export const DAY = 86_400_000;

export const dayStart = (time: number) => { const day = new Date(time); day.setHours(0, 0, 0, 0); return day.getTime(); };
export const dayDiff = (a: number, b: number) => Math.round((dayStart(a) - dayStart(b)) / DAY);
const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? "" : "s"}`;

type Memory = { next_review_at: string; stability_days: number | null };
export type Tone = "" | "warn" | "bad" | "plain";
export type DueInfo = { text: string; long: string; tone: Tone };

export const dueAt = (line: Memory) => Date.parse(line.next_review_at);
export const isDue = (line: Memory, now: number) => dueAt(line) <= now;

/**
 * Chance of recalling a line at `now`, from the FSRS-6 forgetting curve the backend uses:
 * (1 + factor · elapsed days / stability) ^ −decay, which falls to 90% after `stability` days.
 * Null before the first review.
 */
export function recallNow(line: { stability_days: number | null; last_reviewed_at: string | null }, now: number, decay: number) {
  if (line.stability_days == null || line.last_reviewed_at == null) return null;
  const elapsed = Math.max(0, (now - Date.parse(line.last_reviewed_at)) / DAY);
  const factor = 0.9 ** (-1 / decay) - 1;
  return (1 + factor * elapsed / line.stability_days) ** -decay;
}

/**
 * Chance a review passes: at most `limit` mistakes among `moves` moves, each recalled with chance
 * `recall` independently, and every missed move retried right with chance `retry` (session grading
 * record, section 11.7; the backend's `p_pass`).
 */
export function passChance(recall: number, moves: number, limit: number, retry: number) {
  let total = 0, ways = 1;
  for (let k = 0; k <= Math.min(limit, moves); k++) {
    total += ways * ((1 - recall) * retry) ** k * recall ** (moves - k);
    ways = ways * (moves - k) / (k + 1);
  }
  return total;
}

/** When a not-yet-due first review opens, in local time: "tomorrow from 04:00". */
export function firstReviewWhen(due: number, now: number) {
  const days = dayDiff(due, now);
  const day = days <= 0 ? "today" : days === 1 ? "tomorrow" : new Date(due).toLocaleDateString(undefined, { weekday: "long" });
  return `${day} from ${new Date(due).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" })}`;
}

export function dueInfo(line: Memory, now: number, target: number): DueInfo {
  const due = dueAt(line), days = dayDiff(due, now), percent = Math.round(target * 100);
  if (line.stability_days == null) {
    if (due <= now) return { text: "First test ready", long: "Learned, not tested yet. The first recall test starts its memory clock.", tone: "" };
    const text = days === 0 ? "First test later today" : days === 1 ? "First test tomorrow" : `First test in ${plural(days, "day")}`;
    return { text, long: `Learned, not tested yet. The first test is scheduled for ${firstReviewWhen(due, now)}. You can review early for a grade.`, tone: "plain" };
  }
  if (days < 0) return { text: `Overdue ${plural(-days, "day")}`, long: `Overdue by ${plural(-days, "day")}: the chance to pass is already below ${percent}%.`, tone: "bad" };
  if (due <= now) return { text: "Due now", long: `Due today: the chance to pass has reached ${percent}%.`, tone: "warn" };
  if (days === 0) return { text: "Due later today", long: `The chance to pass drops to ${percent}% later today.`, tone: "warn" };
  return { text: `${plural(days, "day")} left`, long: `≈ ${plural(days, "day")} until the chance to pass drops below ${percent}%.`, tone: "plain" };
}

/** Colour band for a pass chance: at or above target, within 10 points of it, or lower. */
export function passLevel(chance: number, target: number) {
  return chance >= target ? "ok" : chance >= target - 0.1 ? "mid" : "low";
}

export type TimelineDay = { index: number; day: number; lines: number[]; late: number };

/** Reviews per day for the next `count` days; day 0 also holds everything overdue. */
export function timeline<T extends Memory>(lines: T[], now: number, count = 30) {
  const today = dayStart(now);
  const days = Array.from({ length: count }, (_, index) => {
    const day = today + index * DAY;
    const due = lines.map((line, i) => ({ line, i })).filter(({ line }) =>
      index === 0 ? dueAt(line) < day + DAY : dayStart(dueAt(line)) === day);
    return { index, day, lines: due.map(({ i }) => i), late: index === 0 ? due.filter(({ line }) => dueAt(line) < today).length : 0 };
  });
  const later = lines.filter((line) => dueAt(line) >= today + count * DAY).length;
  return { days, later };
}
