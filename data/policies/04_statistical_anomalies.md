# Statistical Payment Anomalies

**Rule codes:** P2PSTPY990

## Control objective

Identify outlier payments that deviate from a vendor's historical pattern using statistical testing.

## Requirements

1. Payments outside the vendor-specific min/max threshold band are flagged for review.
2. Analysts must compare flagged amount to trailing 12-month mean and standard deviation.
3. Legitimate outliers (e.g. annual license fees) require annotated business justification.

## Investigator actions

- Review `P2PSTPY990_Min_Threshold` and `P2PSTPY990_Max_Threshold` on the payment record.
- Pull vendor payment history for the same fiscal period.
- Document accept/reject decision with reference to supporting contract or PO.
