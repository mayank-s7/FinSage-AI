import hashlib
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from finsage.agents.state import InvestigationState
from finsage.agents.workflow import build_workflow
from finsage.domain.models import InvestigationResponse
from finsage.infrastructure.audit import log_action
from finsage.infrastructure.database import SessionLocal
from finsage.infrastructure.tables import InvestigationRow


def _query_hash(payment_id: str, query: str) -> str:
    raw = f"{payment_id}:{query.strip().lower()}"
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


class InvestigationService:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def run(self, payment_id: str, query: str) -> InvestigationResponse:
        qh = _query_hash(payment_id, query)
        cached = (
            await self._session.execute(
                select(InvestigationRow)
                .where(InvestigationRow.payment_id == payment_id)
                .where(InvestigationRow.query_hash == qh)
                .order_by(InvestigationRow.created_at.desc())
                .limit(1)
            )
        ).scalar_one_or_none()
        if cached:
            return InvestigationResponse(
                id=cached.id,
                payment_id=payment_id,
                status=cached.status,
                report=cached.report,
                citations=cached.citations_json or [],
                trace=cached.trace_json or {},
            )

        graph = build_workflow(SessionLocal)
        initial: InvestigationState = {
            "payment_id": payment_id,
            "user_query": query,
            "errors": [],
            "citations": [],
        }
        final = await graph.ainvoke(initial)

        inv_id = str(uuid.uuid4())
        row = InvestigationRow(
            id=inv_id,
            payment_id=payment_id,
            query_hash=qh,
            user_query=query,
            status="completed",
            report=final.get("final_report", ""),
            citations_json=final.get("citations", []),
            trace_json={
                "plan": final.get("plan"),
                "sql_evidence": final.get("sql_evidence"),
                "retrieval_evidence": final.get("retrieval_evidence"),
                "graph_evidence": final.get("graph_evidence"),
                "compliance_findings": final.get("compliance_findings"),
                "errors": final.get("errors"),
            },
        )
        self._session.add(row)
        await log_action(
            self._session,
            action="investigation_completed",
            entity_type="payment",
            entity_id=payment_id,
            detail={"investigation_id": inv_id, "query_hash": qh},
        )
        await self._session.commit()

        return InvestigationResponse(
            id=inv_id,
            payment_id=payment_id,
            status="completed",
            report=row.report,
            citations=row.citations_json or [],
            trace=row.trace_json or {},
        )
