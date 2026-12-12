import { useSyncExternalStore } from "react";
import { dayOf, type Batch } from "./study";

// Batches are kept in this browser only: the prototype has no backend for them (workstream W2 is not built).
const KEY = "tempo-batches";
const OFFSET_KEY = "tempo-study-day-offset";
const listeners = new Set<() => void>();

function readJson<T>(key: string, fallback: T): T {
  try { return JSON.parse(localStorage.getItem(key) ?? "") as T; } catch { return fallback; }
}
let batches: Batch[] = readJson<Batch[]>(KEY, []);
let dayOffset: number = readJson<number>(OFFSET_KEY, 0);
let snapshot = { batches, dayOffset };

function publish() {
  snapshot = { batches, dayOffset };
  listeners.forEach((listener) => listener());
}
function save() {
  try { localStorage.setItem(KEY, JSON.stringify(batches)); localStorage.setItem(OFFSET_KEY, JSON.stringify(dayOffset)); } catch { /* keep it in memory */ }
  publish();
}

export function putBatch(batch: Batch) {
  batches = batches.some((item) => item.id === batch.id) ? batches.map((item) => (item.id === batch.id ? batch : item)) : [...batches, batch];
  save();
}
export function dropBatch(id: string) {
  batches = batches.filter((item) => item.id !== id);
  save();
}
/** Prototype only: pretend the calendar is `days` ahead, to see sessions 2 and 3 without waiting. */
export function setDayOffset(days: number) {
  dayOffset = Math.max(0, days);
  save();
}
export function studyToday(now: number, offset = dayOffset) {
  return dayOf(now, offset);
}
export function useStudy() {
  return useSyncExternalStore((listener) => { listeners.add(listener); return () => listeners.delete(listener); }, () => snapshot);
}
