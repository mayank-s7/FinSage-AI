"""LangGraph nodes — each reads/writes InvestigationState."""

from __future__ import annotations

import asyncio
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from finsage.agents.state import InvestigationState
from finsage.config import get_settings
from finsage.infrastructure.repositories import PaymentRepository, PolicyRepository
from finsage.infrastructure.sql_allowlist import high_risk_country_count, payment_row, vendor_stats
from finsage.infrastructure.tables import PaymentRow


def _llm() -> ChatGroq | None:
    settings = get_settings()
    if not settings.groq_enabled:
        return None
    return ChatGroq(model=settings.groq_model, api_key=settings.groq_api_key, temperature=0.2)


async def planner_node(state: InvestigationState, session: AsyncSession) -> dict[str, Any]:
    payment = await PaymentRepository(session).get_payment(state["payment_id"])
    if not payment:
        return {"errors": ["Payment not found"], "plan": []}

    failures = [f.rule_code for f in payment.failures]
    plan = [
        "load_risk_signals",
        "parallel_sql_retrieval_graph",
        "compliance_check",
        "reasoning_report",
    ]
    if failures:
        plan.insert(1, f"focus_rules:{','.join(failures[:5])}")

    return {
        "plan": plan,
        "risk_signals": {
            "tests_failed": payment.tests_failed,
            "failed_rules": failures,
            "overall_tran_risk_score": payment.overall_tran_risk_score,
            "ml_risk_score": payment.ml_risk_score,
            "vendor_country": payment.vendor_country,
        },
    }


async def sql_node(state: InvestigationState, session: AsyncSession) -> dict[str, Any]:
    pid = state["payment_id"]
    row = await payment_row(session, pid)
    if not row:
        return {"sql_evidence": {}, "errors": ["SQL: payment missing"]}

    vstats = await vendor_stats(session, str(row["vendor_number"]))
    country = row.get("vendor_country")
    high_risk_same_country = 0
    if country:
        high_risk_same_country = await high_risk_country_count(session, str(country))

    return {
        "sql_evidence": {
            "payment_summary": row,
            "vendor_stats": vstats,
            "high_risk_payments_same_country": high_risk_same_country,
        }
    }


async def retrieval_node(state: InvestigationState, session: AsyncSession) -> dict[str, Any]:
    rules = state.get("risk_signals", {}).get("failed_rules", [])
    chunks = await PolicyRepository(session).search_chunks(rules, limit=5)
    evidence = [
        {"chunk_id": cid, "section": title, "content": content[:800]}
        for cid, title, content in chunks
    ]
    return {"retrieval_evidence": evidence}


async def graph_node(state: InvestigationState, session: AsyncSession) -> dict[str, Any]:
    payment = (
        await session.execute(select(PaymentRow).where(PaymentRow.id == state["payment_id"]))
    ).scalar_one_or_none()
    if not payment:
        return {"graph_evidence": {}}

    related = []
    if payment.payee_name:
        rows = (
            await session.execute(
                select(PaymentRow.vendor_number, PaymentRow.vendor_name, func.count())
                .where(PaymentRow.payee_name == payment.payee_name)
                .group_by(PaymentRow.vendor_number, PaymentRow.vendor_name)
                .limit(5)
            )
        ).all()
        related = [{"vendor_number": r[0], "vendor_name": r[1], "count": r[2]} for r in rows]

    return {
        "graph_evidence": {
            "payee_name": payment.payee_name,
            "related_vendors_same_payee": related,
        }
    }


async def gather_evidence_node(state: InvestigationState, session: AsyncSession) -> dict[str, Any]:
    """Run SQL, Retrieval, Graph in parallel (plan-specified)."""
    sql_r, ret_r, graph_r = await asyncio.gather(
        sql_node(state, session),
        retrieval_node(state, session),
        graph_node(state, session),
    )
    merged: dict[str, Any] = {}
    for part in (sql_r, ret_r, graph_r):
        merged.update(part)
    errors = list(state.get("errors", []))
    for part in (sql_r, ret_r, graph_r):
        errors.extend(part.get("errors", []))
    if errors:
        merged["errors"] = errors
    return merged


async def compliance_node(state: InvestigationState, session: AsyncSession) -> dict[str, Any]:
    payment = await PaymentRepository(session).get_payment(state["payment_id"])
    findings = []
    if not payment:
        return {"compliance_findings": findings}

    for failure in payment.failures:
        status = "requires_review"
        if failure.rule_code in ("P2PICPY601", "P2PFMPY268"):
            status = "likely_control_breach"
        findings.append(
            {
                "rule_code": failure.rule_code,
                "description": failure.description,
                "status": status,
            }
        )

    amount = payment.amount_incl_rc or 0
    if amount > 10000 and payment.vendor_country in ("AO", "PG"):
        findings.append(
            {
                "rule_code": "POLICY_EDD",
                "description": "Amount exceeds USD 10k EDD threshold in high-risk jurisdiction policy.",
                "status": "requires_review",
            }
        )

    return {"compliance_findings": findings}


async def reasoning_node(state: InvestigationState, session: AsyncSession) -> dict[str, Any]:
    payment = await PaymentRepository(session).get_payment(state["payment_id"])
    if not payment:
        return {"final_report": "Payment not found.", "citations": []}

    citations = [f"payment:{payment.id}"]
    for f in payment.failures:
        citations.append(f"rule:{f.rule_code}")
    for ev in state.get("retrieval_evidence", []):
        citations.append(f"policy:{ev.get('chunk_id', '')}")

    llm = _llm()
    if llm is None:
        return {"final_report": _fallback_report(state, payment), "citations": citations}

    prompt = f"""You are a financial crime investigator assistant. Write a concise investigation brief.

User question: {state.get('user_query', '')}

Payment: vendor {payment.vendor_name} ({payment.vendor_number}), country {payment.vendor_country},
amount RC {payment.amount_incl_rc}, tran risk score {payment.overall_tran_risk_score}, ML score {payment.ml_risk_score}.

Failed tests: {payment.tests_failed}

SQL evidence: {state.get('sql_evidence')}
Graph evidence: {state.get('graph_evidence')}
Compliance findings: {state.get('compliance_findings')}
Policy excerpts: {state.get('retrieval_evidence')}

Structure: Executive Summary, Risk Drivers, Evidence, Recommended Actions. Be factual; cite rule codes."""

    try:
        response = await llm.ainvoke(
            [
                SystemMessage(content="You produce audit-ready, factual financial risk reports."),
                HumanMessage(content=prompt),
            ]
        )
        report = response.content if isinstance(response.content, str) else str(response.content)
    except Exception as exc:
        report = _fallback_report(state, payment) + f"\n\n(LLM unavailable: {exc})"

    return {"final_report": report, "citations": citations}


def _fallback_report(state: InvestigationState, payment) -> str:
    lines = [
        "## Executive Summary",
        f"Payment to **{payment.vendor_name}** flagged with transaction risk score "
        f"**{payment.overall_tran_risk_score}** ({payment.tests_failed_count} failed tests).",
        "",
        "## Risk Drivers",
    ]
    for f in payment.failures:
        lines.append(f"- **{f.rule_code}**: {f.description}")
    lines.extend(["", "## SQL Analytics", str(state.get("sql_evidence", {})), "", "## Recommended Actions"])
    for finding in state.get("compliance_findings", []):
        lines.append(f"- Review {finding.get('rule_code')}: {finding.get('status')}")
    lines.append("- Validate vendor master vs payee and document FX/EDD exceptions.")
    return "\n".join(lines)
