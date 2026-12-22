import { useEffect, useMemo, useState, type ReactNode } from "react";
import { lineLabel } from "../lib/catalog";
import { positionAt } from "../lib/learning";

/** How a line shows on the tree (Opening tree and Repertoire records): learned with its pass chance, to relearn,
 * in study, in the batch being prepared (with its walk step), an own move not kept (rule 1), or a later batch. */
export type LineKind = "learned" | "relearn" | "study" | "batch" | "greyed" | "later";
export type LineState = { kind: LineKind; pass?: number | null; step?: number; /** Replaces the kind's usual label. */ note?: string };
export const lineKindLabel: Record<LineKind, string> = {
  learned: "Learned", relearn: "To relearn", study: "In study", batch: "In this batch",
  greyed: "Your move not kept here", later: "A later batch",
};
type TreeLine = { line_id: number; name: string; opening_family: string; moves_uci: string };
type Node = { id: number; parent: number; start: number; end: number; prefix: string[]; leaf?: TreeLine; depth: number;
  kids: number[]; x: number; y: number };

// Drawn in the units of the record's batch explorer: it scales with the page and keeps labels of at least 11 px.
const RH = 44, DX = 78, X0 = 24, TOP = 34;

/** The pass chance colour of a learned line: the same bands as the Repertoire's chips. */
export const passTone = (pass: number | null | undefined) => pass == null ? "none" : pass >= 0.9 ? "high" : pass >= 0.75 ? "mid" : "low";

/** Move numbers and SAN for plies [from, to) of `moves`, e.g. "4.Nf3 Bg4 5.Be2". */
export function numbered(moves: string[], from: number, to: number) {
  const san = positionAt(moves, to).history();
  return san.slice(from, to).map((move, index) => {
    const ply = from + index;
    return ply % 2 === 0 ? `${ply / 2 + 1}.${move}` : index === 0 ? `${Math.floor(ply / 2) + 1}…${move}` : move;
  }).join(" ");
}

/** The opening's lines as a tree: the shared start, a node at each split and one leaf per line, leaves in walk order. */
export function treeLayout(lines: TreeLine[], walk: number[], fit = 0, LABEL = 290) {
  const rank = new Map(walk.map((id, index) => [id, index]));
  const sorted = [...lines].sort((a, b) => (rank.get(a.line_id) ?? 1e9) - (rank.get(b.line_id) ?? 1e9) || a.line_id - b.line_id);
  const parts = sorted.map((line) => line.moves_uci.split(" "));
  const nodes: Node[] = [];
  const leafNode = (member: number, parent: number, depth: number, start: number) => {
    const id = nodes.length;
    nodes.push({ id, parent, start, end: parts[member].length, prefix: parts[member], depth, kids: [], x: 0, y: 0, leaf: sorted[member] });
    return id;
  };
  const build = (members: number[], from: number, parent: number, depth: number): number => {
    if (members.length === 1) return leafNode(members[0], parent, depth, from);
    // Extend while every member plays the same next move and none ends here.
    let end = from;
    while (members.every((m) => parts[m].length > end) && members.every((m) => parts[m][end] === parts[members[0]][end])) end++;
    const id = nodes.length;
    nodes.push({ id, parent, start: from, end, prefix: parts[members[0]].slice(0, end), depth, kids: [], x: 0, y: 0 });
    const groups = new Map<string, number[]>();
    for (const m of members) {
      const key = parts[m].length === end ? `=${m}` : parts[m][end];   // a line that ends here is its own leaf
      groups.set(key, [...(groups.get(key) ?? []), m]);
    }
    for (const group of [...groups.values()].sort((a, b) => Math.min(...a) - Math.min(...b))) {
      nodes[id].kids.push(group.length === 1 && parts[group[0]].length === end ? leafNode(group[0], id, depth + 1, end) : build(group, end, id, depth + 1));
    }
    return id;
  };
  if (sorted.length) build(sorted.map((_, index) => index), 0, -1, 0);
  const leaves = nodes.filter((node) => node.leaf);
  const maxDepth = Math.max(0, ...nodes.map((node) => node.depth));
  // Fit the tree to its box: the splits move closer together, never under 26 px apart.
  const dx = fit ? Math.max(26, Math.min(DX, (fit - LABEL - X0 - 8) / (maxDepth + 1))) : DX;
  const leafX = X0 + (maxDepth + 1) * dx;
  leaves.forEach((node, index) => { node.x = leafX; node.y = TOP + index * RH; });
  for (const node of [...nodes].reverse()) {
    if (node.leaf) continue;
    const ys = node.kids.map((kid) => nodes[kid].y);
    node.x = X0 + node.depth * dx;
    node.y = (Math.min(...ys) + Math.max(...ys)) / 2;
  }
  return { nodes, leaves, width: leafX + LABEL, height: TOP + leaves.length * RH };
}

export function useNarrow(query = "(max-width: 640px)") {
  const [narrow, setNarrow] = useState(() => typeof matchMedia === "function" && matchMedia(query).matches);
  useEffect(() => {
    if (typeof matchMedia !== "function") return;
    const media = matchMedia(query);
    const update = () => setNarrow(media.matches);
    media.addEventListener("change", update);
    return () => media.removeEventListener("change", update);
  }, [query]);
  return narrow;
}

