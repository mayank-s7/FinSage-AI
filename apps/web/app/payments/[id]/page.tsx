import Link from "next/link";
import { fetchPayment } from "@/lib/api";
import { CopilotPanel } from "./CopilotPanel";

export const dynamic = "force-dynamic";

export default async function PaymentPage({ params }: { params: { id: string } }) {
  let payment: Awaited<ReturnType<typeof fetchPayment>> | null = null;
  try {
    payment = await fetchPayment(params.id);
  } catch {
    return (
      <div className="container">
        <p>Payment not found or API offline.</p>
        <Link href="/">← Back</Link>
      </div>
    );
  }

  return (
    <div className="container">
      <header>
        <Link href="/">← Risk queue</Link>
        <h1>{payment.vendor_name}</h1>
        <p>
          <Link href={`/vendors/${payment.vendor_number}`}>{payment.vendor_number}</Link>
          {" · "}
          {payment.vendor_country} · Risk {payment.overall_tran_risk_score?.toFixed(2)}
        </p>
      </header>

      <div className="grid-2">
        <div>
          <div className="card">
            <h3 style={{ marginTop: 0 }}>Payment</h3>
            <p>
              <strong>Amount (RC):</strong> {payment.amount_incl_rc?.toLocaleString()}
              <br />
              <strong>Invoice:</strong> {payment.system_invoice_no ?? "—"}
              <br />
              <strong>Payee:</strong> {payment.payee_name ?? "—"}
              <br />
              <strong>Bank:</strong> {payment.payee_bank_account_masked ?? "—"}
              <br />
              <strong>ML risk:</strong> {payment.ml_risk_score?.toFixed(2) ?? "—"}
            </p>
          </div>

          <div className="card">
            <h3 style={{ marginTop: 0 }}>Failed tests</h3>
            <ul style={{ paddingLeft: "1.2rem", margin: 0 }}>
              {payment.failures.map((f) => (
                <li key={f.rule_code} style={{ marginBottom: "0.5rem" }}>
                  <span className="badge">{f.rule_code}</span> {f.description}
                </li>
              ))}
            </ul>
            {payment.failures.length === 0 && (
              <p style={{ color: "var(--muted)" }}>No parsed failures.</p>
            )}
          </div>
        </div>

        <CopilotPanel paymentId={payment.id} />
      </div>
    </div>
  );
}
