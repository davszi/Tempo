import { useCallback, useEffect } from "react";
import { useApp } from "../lib/app";
import { refreshStudy, useStudy } from "../lib/study";
import { OpeningTree, type LineKind, type LineState } from "./OpeningTree";

/** One opening's tree, for a screen that is not the opening's own page: learned lines with their chance to pass,
 *  lines in study, the rest grey. `mark` picks out the lines this screen is about. Moves stay out of the labels,
 *  so the tree never gives an answer away during a review or a study session. */
export function FamilyTree({ familyId, mark, markKind = "batch", markLabel, current, label }: {
  familyId: number; mark: number[]; markKind?: LineKind; markLabel?: string; current?: number | null; label: string;
}) {
  const { families, repertoire } = useApp();
  const study = useStudy();
  useEffect(() => { if (!study) void refreshStudy().catch(() => undefined); }, [study]);
  const family = families.find((item) => item.lines[0]?.family_id === familyId);
  const state = useCallback((lineId: number): LineState => {
    const rep = repertoire?.lines.find((line) => line.line_id === lineId);
    if (mark.includes(lineId)) return { kind: markKind, pass: rep?.pass_chance, note: markLabel };
    if (rep) return rep.to_relearn ? { kind: "relearn" } : { kind: "learned", pass: rep.pass_chance };
    if (study?.batches.some((batch) => batch.status === "in_study" && batch.items.some((item) => item.line_id === lineId))) return { kind: "study" };
    return { kind: "later" };
  }, [repertoire, study, mark, markKind, markLabel]);
  if (!family) return <div className="empty">Loading the tree…</div>;
  const walk = study?.walks[String(familyId)] ?? family.lines.map((line) => line.line_id);
  return <OpeningTree lines={family.lines} walk={walk} side={family.side} state={state} picked={current} label={label} hideMoves />;
}
