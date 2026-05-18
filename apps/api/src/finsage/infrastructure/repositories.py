import re
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from finsage.domain.models import PaymentDetail, PaymentSummary, TestFailure, VendorSummary
from finsage.infrastructure.masking import mask_bank_account
from finsage.infrastructure.tables import PaymentRow, PaymentTestFailureRow, PolicyDocumentRow


def _parse_date(value) -> date | None:
    if value is None or str(value) in ("", "1900-01-01", "NaT"):
        return None
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def _row_to_summary(row: PaymentRow) -> PaymentSummary:
    return PaymentSummary(
        id=row.id,
        vendor_number=row.vendor_number,
        vendor_name=row.vendor_name,
        vendor_country=row.vendor_country,
        company_code=row.company_code,
        system_payment_no=row.system_payment_no,
        amount_incl_rc=row.amount_incl_rc,
        payment_run_date=row.payment_run_date,
        overall_tran_risk_score=row.overall_tran_risk_score,
        rank=row.rank,
        tests_failed_count=row.tests_failed_count,
        tests_failed_risk_category=row.tests_failed_risk_category,
        ml_risk_score=row.ml_risk_score,
    )


class PaymentRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_payments(
        self,
        *,
        limit: int = 50,
        offset: int = 0,
        min_risk: float | None = None,
        vendor_country: str | None = None,
        rule_code: str | None = None,
    ) -> tuple[list[PaymentSummary], int]:
        q = select(PaymentRow)
        count_q = select(func.count()).select_from(PaymentRow)

        if min_risk is not None:
            q = q.where(PaymentRow.overall_tran_risk_score >= min_risk)
            count_q = count_q.where(PaymentRow.overall_tran_risk_score >= min_risk)
        if vendor_country:
            q = q.where(PaymentRow.vendor_country == vendor_country)
            count_q = count_q.where(PaymentRow.vendor_country == vendor_country)
        if rule_code:
            q = q.join(PaymentTestFailureRow, PaymentTestFailureRow.payment_id == PaymentRow.id).where(
                PaymentTestFailureRow.rule_code == rule_code
            )
            count_q = count_q.join(
                PaymentTestFailureRow, PaymentTestFailureRow.payment_id == PaymentRow.id
            ).where(PaymentTestFailureRow.rule_code == rule_code)

        total = (await self._session.execute(count_q)).scalar_one()
        q = q.order_by(
            PaymentRow.rank.asc().nulls_last(),
            PaymentRow.overall_tran_risk_score.desc().nulls_last(),
        ).limit(limit).offset(offset)
        rows = (await self._session.execute(q)).scalars().unique().all()
        return [_row_to_summary(r) for r in rows], total

    async def get_payment(self, payment_id: str) -> PaymentDetail | None:
        row = (
            await self._session.execute(select(PaymentRow).where(PaymentRow.id == payment_id))
        ).scalar_one_or_none()
        if not row:
            return None
        failures = (
            await self._session.execute(
                select(PaymentTestFailureRow).where(PaymentTestFailureRow.payment_id == payment_id)
            )
        ).scalars().all()
        detail = PaymentDetail(
            **_row_to_summary(row).model_dump(),
            system_invoice_no=row.system_invoice_no,
            tests_failed=row.tests_failed,
            ml_prediction=row.ml_prediction,
            signals=row.signals_json or {},
            failures=[
                TestFailure(rule_code=f.rule_code, description=f.description, risk_category=f.risk_category)
                for f in failures
            ],
            payee_name=row.payee_name,
            payee_bank_account_masked=mask_bank_account(row.payee_bank_account),
        )
        return detail

    async def vendor_summary(self, vendor_number: str) -> VendorSummary | None:
        agg = (
            await self._session.execute(
                select(
                    func.count(PaymentRow.id),
                    func.sum(PaymentRow.amount_incl_rc),
                    func.avg(PaymentRow.overall_tran_risk_score),
                    func.min(PaymentRow.vendor_name),
                ).where(PaymentRow.vendor_number == vendor_number)
            )
        ).one()
        if not agg[0]:
            return None
        rules = (
            await self._session.execute(
                select(PaymentTestFailureRow.rule_code, func.count())
                .join(PaymentRow, PaymentRow.id == PaymentTestFailureRow.payment_id)
                .where(PaymentRow.vendor_number == vendor_number)
                .group_by(PaymentTestFailureRow.rule_code)
                .order_by(func.count().desc())
                .limit(5)
            )
        ).all()
        return VendorSummary(
            vendor_number=vendor_number,
            vendor_name=agg[3] or vendor_number,
            payment_count=agg[0],
            total_amount_rc=float(agg[1] or 0),
            avg_tran_risk_score=float(agg[2]) if agg[2] is not None else None,
            top_failed_rules=[r[0] for r in rules],
        )


class PolicyRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_documents(self) -> list[PolicyDocumentRow]:
        return list((await self._session.execute(select(PolicyDocumentRow))).scalars().all())

    async def search_chunks(self, rule_codes: list[str], limit: int = 5) -> list[tuple[str, str, str]]:
        """Return (chunk_id, section_title, content) matching any rule code."""
        docs = await self.list_documents()
        from finsage.infrastructure.tables import PolicyChunkRow

        if not rule_codes:
            q = select(PolicyChunkRow).limit(limit)
        else:
            # SQLite JSON: simple filter in Python after fetch
            q = select(PolicyChunkRow)
        chunks = list((await self._session.execute(q)).scalars().all())
        matched = []
        for c in chunks:
            codes = c.rule_codes or []
            if not rule_codes or any(rc in codes for rc in rule_codes):
                matched.append((c.id, c.section_title, c.content))
            if len(matched) >= limit:
                break
        return matched


RULE_CODE_PATTERN = re.compile(r"(P2P[A-Z0-9]+)")
