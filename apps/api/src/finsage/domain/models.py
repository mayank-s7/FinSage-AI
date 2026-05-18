from datetime import date, datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class PaymentSummary(BaseModel):
    id: str
    vendor_number: str
    vendor_name: str
    vendor_country: str | None
    company_code: str | None
    system_payment_no: str | None
    amount_incl_rc: float | None
    payment_run_date: date | None
    overall_tran_risk_score: float | None
    rank: int | None
    tests_failed_count: int | None
    tests_failed_risk_category: str | None
    ml_risk_score: float | None


class TestFailure(BaseModel):
    rule_code: str
    description: str
    risk_category: str | None = None


class PaymentDetail(PaymentSummary):
    system_invoice_no: str | None
    tests_failed: str | None
    ml_prediction: int | None
    signals: dict[str, Any] = Field(default_factory=dict)
    failures: list[TestFailure] = Field(default_factory=list)
    payee_name: str | None = None
    payee_bank_account_masked: str | None = None


class VendorSummary(BaseModel):
    vendor_number: str
    vendor_name: str
    payment_count: int
    total_amount_rc: float
    avg_tran_risk_score: float | None
    top_failed_rules: list[str]


class InvestigationRequest(BaseModel):
    payment_id: str
    query: str = "Explain why this payment is risky and what the investigator should do next."


class InvestigationResponse(BaseModel):
    id: str
    payment_id: str
    status: str
    report: str
    citations: list[str] = Field(default_factory=list)
    trace: dict[str, Any] = Field(default_factory=dict)


class PolicyDoc(BaseModel):
    slug: str
    title: str
    rule_codes: list[str]


class PolicyDetail(PolicyDoc):
    body: str
    chunks: list[dict] = Field(default_factory=list)