/**
 * The opening from the player's side as a tree (Opening tree record; the Batching record's explorer). Edges where
 * the opponent chooses are blue, where you choose your colour; at your own choice points the moves you do not keep
 * are dotted, and lines no batch has reached yet are faded. Leaves show the walk step of a line in the batch, or a
 * learned line's chance to pass now. Phones get the same graph, drawn tighter (R10, R26).
 */
export function OpeningTree({ lines, walk, state, picked, onPick, label, hideMoves, tag }: {
  lines: TreeLine[]; walk: number[]; side: "white" | "black";
  state: (lineId: number) => LineState;
  picked?: number | null; onPick?: (lineId: number) => void; label: string;
  /** Leave the moves out of the labels' tooltips, where they would give an answer away. */
  hideMoves?: boolean;
  /** Something to show after a line's name; Learning marks extended lines here. Phones leave it out: it would be cut off. */
  tag?: (lineId: number) => ReactNode;
}) {
  const narrow = useNarrow();
  if (!lines.length) return null;

  // Phones get the same graph, drawn tighter, with taller rows to tap; long names scroll sideways.
  return <RailTree lines={lines} walk={walk} state={state} picked={picked} onPick={onPick} label={label} hideMoves={hideMoves} tag={narrow ? undefined : tag} compact={narrow} />;
}

const ROW_WIDE = 30, PLY_WIDE = 11, RAIL_TOP = 18, RAIL_LABEL = 330;

/**
 * The opening drawn as rails, one row per line in walk order (main line first): each line leaves the row above it
 * that shares the most moves with it, at the move where they part, and runs to its last move.
 */
function RailTree({ lines, walk, state, picked, onPick, label, hideMoves, tag, compact }: {
  lines: TreeLine[]; walk: number[]; state: (lineId: number) => LineState;
  picked?: number | null; onPick?: (lineId: number) => void; label: string; hideMoves?: boolean;
  tag?: (lineId: number) => ReactNode; compact?: boolean;
}) {
  const ROW = compact ? 36 : ROW_WIDE, PLY = compact ? 6 : PLY_WIDE, LABEL = compact ? 250 : RAIL_LABEL;
  const rows = useMemo(() => {
    const order = new Map(walk.map((lineId, index) => [lineId, index]));
    const sorted = [...lines].sort((a, b) => (order.get(a.line_id) ?? 1e6 + a.line_id) - (order.get(b.line_id) ?? 1e6 + b.line_id));
    const parts = sorted.map((line) => line.moves_uci.split(" "));
    return sorted.map((line, index) => {
      let parent = -1, branch = 0;
      for (let other = 0; other < index; other++) {
        let shared = 0;
        while (shared < parts[index].length && shared < parts[other].length && parts[index][shared] === parts[other][shared]) shared++;
        if (shared > branch) { branch = shared; parent = other; }
      }
      const at = Math.min(branch, parts[index].length - 1);
      return { line, parent, branch, end: parts[index].length, split: index ? numbered(parts[index], at, at + 1) : "" };
    });
  }, [lines, walk]);
  const maxPly = Math.max(1, ...rows.map((row) => row.end));
  const width = maxPly * PLY + LABEL + 30;
  const height = rows.length * ROW + RAIL_TOP;
  const y = (index: number) => RAIL_TOP + index * ROW;
  const x = (ply: number) => (compact ? 10 : 14) + ply * PLY;

  return <div className={`otree${compact ? " compact" : ""}`} role="group" aria-label={label}><div className="otree-in" style={{ width, height }}>
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} aria-hidden="true">
      {rows.map((row, index) => {
        const kind = state(row.line.line_id).kind;
        const startY = row.parent < 0 ? y(index) : y(row.parent);
        return <g key={row.line.line_id} className={`ot-${kind} ${picked === row.line.line_id ? "ot-picked" : ""}`}>
          <path d={`M${x(row.branch)},${startY} V${y(index)} H${x(row.end)}`} className="ot-path" />
          <circle cx={x(row.end)} cy={y(index)} r={5} className="ot-end" />
        </g>;
      })}
    </svg>
    {rows.map((row, index) => {
      const info = state(row.line.line_id);
      return <button key={row.line.line_id} type="button" disabled={!onPick}
        className={`ot-label ot-${info.kind} ${picked === row.line.line_id ? "on" : ""}`}
        style={{ top: y(index) - ROW / 2 + 2, left: x(row.end) + (compact ? 8 : 12), height: ROW - 4 }}
        title={`${row.line.name} · ${info.note ?? lineKindLabel[info.kind]}${row.split && !hideMoves ? ` · leaves the line above at ${row.split}` : ""}`}
        onClick={() => onPick?.(row.line.line_id)}>
        {info.step != null && <em>{info.step}</em>}
        <span>{lineLabel(row.line)}</span>{tag?.(row.line.line_id)}
        {info.pass != null && <b className={`p-${passTone(info.pass)}`}>{Math.round(info.pass * 100)}%</b>}
      </button>;
    })}
  </div></div>;
}
