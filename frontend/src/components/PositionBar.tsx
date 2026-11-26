import { useEffect, useState } from "react";

export function PositionBar({ fen, flipped, drawn }: { fen: string; flipped: boolean; drawn: boolean }) {
  const [result, setResult] = useState<{ fen: string; score: number }>();
  useEffect(() => {
    if (drawn) return;
    const worker = new Worker(new URL("../lib/positionEvaluation.worker.ts", import.meta.url), { type: "module" });
    worker.onmessage = ({ data }: MessageEvent<number>) => setResult({ fen, score: data });
    worker.postMessage(fen);
    return () => worker.terminate();
  }, [fen, drawn]);

  const score = drawn ? 0 : result?.fen === fen ? result.score : undefined;
  const rounded = Math.round((score ?? 0) * 10) / 10;
  const mate = Math.abs(rounded) === 100;
  const label = score === undefined ? "…" : mate ? "M" : (rounded > 0 ? "+" : "") + rounded.toFixed(1);
  const description = score === undefined ? "Evaluating position" : mate
    ? `${score > 0 ? "White" : "Black"} has mate`
    : `Position estimate: ${label} pawns from White’s perspective`;
  const whitePercent = mate ? (rounded > 0 ? 100 : 0) : 50 + 46 * Math.tanh(rounded / 4);
  return <div className="position-bar" role="img" aria-label={description} title={description}>
    <span className="position-white" style={{ height: whitePercent + "%", [flipped ? "top" : "bottom"]: 0 }} />
    <span className="position-score" style={{ [flipped === (rounded >= 0) ? "top" : "bottom"]: 3, color: rounded >= 0 ? "#191919" : "#fff" }}>{label}</span>
  </div>;
}
