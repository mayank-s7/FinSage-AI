from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from finsage.application.investigation_service import InvestigationService
from finsage.domain.models import (
    InvestigationRequest,
    InvestigationResponse,
    PaymentDetail,
    PaymentSummary,
    PolicyDetail,
    PolicyDoc,
    VendorSummary,
)
from finsage.infrastructure.audit import log_action
from finsage.infrastructure.tables import PolicyChunkRow, PolicyDocumentRow
from finsage.infrastructure.database import get_session
from finsage.infrastructure.repositories import PaymentRepository, PolicyRepository
from finsage.infrastructure.tables import InvestigationRow

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok", "service": "FinSage-AI"}


@router.get("/payments", response_model=dict)
async def list_payments(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    min_risk: float | None = None,
    vendor_country: str | None = None,
    rule_code: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    items, total = await PaymentRepository(session).list_payments(
        limit=limit,
        offset=offset,
        min_risk=min_risk,
        vendor_country=vendor_country,
        rule_code=rule_code,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/payments/{payment_id}", response_model=PaymentDetail)
async def get_payment(payment_id: str, session: AsyncSession = Depends(get_session)):
    payment = await PaymentRepository(session).get_payment(payment_id)
    if not payment:
        raise HTTPException(404, "Payment not found")
    await log_action(
        session,
        action="payment_viewed",
        entity_type="payment",
        entity_id=payment_id,
    )
    await session.commit()
    return payment


@router.get("/vendors/{vendor_number}/summary", response_model=VendorSummary)
async def vendor_summary(vendor_number: str, session: AsyncSession = Depends(get_session)):
    summary = await PaymentRepository(session).vendor_summary(vendor_number)
    if not summary:
        raise HTTPException(404, "Vendor not found")
    return summary


@router.post("/investigations", response_model=InvestigationResponse)
async def create_investigation(
    body: InvestigationRequest,
    session: AsyncSession = Depends(get_session),
):
    payment = await PaymentRepository(session).get_payment(body.payment_id)
    if not payment:
        raise HTTPException(404, "Payment not found")
    return await InvestigationService(session).run(body.payment_id, body.query)


@router.get("/investigations/{investigation_id}", response_model=InvestigationResponse)
async def get_investigation(investigation_id: str, session: AsyncSession = Depends(get_session)):
    row = (
        await session.execute(select(InvestigationRow).where(InvestigationRow.id == investigation_id))
    ).scalar_one_or_none()
    if not row:
        raise HTTPException(404, "Investigation not found")
    return InvestigationResponse(
        id=row.id,
        payment_id=row.payment_id,
        status=row.status,
        report=row.report,
        citations=row.citations_json or [],
        trace=row.trace_json or {},
    )


@router.get("/policies", response_model=list[PolicyDoc])
async def list_policies(session: AsyncSession = Depends(get_session)):
    docs = await PolicyRepository(session).list_documents()
    return [
        PolicyDoc(slug=d.slug, title=d.title, rule_codes=d.rule_codes or [])
        for d in docs
    ]


@router.get("/policies/{slug}", response_model=PolicyDetail)
async def get_policy(slug: str, session: AsyncSession = Depends(get_session)):
    doc = (
        await session.execute(select(PolicyDocumentRow).where(PolicyDocumentRow.slug == slug))
    ).scalar_one_or_none()
    if not doc:
        raise HTTPException(404, "Policy not found")
    chunks = (
        await session.execute(
            select(PolicyChunkRow).where(PolicyChunkRow.document_id == doc.id)
        )
    ).scalars().all()
    return PolicyDetail(
        slug=doc.slug,
        title=doc.title,
        rule_codes=doc.rule_codes or [],
        body=doc.body,
        chunks=[
            {"id": c.id, "section": c.section_title, "content": c.content}
            for c in chunks
        ],
    )
