export const sides = ["white", "black", "both"] as const;
export type Side = typeof sides[number];
export type FamilySide = "white" | "black";
export const sideLabels: Record<Side, string> = { white: "White", black: "Black", both: "Both" };
export type Grade = "Again" | "Hard" | "Good" | "Easy";

export type OpeningLine = {
  line_id: number;
  /** The opening family's ID, which the batch and review-session endpoints take. */
  family_id: number;
  opening_family: string;
  family_side: FamilySide;
  name: string;
  eco: string;
  moves_uci: string;
  parent_line_id: number | null;
  learnable: boolean;
  learned: boolean;
  /** Master games reaching the line's end position (catalog rebuild data); used to pick a main line. */
  master_games?: number | null;
  /** The player's own moves the catalog rebuild added to a short line (rule CR13); 0 for every other row. */
  own_moves_added: number;
  /** The rebuild replaced the last originally stored move, the opponent's, when it extended the line. */
  original_move_changed: boolean;
};

/** How a finished Repeating review was graded (docs/topics/session-grading, section 3). */
export type Grading = {
  grade: Grade;
  /** Why the review ended (session grading record, section 4.1). */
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
  name: string | null;
  mode?: "learning" | "repeating";
  side: Side | null;
  available_sides: Side[];
  move_index: number;
  total_plies: number;
  played_moves: string[];
  hint: string | null;
  /** Repeating only: the name of the stored route whose move order this review plays; null for the line's own order. */
  route?: string | null;
  /** Repeating only: a replay from the result screen, saved as practice and never graded for the schedule. */
  practice?: boolean;
  /** The opening's name. A review shows only this while it runs; `name` is null until the review ends (R28). */
  opening?: string;
  /** Repeating: the ply a part-way line of a review session starts at; the moves before count as recalled (R20). */
  start_index?: number;
  /** A review session of one opening (R19, R20): how many lines are left after this one. */
  queue?: { family_id: number; remaining: number; total: number } | null;
  correct?: boolean;
  fsrs_rating?: Grade | null;
  /** Repeating only, once the review is complete: the grade and how it was reached. */
  grading?: Grading | null;
  /** Repeating only, once the review is complete: what the player missed (session grading record, section 4.1). */
  corrections?: Corrections;
};

/** The corrections shown after a review: each missed move with the right one, then the untested rest. */
export type Corrections = {
  /** The move order this review played, in UCI. */
  moves: string[];
  /** Each missed move: the wrong attempts (empty after "I don't remember") and the right move. */
  missed: { move_index: number; played: string[]; expected: string }[];
  /** Where an early end stopped; the moves from here on were not tested. Null when the review was finished. */
  ended_at: number | null;
};

export type ReviewStart = Session | { status: "learn_first" | "none_due" };

/** One learned line, as returned by /api/repertoire. */
export type RepertoireLine = {
  line_id: number;
  family_id: number;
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
  /** Failed reviews (Again) in a row; FAILS_TO_RESTUDY of them put the line under "To relearn" (R23). */
  fails_in_row: number;
  /** Under "To relearn": its reviews pause until it is relearned (R23). */
  to_relearn: boolean;
  /** The first day the pass chance, never reviewed again, falls below `forget_pass`; null before the first review (R29). */
  forget_at: string | null;
};

/** `decay` is the FSRS-6 forgetting-curve decay (w20), used to keep recall current between fetches.
 * `target_recall` is the pass chance every line is due at (move-recall record, section 3.3), and
 * `retry_chance` the chance a missed move's retry is right (session grading record, section 3.8). */
export type Repertoire = { now: string; target_recall: number; retry_chance: number; forget_pass: number; decay: number;
  lines: RepertoireLine[];
  /** The opening a review session would start with (R19): most due lines, then the lowest pass chance among them. */
  suggested_family_id: number | null };

/** The browser's IANA time zone as a request field, or nothing when the browser cannot tell (the server then uses UTC). */
export function playerTimeZone(): { time_zone?: string } {
  try {
    const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    return zone ? { time_zone: zone } : {};
  } catch {
    return {};
  }
}

/** Leave a running review as the page goes away: the request outlives the page and its answer is not read. */
export function leaveReview(sessionId: string) {
  const playerId = localStorage.getItem("tempo-player");
  void fetch("/api/review/abandon", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ player_id: playerId, session_id: sessionId }),
    keepalive: true,
  }).catch(() => undefined);
}

/** A random version-4 UUID. `crypto.randomUUID` exists only on HTTPS and localhost, so a phone that opens a
 * development server by its Wi-Fi address gets the same kind of ID from `crypto.getRandomValues`. */
export function newPlayerId(): string {
  if (typeof crypto.randomUUID === "function") return crypto.randomUUID();
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const hex = [...bytes].map((byte) => byte.toString(16).padStart(2, "0")).join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}

export async function practiceRequest<T>(path: string, fields: object = {}, signal?: AbortSignal): Promise<T> {
  let playerId = localStorage.getItem("tempo-player");
  if (!playerId) {
    playerId = newPlayerId();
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
