import Link from "next/link";
import { fetchPayments } from "@/lib/api";

export const dynamic = "force-dynamic";

function riskClass(score: number | null) {
  if (score == null) return "";
  if (score >= 15) return "high";
  return "";
}

export default async function HomePage({
  searchParams,
}: {
  searchParams: { country?: string; min_risk?: string };
}) {
  const country = searchParams.country || undefined;
  const minRisk = searchParams.min_risk ? parseFloat(searchParams.min_risk) : 1;

  let data: Awaited<ReturnType<typeof fetchPayments>> | null = null;
  let error: string | null = null;
  try {
    data = await fetchPayments({ limit: 50, min_risk: minRisk, vendor_country: country });
  } catch {
    error = "API unavailable. Start the backend (see README).";
  }

  return (
    <div className="container">
      <header>
        <h1>FinSage AI</h1>
        <p>P2P payment risk queue — multi-agent investigation copilot</p>
      </header>

      <form className="card" method="get" style={{ display: "flex", gap: "1rem", flexWrap: "wrap" }}>
        <label>
          Country{" "}
          <input name="country" placeholder="e.g. AO" defaultValue={country} style={{ width: "80px" }} />
        </label>
        <label>
          Min risk{" "}
          <input name="min_risk" type="number" step="0.1" defaultValue={minRisk} style={{ width: "80px" }} />
        </label>
        <button type="submit">Filter</button>
      </form>

      {error && <div className="card" style={{ color: "var(--risk-high)" }}>{error}</div>}

      {data && (
        <div className="card">
          <p style={{ color: "var(--muted)", marginTop: 0 }}>
            Showing {data.items.length} of {data.total.toLocaleString()} payments
          </p>
          <table>
            <thead>
              <tr>
                <th>Rank</th>
                <th>Vendor</th>
                <th>Country</th>
                <th>Amount (RC)</th>
                <th>Tran risk</th>
                <th>Tests</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((p) => (
                <tr key={p.id}>
                  <td>{p.rank ?? "—"}</td>
                  <td>
                    <Link href={`/vendors/${p.vendor_number}`}>{p.vendor_name?.slice(0, 36)}</Link>
                    <div style={{ color: "var(--muted)", fontSize: "0.75rem" }}>{p.vendor_number}</div>
                  </td>
                  <td>{p.vendor_country ?? "—"}</td>
                  <td>{p.amount_incl_rc?.toLocaleString() ?? "—"}</td>
                  <td>
                    <span className={`badge ${riskClass(p.overall_tran_risk_score)}`}>
                      {p.overall_tran_risk_score?.toFixed(2) ?? "—"}
                    </span>
                  </td>
                  <td>{p.tests_failed_count ?? 0}</td>
                  <td>
                    <Link href={`/payments/${p.id}`}>Investigate →</Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
