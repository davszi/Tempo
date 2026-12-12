import { useMemo } from "react";
import { lineLabel } from "../lib/catalog";
import { sharedPrefix } from "../lib/batches";
import type { OpeningLine } from "../lib/practiceApi";
import { positionAt } from "../lib/learning";

/** How a line shows on the opening's graph (R10): learned, being studied, in the prepared batch, an own move not kept, or later. */
export type TreeStatus = "learned" | "study" | "batch" | "option" | "later";
export const treeStatusLabel: Record<TreeStatus, string> = {
  learned: "Learned, in Repeating", study: "Being studied", batch: "In the prepared batch",
  option: "Your move not kept here", later: "Not learned yet",
};

const ROW = 26, DX = 13, TOP = 14, LABEL = 300;

/**
 * The opening from the player's side as a tree (proposal R10, the Your repertoire mockup): the shared start on the
 * left, branches to the right, one row per line in depth-first order, each line drawn from where it leaves the rows above.
 */
export function OpeningTree({ lines, status, pass, onPick, picked }: {
  lines: OpeningLine[];
  status: (line: OpeningLine) => TreeStatus;
  pass?: Map<number, number | null>;
  onPick?: (line: OpeningLine) => void;
  picked?: number | null;
}) {
  const rows = useMemo(() => {
    const parts = lines.map((line) => line.moves_uci.split(" "));
    return lines.map((line, index) => {
      let parent = -1, branch = 0;
      for (let other = 0; other < index; other++) {
        const shared = sharedPrefix(parts[index], parts[other]);
        if (shared > branch) { branch = shared; parent = other; }
      }
      const san = positionAt(parts[index], parts[index].length).history();
      const at = Math.min(branch, parts[index].length - 1);
      return { line, parent, branch, end: parts[index].length, splitMove: `${Math.floor(at / 2) + 1}${at % 2 ? "…" : "."}${san[at]}` };
    });
  }, [lines]);
  const maxPly = Math.max(1, ...rows.map((row) => row.end));
  const width = maxPly * DX + LABEL + 24;
  const height = rows.length * ROW + TOP;
  const y = (index: number) => TOP + index * ROW;
  const x = (ply: number) => 12 + ply * DX;

  return <div className="otree"><div className="otree-in" role="list" aria-label="Lines of this opening as a tree" style={{ width, height }}>
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} aria-hidden="true">
      {rows.map((row, index) => {
        const kind = status(row.line);
        const startY = row.parent < 0 ? y(index) : y(row.parent);
        const sx = x(row.branch);
        return <g key={row.line.line_id} className={`ot-${kind} ${picked === row.line.line_id ? "ot-picked" : ""}`}>
          <path d={`M${sx},${startY} V${y(index)} H${x(row.end)}`} className="ot-path" />
          <circle cx={x(row.end)} cy={y(index)} r={4} className="ot-end" />
        </g>;
      })}
    </svg>
    {rows.map((row, index) => {
      const kind = status(row.line);
      const chance = pass?.get(row.line.line_id);
      return <button key={row.line.line_id} role="listitem" type="button" disabled={!onPick}
        className={`ot-label ot-${kind} ${picked === row.line.line_id ? "on" : ""}`}
        style={{ top: y(index) - ROW / 2 + 1, left: x(row.end) + 10, height: ROW - 2 }}
        title={`${row.line.name} · ${treeStatusLabel[kind]}${index ? ` · leaves the line above at ${row.splitMove}` : ""}`}
        onClick={() => onPick?.(row.line)}>
        <span>{lineLabel(row.line)}</span>
        {chance != null && <b>{Math.round(chance * 100)}%</b>}
      </button>;
    })}
  </div></div>;
}
