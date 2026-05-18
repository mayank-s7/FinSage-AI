# Duplicate and Split Payment Controls

**Rule codes:** P2PCRPY220, P2PCRPY221, P2PCRPY222

## Control objective

Prevent duplicate payments and split-invoice schemes that evade approval thresholds.

## Requirements

1. The same vendor, amount, and invoice reference must not be paid twice within 90 days.
2. Split payments below approval limits within 7 days are aggregated for control testing.
3. Investigators must reconcile `SystemPaymentNo` and `SystemInvoiceNo` across related lines.

## Investigator actions

- Search payment history for duplicate invoice IDs and amounts.
- Compare payee bank account across flagged duplicates.
- Escalate to fraud operations if pattern is intentional structuring.
