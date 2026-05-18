"""Fixed analytical queries — SQL Agent must use these only."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def vendor_stats(session: AsyncSession, vendor_number: str) -> dict:
    row = (
        await session.execute(
            text(
                """
                SELECT payment_count, total_amount_rc, avg_tran_risk_score, max_tran_risk_score
                FROM v_vendor_stats WHERE vendor_number = :v LIMIT 1
                """
            ),
            {"v": vendor_number},
        )
    ).mappings().first()
    return dict(row) if row else {}


async def high_risk_country_count(session: AsyncSession, country: str, min_score: float = 5.0) -> int:
    return (
        await session.execute(
            text(
                """
                SELECT COUNT(*) FROM v_payment_summary
                WHERE vendor_country = :c AND overall_tran_risk_score >= :s
                """
            ),
            {"c": country, "s": min_score},
        )
    ).scalar_one()


async def payment_row(session: AsyncSession, payment_id: str) -> dict:
    row = (
        await session.execute(
            text(
                """
                SELECT id, vendor_number, vendor_name, vendor_country, amount_incl_rc,
                       overall_tran_risk_score, tests_failed_count
                FROM v_payment_summary WHERE id = :id LIMIT 1
                """
            ),
            {"id": payment_id},
        )
    ).mappings().first()
    return dict(row) if row else {}
