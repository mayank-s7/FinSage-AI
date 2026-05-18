"""Quick smoke test. Run: python scripts/smoke_test.py"""
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "api" / "src"))

from finsage.infrastructure.database import SessionLocal
from finsage.infrastructure.repositories import PaymentRepository


async def main():
    async with SessionLocal() as session:
        items, total = await PaymentRepository(session).list_payments(limit=3, min_risk=5)
        print(f"total={total}, sample={len(items)}")
        if items:
            p = await PaymentRepository(session).get_payment(items[0].id)
            print(f"first: {p.vendor_name}, risk={p.overall_tran_risk_score}, failures={len(p.failures)}")


asyncio.run(main())
