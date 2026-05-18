"use client";

import { useState } from "react";
import { runInvestigation } from "@/lib/api";

export function CopilotPanel({ paymentId }: { paymentId: string }) {
  const [query, setQuery] = useState(
    "Explain why this payment is risky and what the investigator should do next."
  );
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<string | null>(null);
  const [citations, setCitations] = useState<string[]>([]);
  const [trace, setTrace] = useState<Record<string, unknown> | null>(null);
  const [showTrace, setShowTrace] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function investigate() {
    setLoading(true);
    setError(null);
    try {
      const result = await runInvestigation(paymentId, query);
      setReport(result.report);
      setCitations(result.citations);
      setTrace(result.trace);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h3 style={{ marginTop: 0 }}>Investigation copilot</h3>
      <p style={{ color: "var(--muted)", fontSize: "0.85rem" }}>
        Planner → Gather (SQL + RAG + Graph) → Compliance → Reasoning
      </p>
      <textarea rows={3} value={query} onChange={(e) => setQuery(e.target.value)} />
      <div style={{ marginTop: "0.75rem" }}>
        <button type="button" onClick={investigate} disabled={loading}>
          {loading ? "Running agents…" : "Run investigation"}
        </button>
      </div>
      {error && <p style={{ color: "var(--risk-high)" }}>{error}</p>}
      {report && (
        <>
          <div className="report" style={{ marginTop: "1rem" }}>
            {report}
          </div>
          {citations.length > 0 && (
            <p style={{ fontSize: "0.8rem", color: "var(--muted)" }}>
              Citations: {citations.join(", ")}
            </p>
          )}
          {trace && (
            <div style={{ marginTop: "0.75rem" }}>
              <button
                type="button"
                onClick={() => setShowTrace(!showTrace)}
                style={{
                  background: "transparent",
                  color: "var(--accent)",
                  border: "1px solid var(--border)",
                }}
              >
                {showTrace ? "Hide" : "Show"} agent trace
              </button>
              {showTrace && (
                <pre
                  style={{
                    fontSize: "0.75rem",
                    overflow: "auto",
                    maxHeight: "300px",
                    marginTop: "0.5rem",
                  }}
                >
                  {JSON.stringify(trace, null, 2)}
                </pre>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}
