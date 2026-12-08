export const sides = ["white", "black", "both"] as const;
export type Side = typeof sides[number];
export type FamilySide = "white" | "black";
export const sideLabels: Record<Side, string> = { white: "White", black: "Black", both: "Both" };
export type Grade = "Again" | "Hard" | "Good" | "Easy";

export type OpeningLine = {
  line_id: number;
  opening_family: string;
  family_side: FamilySide;
  name: string;
  eco: string;
  moves_uci: string;
  parent_line_id: number | null;
  learnable: boolean;
  learned: boolean;
};

/** How a finished Repeating review was graded (docs/topics/session-grading, section 3). */
export type Grading = {
  grade: Grade;
  /** Why the review ended (session grading record, section 11.2). */
  ended: "finished" | "double_miss" | "gave_up" | "over_limit";
  moves: number;
  mistakes: number;
  limit: number;
  mean_ms: number | null;
  band: "fast" | "normal" | "slow" | "very_slow";
};

export type Session = {
  status: "choose_side" | "play" | "complete";
  session_id: string;
  line_id: number;
  name: string;
  mode?: "learning" | "repeating";
  side: Side | null;
  available_sides: Side[];
  move_index: number;
  total_plies: number;
  played_moves: string[];
  hint: string | null;
  /** Repeating only: the name of the stored route whose move order this review plays; null for the line's own order. */
  route?: string | null;
  correct?: boolean;
  fsrs_rating?: Grade | null;
  /** Repeating only: the move that was expected after a wrong one. */
  expected_move?: string | null;
  /** Repeating only, once the review is complete: the grade and how it was reached. */
  grading?: Grading | null;
};

export type ReviewStart = Session | { status: "learn_first" | "none_due" };

/** One learned line, as returned by /api/repertoire. */
export type RepertoireLine = {
  line_id: number;
  opening_family: string;
  family_side: FamilySide;
  name: string;
  eco: string;
  moves_uci: string;
  learned_at: string;
  last_reviewed_at: string | null;
  next_review_at: string;
  /** FSRS stability in days; null until the first review. */
  stability_days: number | null;
  /** FSRS recall of one player move now; null until the first review. */
  recall: number | null;
  /** Player moves M in this line from the side of its last review (family side before any review). */
  moves: number;
  /** Most mistakes a review of this line may have without being Again. */
  mistake_limit: number;
  /** Chance a review now passes (at most mistake_limit mistakes in M moves, each followed by a right retry); null until the first review. */
  pass_chance: number | null;
  reviews: { at: string; grade: Grade; side: string | null }[];
};

/** `decay` is the FSRS-6 forgetting-curve decay (w20), used to keep recall current between fetches.
 * `target_recall` is the pass chance every line is due at (move-recall record, section 3.3), and
 * `retry_chance` the chance a missed move's retry is right (session grading record, section 11.7). */
export type Repertoire = { now: string; target_recall: number; retry_chance: number; decay: number; lines: RepertoireLine[] };

/** The browser's IANA time zone as a request field, or nothing when the browser cannot tell (the server then uses UTC). */
export function playerTimeZone(): { time_zone?: string } {
  try {
    const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    return zone ? { time_zone: zone } : {};
  } catch {
    return {};
  }
}

export async function practiceRequest<T>(path: string, fields: object = {}, signal?: AbortSignal): Promise<T> {
  let playerId = localStorage.getItem("tempo-player");
  if (!playerId) {
    playerId = crypto.randomUUID();
    localStorage.setItem("tempo-player", playerId);
  }
  const response = await fetch("/api/" + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ player_id: playerId, ...fields }),
    signal,
  });
  if (!response.headers.get("content-type")?.includes("application/json")) {
    throw new Error("Cannot reach TEMPO. Start the Python backend and try again.");
  }
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "The request failed.");
  return result;
}
