/**
 * Browser: /api → Next.js rewrite → FastAPI :8000
 * Server (SSR): call FastAPI directly (relative URLs fail in RSC fetch)
 */
function apiBase(): string {
  if (typeof window !== "undefined") {
    return "/api";
  }
  return (
    process.env.INTERNAL_API_URL ||
    process.env.NEXT_PUBLIC_API_URL ||
    "http://127.0.0.1:8000/api/v1"
  );
}

export type PaymentSummary = {
  id: string;
  vendor_number: string;
  vendor_name: string;
  vendor_country: string | null;
  company_code: string | null;
  amount_incl_rc: number | null;
  overall_tran_risk_score: number | null;
  rank: number | null;
  tests_failed_count: number | null;
  tests_failed_risk_category: string | null;
  ml_risk_score: number | null;
};

export type PaymentDetail = PaymentSummary & {
  system_invoice_no: string | null;
  tests_failed: string | null;
  failures: { rule_code: string; description: string }[];
  payee_name: string | null;
  payee_bank_account_masked: string | null;
};

export type VendorSummary = {
  vendor_number: string;
  vendor_name: string;
  payment_count: number;
  total_amount_rc: number;
  avg_tran_risk_score: number | null;
  top_failed_rules: string[];
};

export type PolicyDoc = {
  slug: string;
  title: string;
  rule_codes: string[];
};

export async function fetchPayments(params?: {
  limit?: number;
  min_risk?: number;
  vendor_country?: string;
  rule_code?: string;
}) {
  const q = new URLSearchParams();
  if (params?.limit) q.set("limit", String(params.limit));
  if (params?.min_risk != null) q.set("min_risk", String(params.min_risk));
  if (params?.vendor_country) q.set("vendor_country", params.vendor_country);
  if (params?.rule_code) q.set("rule_code", params.rule_code);
  const res = await fetch(`${apiBase()}/payments?${q}`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to load payments");
  return res.json() as Promise<{ items: PaymentSummary[]; total: number }>;
}

export async function fetchPayment(id: string) {
  const res = await fetch(`${apiBase()}/payments/${id}`, { cache: "no-store" });
  if (!res.ok) throw new Error("Payment not found");
  return res.json() as Promise<PaymentDetail>;
}

export async function fetchVendorSummary(vendorNumber: string) {
  const res = await fetch(`${apiBase()}/vendors/${encodeURIComponent(vendorNumber)}/summary`, {
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Vendor not found");
  return res.json() as Promise<VendorSummary>;
}

export async function fetchPolicies() {
  const res = await fetch(`${apiBase()}/policies`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to load policies");
  return res.json() as Promise<PolicyDoc[]>;
}

export async function runInvestigation(paymentId: string, query: string) {
  const res = await fetch(`${apiBase()}/investigations`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ payment_id: paymentId, query }),
  });
  if (!res.ok) throw new Error("Investigation failed");
  return res.json() as Promise<{
    id: string;
    report: string;
    citations: string[];
    trace: Record<string, unknown>;
  }>;
}
