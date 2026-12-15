import { useEffect, useMemo, useState } from "react";
import { lineLabel } from "../lib/catalog";
import { positionAt } from "../lib/learning";
import { isOwnPly } from "../lib/study";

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
const RH = 44, DX = 78, X0 = 24, TOP = 34, NAME = 20;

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
 * learned line's chance to pass now. On narrow screens the tree becomes a list (R10, R26).
 */
export function OpeningTree({ lines, walk, side, state, picked, onPick, label, hideMoves }: {
  lines: TreeLine[]; walk: number[]; side: "white" | "black";
  state: (lineId: number) => LineState;
  picked?: number | null; onPick?: (lineId: number) => void; label: string;
  /** Leave the moves out of the labels' tooltips, where they would give an answer away. */
  hideMoves?: boolean;
}) {
  const narrow = useNarrow();
  // Room for the longest name, after the step number or pass chance when the tree shows them.
  const badges = lines.some((line) => { const info = state(line.line_id); return info.step != null || info.pass != null; });
  const nameAt = badges ? 66 : 22;
  const nameRoom = useMemo(() => Math.round(Math.max(0, ...lines.map((line) => lineLabel(line).length)) * NAME * 0.54) + nameAt + 24, [lines, nameAt]);
  const tree = useMemo(() => treeLayout(lines, walk, 0, nameRoom), [lines, walk, nameRoom]);
  const { nodes, leaves } = tree;

  // Which nodes lead to a line of the player's (learned, in study or in this batch), and which branch away from
  // them at one of the player's own choice points (dotted, as the record's explorer draws them).
  const marks = useMemo(() => {
    const focus = new Set<number>();
    for (const leaf of leaves) {
      const kind = state(leaf.leaf!.line_id).kind;
      if (kind === "greyed" || kind === "later") continue;
      for (let id = leaf.id; id >= 0; id = nodes[id].parent) focus.add(id);
    }
    const grey = new Set<number>();
    const markAll = (id: number) => { grey.add(id); nodes[id].kids.forEach(markAll); };
    for (const id of focus) {
      const node = nodes[id];
      if (!node.leaf && isOwnPly(node.end, side)) node.kids.forEach((kid) => { if (!focus.has(kid)) markAll(kid); });
    }
    for (const leaf of leaves) {
      if (state(leaf.leaf!.line_id).kind !== "greyed") continue;
      for (let id = leaf.id; id >= 0 && !focus.has(id); id = nodes[id].parent) grey.add(id);
    }
    return { focus, grey };
  }, [nodes, leaves, side, state]);

  if (!lines.length) return null;
  const status = (id: number) => marks.focus.has(id) ? "in" : marks.grey.has(id) ? "grey" : "out";

  if (narrow) {
    return <ol className="otl" aria-label={label}>{leaves.map((leaf) => {
      const line = leaf.leaf!;
      const info = state(line.line_id);
      const parent = leaf.parent >= 0 ? nodes[leaf.parent] : null;
      const moves = line.moves_uci.split(" ");
      const where = parent && parent.end > 0 ? `after ${numbered(moves, parent.end - 1, parent.end)}` : numbered(moves, 0, Math.min(4, moves.length));
      return <li key={line.line_id}>
        <button type="button" className={`otl-row k-${info.kind} e-${status(leaf.id)} ${picked === line.line_id ? "on" : ""}`} disabled={!onPick}
          onClick={() => onPick?.(line.line_id)} style={{ paddingLeft: 10 + Math.min(leaf.depth, 6) * 7 }}>
          <i className={`otl-dot k-${info.kind} p-${passTone(info.pass)}`} aria-hidden="true" />
          <span className="otl-name"><b>{lineLabel(line)}</b><small>{hideMoves ? "" : `${where} · `}{info.note ?? lineKindLabel[info.kind]}</small></span>
          {info.step != null && <em className="otl-step">{info.step}</em>}
          {info.pass != null && <em className={`otl-pass p-${passTone(info.pass)}`}>{Math.round(info.pass * 100)}%</em>}
        </button></li>;
    })}</ol>;
  }

  return <RailTree lines={lines} walk={walk} state={state} picked={picked} onPick={onPick} label={label} hideMoves={hideMoves} />;
}

const ROW = 30, PLY = 11, RAIL_TOP = 18, RAIL_LABEL = 330;

/**
 * The opening drawn as rails, one row per line in walk order (main line first): each line leaves the row above it
 * that shares the most moves with it, at the move where they part, and runs to its last move.
 */
function RailTree({ lines, walk, state, picked, onPick, label, hideMoves }: {
  lines: TreeLine[]; walk: number[]; state: (lineId: number) => LineState;
  picked?: number | null; onPick?: (lineId: number) => void; label: string; hideMoves?: boolean;
}) {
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
  const width = maxPly * PLY + RAIL_LABEL + 30;
  const height = rows.length * ROW + RAIL_TOP;
  const y = (index: number) => RAIL_TOP + index * ROW;
  const x = (ply: number) => 14 + ply * PLY;

  return <div className="otree" role="group" aria-label={label}><div className="otree-in" style={{ width, height }}>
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
        style={{ top: y(index) - ROW / 2 + 2, left: x(row.end) + 12, height: ROW - 4 }}
        title={`${row.line.name} · ${info.note ?? lineKindLabel[info.kind]}${row.split && !hideMoves ? ` · leaves the line above at ${row.split}` : ""}`}
        onClick={() => onPick?.(row.line.line_id)}>
        {info.step != null && <em>{info.step}</em>}
        <span>{lineLabel(row.line)}</span>
        {info.pass != null && <b className={`p-${passTone(info.pass)}`}>{Math.round(info.pass * 100)}%</b>}
      </button>;
    })}
  </div></div>;
}
