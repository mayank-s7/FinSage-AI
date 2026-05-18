import Link from "next/link";
import { fetchPolicies } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function PoliciesPage() {
  let policies: Awaited<ReturnType<typeof fetchPolicies>> = [];
  let error: string | null = null;
  try {
    policies = await fetchPolicies();
  } catch {
    error = "Could not load policies. Is the API running?";
  }

  return (
    <div className="container">
      <header>
        <h1>Policy corpus</h1>
        <p>Synthetic demo policies used by the Retrieval and Compliance agents (RAG).</p>
      </header>

      {error && <div className="card" style={{ color: "var(--risk-high)" }}>{error}</div>}

      <div className="card">
        <p style={{ color: "var(--muted)", fontSize: "0.85rem" }}>
          Not legal advice. Mapped to P2P rule codes in your payment export.
        </p>
        <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
          {policies.map((p) => (
            <li
              key={p.slug}
              style={{
                padding: "0.75rem 0",
                borderBottom: "1px solid var(--border)",
              }}
            >
              <strong>{p.title}</strong>
              <div style={{ color: "var(--muted)", fontSize: "0.8rem", marginTop: "0.25rem" }}>
                {p.rule_codes.join(", ") || "—"}
              </div>
            </li>
          ))}
        </ul>
      </div>
      <p>
        <Link href="/">← Back to queue</Link>
      </p>
    </div>
  );
}
