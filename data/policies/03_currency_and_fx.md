# Currency and FX Exception Policy

**Rule codes:** P2PFMPY268, P2PFMPY267

## Control objective

Govern foreign exchange and currency mismatches between vendor master data and payment execution.

## Requirements

1. Payments in a currency different from `VendorCountryCurrency` require an approved FX exception.
2. Payee address country must align with vendor registration unless intercompany rules apply.
3. Mismatched vendor address (`P2PFMPY267`) triggers master data remediation before release.

## Investigator actions

- Validate FX rate source and approval timestamp vs `PaymentRunDate`.
- Confirm payee legal entity matches vendor master or documented subcontractor agreement.
