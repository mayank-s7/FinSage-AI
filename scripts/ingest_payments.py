"""
Load payments_new.csv into SQLite/Postgres.
Run from repo root: python scripts/ingest_payments.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "api" / "src"))

from finsage.config import get_settings  # noqa: E402
from finsage.infrastructure.database import Base  # noqa: E402
from finsage.infrastructure.tables import PaymentRow, PaymentTestFailureRow  # noqa: E402

RULE_PREFIX = re.compile(r"^(P2P[A-Z0-9]+)")
RULE_COL = re.compile(r"^P2P")


def _sync_db_url(async_url: str) -> str:
    return async_url.replace("sqlite+aiosqlite", "sqlite").replace("postgresql+asyncpg", "postgresql")


def _parse_failures(text: str | float) -> list[tuple[str, str]]:
    if not isinstance(text, str) or not text.strip():
        return []
    parts = [p.strip() for p in text.split(";") if p.strip()]
    out = []
    for part in parts:
        m = RULE_PREFIX.match(part)
        code = m.group(1) if m else "UNKNOWN"
        out.append((code, part))
    return out


def _safe_float(val) -> float | None:
    try:
        if pd.isna(val):
            return None
        return float(val)
    except (TypeError, ValueError):
        return None


def _safe_int(val) -> int | None:
    try:
        if pd.isna(val):
            return None
        return int(val)
    except (TypeError, ValueError):
        return None


def _parse_date(val):
    if pd.isna(val) or str(val).startswith("1900"):
        return None
    try:
        return pd.to_datetime(val).date()
    except Exception:
        return None


def extract_signals(row: pd.Series) -> dict:
    signals = {}
    for col in row.index:
        if RULE_COL.match(str(col)):
            v = row[col]
            if pd.isna(v):
                continue
            if isinstance(v, (bool, int, float, str)):
                signals[col] = v.item() if hasattr(v, "item") else v
    return signals


def run() -> None:
    settings = get_settings()
    csv_path = ROOT / settings.payments_csv_path
    if not csv_path.exists():
        print(f"CSV not found: {csv_path}")
        sys.exit(1)

    (ROOT / "data").mkdir(exist_ok=True)
    engine = create_engine(_sync_db_url(settings.database_url))
    Base.metadata.create_all(engine)

    print(f"Reading {csv_path} ...")
    df = pd.read_csv(csv_path, low_memory=False)
    print(f"Rows: {len(df)}")

    with Session(engine) as session:
        batch = 0
        for _, row in df.iterrows():
            pk = str(row.get("SPT_TablePrimaryKey", "")).strip()
            if not pk:
                continue
            existing = session.execute(
                select(PaymentRow).where(PaymentRow.spt_table_primary_key == pk)
            ).scalar_one_or_none()

            payment = existing or PaymentRow(spt_table_primary_key=pk)
            payment.spt_row_id = str(row.get("SPT_RowId", "")) if pd.notna(row.get("SPT_RowId")) else None
            payment.vendor_number = str(row.get("VendorNumber", ""))
            payment.vendor_name = str(row.get("VendorName", ""))[:512]
            payment.vendor_country = str(row.get("VendorCountry", ""))[:8] if pd.notna(row.get("VendorCountry")) else None
            payment.company_code = str(row.get("CompanyCode", "")) if pd.notna(row.get("CompanyCode")) else None
            payment.system_payment_no = str(row.get("SystemPaymentNo", "")) if pd.notna(row.get("SystemPaymentNo")) else None
            payment.system_invoice_no = str(row.get("SystemInvoiceNo", "")) if pd.notna(row.get("SystemInvoiceNo")) else None
            payment.amount_incl_rc = _safe_float(row.get("AmountIncl_RC"))
            payment.payment_run_date = _parse_date(row.get("PaymentRunDate"))
            payment.payee_name = str(row.get("PayeeName", ""))[:512] if pd.notna(row.get("PayeeName")) else None
            payment.payee_bank_account = str(row.get("PayeeBankAccount", ""))[:128] if pd.notna(row.get("PayeeBankAccount")) else None
            payment.overall_risk_score = _safe_float(row.get("Overall_Risk_Score"))
            payment.overall_tran_risk_score = _safe_float(row.get("Overall_Tran_Risk_Score"))
            payment.rank = _safe_int(row.get("Rank"))
            payment.tests_failed = str(row.get("Tests_Failed", "")) if pd.notna(row.get("Tests_Failed")) else None
            payment.tests_failed_count = _safe_int(row.get("Tests_Failed_Count"))
            payment.tests_failed_risk_category = (
                str(row.get("Tests_Failed_RiskCategory", ""))[:256]
                if pd.notna(row.get("Tests_Failed_RiskCategory"))
                else None
            )
            payment.tests_failed_id = str(row.get("Tests_FailedID", "")) if pd.notna(row.get("Tests_FailedID")) else None
            payment.ml_prediction = _safe_int(row.get("ML_Prediction"))
            payment.ml_risk_score = _safe_float(row.get("ML_Risk_Score"))
            payment.signals_json = extract_signals(row)

            if not existing:
                session.add(payment)
                session.flush()

            from sqlalchemy import delete

            session.execute(
                delete(PaymentTestFailureRow).where(PaymentTestFailureRow.payment_id == payment.id)
            )
            category = payment.tests_failed_risk_category
            for code, desc in _parse_failures(payment.tests_failed or ""):
                session.add(
                    PaymentTestFailureRow(
                        payment_id=payment.id,
                        rule_code=code,
                        description=desc,
                        risk_category=category,
                    )
                )

            batch += 1
            if batch % 2000 == 0:
                session.commit()
                print(f"  committed {batch}")

        session.commit()
    print("Done.")


if __name__ == "__main__":
    run()
