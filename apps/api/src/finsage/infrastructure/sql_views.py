"""Allowlisted SQL views for the SQL Agent — no ad-hoc table access."""

V_PAYMENT_SUMMARY_DDL = """
CREATE VIEW IF NOT EXISTS v_payment_summary AS
SELECT
    id,
    vendor_number,
    vendor_name,
    vendor_country,
    company_code,
    system_payment_no,
    system_invoice_no,
    amount_incl_rc,
    payment_run_date,
    overall_tran_risk_score,
    rank,
    tests_failed_count,
    ml_risk_score
FROM payments;
"""

V_VENDOR_STATS_DDL = """
CREATE VIEW IF NOT EXISTS v_vendor_stats AS
SELECT
    vendor_number,
    MAX(vendor_name) AS vendor_name,
    COUNT(*) AS payment_count,
    SUM(amount_incl_rc) AS total_amount_rc,
    AVG(overall_tran_risk_score) AS avg_tran_risk_score,
    MAX(overall_tran_risk_score) AS max_tran_risk_score
FROM payments
GROUP BY vendor_number;
"""


async def ensure_views(connection) -> None:
    """Run on DB init (sync connection)."""
    await connection.exec_driver_sql(V_PAYMENT_SUMMARY_DDL)
    await connection.exec_driver_sql(V_VENDOR_STATS_DDL)
