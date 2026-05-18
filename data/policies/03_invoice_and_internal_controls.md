# Invoice Matching and Internal Controls

**Rule codes:** P2PICPY601, P2PICPY602, P2PFMPY262

## Control objective

Ensure payments are supported by valid invoices and detect round-amount or unsupported disbursements.

## Requirements

1. **P2PICPY601:** No payment without a matched invoice in the ERP unless emergency payment workflow is used.
2. Emergency payments must be cleared within 5 business days with invoice attachment.
3. **P2PFMPY262:** Round-currency payments (e.g. rounded to last 3 digits) require analyst review for structuring risk.

## Investigator actions

- Trace `SystemInvoiceNo` and associated invoice amounts.
- For round amounts, compare to historical payment distribution for the vendor.
- Reject or hold payment if three-way match (PO, receipt, invoice) cannot be demonstrated.
