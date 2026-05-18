# P2P Payment Currency Controls

**Rule codes:** P2PFMPY268

## Control objective

Payments must use a currency consistent with the vendor master record and approved FX policy.

## Requirements

1. Vendor master currency must match payment reporting currency unless an approved exception exists.
2. Mismatches require documentation in the vendor file and secondary review by AP management.
3. Cross-border payments in high-inflation jurisdictions need additional FX validation.

## Investigator actions

- Verify vendor master `VendorCountryCurrency` vs payment currency fields.
- Confirm whether a valid FX exception was recorded before payment run date.
- Escalate if payee name differs from vendor legal name without master-data update.
