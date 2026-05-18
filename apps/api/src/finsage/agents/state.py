from typing import Any, TypedDict


class InvestigationState(TypedDict, total=False):
    payment_id: str
    user_query: str
    plan: list[str]
    risk_signals: dict[str, Any]
    sql_evidence: dict[str, Any]
    retrieval_evidence: list[dict[str, str]]
    graph_evidence: dict[str, Any]
    compliance_findings: list[dict[str, str]]
    final_report: str
    citations: list[str]
    errors: list[str]
