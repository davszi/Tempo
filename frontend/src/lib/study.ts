// Learning in batches, as the server runs it (docs/topics/learning-redesign and learning-study records).
// The server prepares, checks and stores batches and study sessions; the browser plays the sessions' steps.
import { useSyncExternalStore } from "react";
import { playerTimeZone, practiceRequest } from "./practiceApi";

/** A candidate of the walk: a catalog line, or a joining branch (`line_id` null, its moves up to the join). */
export type BatchItem = { kind: "line" | "join"; line_id: number | null; moves: string[]; cost: number; via?: number };
export type Greyed = { line_id: number; ply: number; instead: string };
export type Warning = { code: "batch_in_study" | "openings_in_study" | "overdue_reviews"; text: string };

export type Suggestion = {
  family_id: number; side: "white" | "black"; main_line_id: number; cap: number;
  items: BatchItem[]; total: number; next: BatchItem | null; walk: number[]; greyed: Greyed[]; warnings: Warning[];
};
export type BatchCheck = { total: number; costs: number[]; conflicts: { index: number; ply: number }[];
  cap: number; over_cap: boolean; greyed: Greyed[] };

export type StudyBatch = {
  batch_id: number; family_id: number; status: "in_study" | "finished";
  created_at: string; finished_at: string | null;
  sessions_done: number; sessions_total: number; next_session: number | null;
  /** Whether a study session finished today counts towards the three (one a day, R14). */
  next_counts_today: boolean; studied_today: boolean;
  window_end_day: string | null; window_passed: boolean; today: string;
  items: { position: number; line_id: number | null; moves: string[]; new_own_moves: number }[];
  total_new_own_moves: number;
};
export type StudySettings = { batch_cap: number; max_openings_in_study: number; study_sessions: number;
  study_window_days: number; fails_to_restudy: number };
export type StudyState = { walks: Record<string, number[]>; main_lines: Record<string, number>;
  settings: StudySettings; batches: StudyBatch[] };

let state: StudyState | null = null;
const listeners = new Set<() => void>();
function publish(next: StudyState) {
  state = next;
  listeners.forEach((listener) => listener());
}

/** Fetch the player's batches again (after signing in, starting a batch or finishing a session). */
export async function refreshStudy() {
  publish(await practiceRequest<StudyState>("study", playerTimeZone()));
  return state!;
}
export function useStudy() {
  return useSyncExternalStore((listener) => { listeners.add(listener); return () => listeners.delete(listener); }, () => state);
}

export const suggestBatch = (familyId: number) => practiceRequest<Suggestion>("batch/suggest", { family_id: familyId });
export const checkBatch = (familyId: number, items: { moves: string[] }[]) =>
  practiceRequest<BatchCheck>("batch/check", { family_id: familyId, items: items.map((item) => ({ moves: item.moves })) });
export async function startBatch(familyId: number, items: { moves: string[] }[]) {
  const batch = await practiceRequest<StudyBatch>("batch/start", { family_id: familyId, items: items.map((item) => ({ moves: item.moves })) });
  await refreshStudy();
  return batch;
}

export type Step = "show" | "fading" | "recall";
export const studyAttempt = (fields: { batch_id: number; session_number: number; step: Step; position: number;
  move_index: number; move_uci: string; response_time_ms?: number }) => practiceRequest<{ correct: boolean }>("study/attempt", fields);
export async function completeStudySession(batchId: number) {
  const result = await practiceRequest<{ counted: boolean; finished: boolean; batch: StudyBatch }>(
    "study/complete", { batch_id: batchId, ...playerTimeZone() });
  await refreshStudy();
  return result;
}
export const relearnAttempt = (fields: { line_id: number; step: Step; move_index: number; move_uci: string; response_time_ms?: number }) =>
  practiceRequest<{ correct: boolean; recorded: boolean }>("relearn/attempt", fields);
export const completeRelearn = (lineId: number) =>
  practiceRequest<{ forced: boolean; next_review_at?: string }>("relearn/complete", { line_id: lineId, ...playerTimeZone() });

export { isOwnPly, sessionStarts, sharedPrefix } from "./studyOrder";
