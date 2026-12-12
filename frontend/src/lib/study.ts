// Study sessions of a batch (R12–R14 of docs/open/learning-repeating-redesign.md), local prototype.
// Proposal pending team confirmation.

/** Study sessions per batch (R14). */
export const STUDY_SESSIONS = 3;
/** Days the sessions should fit in, session 1 on day 0 (R14). */
export const STUDY_WINDOW_DAYS = 4;
/** Openings with a batch in study before the app warns (R11). */
export const MAX_OPENINGS_IN_STUDY = 3;

export type StudySession = { day: string; at: number };
export type Batch = {
  id: string;
  family: string;
  lineIds: number[];
  createdAt: number;
  /** prepared: shown on the graph, not started; studying: in its sessions; done: its lines are in Repeating. */
  status: "prepared" | "studying" | "done";
  /** Sessions that counted, at most one per day. */
  sessions: StudySession[];
  /** First day of the current four-day window; a new one starts after a pause (R14). */
  windowStart: string | null;
};

/** A local calendar day as YYYY-MM-DD, `offset` days from `now`. */
export function dayOf(now: number, offset = 0) {
  const date = new Date(now);
  date.setDate(date.getDate() + offset);
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
}
/** Whole days from day `a` to day `b`. */
export function daysBetween(a: string, b: string) {
  return Math.round((Date.parse(`${b}T12:00:00`) - Date.parse(`${a}T12:00:00`)) / 86_400_000);
}
const addDays = (day: string, days: number) => dayOf(Date.parse(`${day}T12:00:00`), days);

export type StudyState = {
  done: number;
  finished: boolean;
  /** The session number played next, 1 to 3. */
  next: number;
  /** Whether a session played today counts towards the three (one per day). */
  countsToday: boolean;
  /** Whether the four-day window has passed with sessions left; the next session starts a new one. */
  windowExpired: boolean;
  /** Last day of the current window, or null before session 1. */
  windowEnd: string | null;
};

export function studyState(batch: Pick<Batch, "sessions" | "windowStart">, today: string): StudyState {
  const done = batch.sessions.length;
  const last = batch.sessions.at(-1)?.day;
  const windowExpired = batch.windowStart != null && done < STUDY_SESSIONS && daysBetween(batch.windowStart, today) >= STUDY_WINDOW_DAYS;
  return {
    done,
    finished: done >= STUDY_SESSIONS,
    next: Math.min(done + 1, STUDY_SESSIONS),
    countsToday: !last || daysBetween(last, today) > 0,
    windowExpired,
    windowEnd: batch.windowStart ? addDays(windowExpired ? today : batch.windowStart, STUDY_WINDOW_DAYS - 1) : null,
  };
}

/** The batch after a finished session today: counted when it is the first of the day (R14), else unchanged. */
export function recordSession(batch: Batch, today: string, at: number): Batch {
  const state = studyState(batch, today);
  if (state.finished || !state.countsToday) return batch;
  const windowStart = !batch.windowStart || state.windowExpired ? today : batch.windowStart;
  const sessions = [...batch.sessions, { day: today, at }];
  return { ...batch, windowStart, sessions, status: sessions.length >= STUDY_SESSIONS ? "done" : "studying" };
}
