import Link from "next/link";
import { fetchPayments, fetchVendorSummary } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function VendorPage({
  params,
}: {
  params: { vendorNumber: string };
}) {
  const vn = decodeURIComponent(params.vendorNumber);
  let summary: Awaited<ReturnType<typeof fetchVendorSummary>> | null = null;
  let payments: Awaited<ReturnType<typeof fetchPayments>> | null = null;

  try {
    summary = await fetchVendorSummary(vn);
    payments = await fetchPayments({ limit: 20, min_risk: 0 });
  } catch {
    return (
      <div className="container">
        <p>Vendor not found or API offline.</p>
        <Link href="/">← Back</Link>
      </div>
    );
  }

  const vendorPayments = payments.items.filter((p) => p.vendor_number === vn);

  return (
    <div className="container">
      <header>
        <Link href="/">← Risk queue</Link>
        <h1>{summary.vendor_name}</h1>
        <p>{summary.vendor_number}</p>
      </header>

      <div className="grid-2">
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Vendor 360</h3>
          <p>
            <strong>Payments:</strong> {summary.payment_count.toLocaleString()}
            <br />
            <strong>Total (RC):</strong> {summary.total_amount_rc.toLocaleString()}
            <br />
            <strong>Avg tran risk:</strong> {summary.avg_tran_risk_score?.toFixed(2) ?? "—"}
          </p>
          <h4>Top failed rules</h4>
          <ul>
            {summary.top_failed_rules.map((r) => (
              <li key={r}>
                <span className="badge">{r}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="card">
          <h3 style={{ marginTop: 0 }}>High-risk payments (sample)</h3>
          <ul style={{ paddingLeft: "1rem" }}>
            {vendorPayments.slice(0, 10).map((p) => (
              <li key={p.id} style={{ marginBottom: "0.5rem" }}>
                <Link href={`/payments/${p.id}`}>
                  {p.amount_incl_rc?.toLocaleString()} — risk {p.overall_tran_risk_score?.toFixed(2)}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
