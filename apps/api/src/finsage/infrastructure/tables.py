import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column

from finsage.infrastructure.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class PaymentRow(Base):
    __tablename__ = "payments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    spt_table_primary_key: Mapped[str] = mapped_column(String(512), unique=True, index=True)
    spt_row_id: Mapped[str | None] = mapped_column(String(64))
    vendor_number: Mapped[str] = mapped_column(String(64), index=True)
    vendor_name: Mapped[str] = mapped_column(String(512))
    vendor_country: Mapped[str | None] = mapped_column(String(8))
    company_code: Mapped[str | None] = mapped_column(String(32), index=True)
    system_payment_no: Mapped[str | None] = mapped_column(String(64))
    system_invoice_no: Mapped[str | None] = mapped_column(String(64))
    amount_incl_rc: Mapped[float | None] = mapped_column(Float)
    payment_run_date: Mapped[date | None] = mapped_column(Date)
    payee_name: Mapped[str | None] = mapped_column(String(512))
    payee_bank_account: Mapped[str | None] = mapped_column(String(128))
    overall_risk_score: Mapped[float | None] = mapped_column(Float)
    overall_tran_risk_score: Mapped[float | None] = mapped_column(Float, index=True)
    rank: Mapped[int | None] = mapped_column(Integer, index=True)
    tests_failed: Mapped[str | None] = mapped_column(Text)
    tests_failed_count: Mapped[int | None] = mapped_column(Integer)
    tests_failed_risk_category: Mapped[str | None] = mapped_column(String(256))
    tests_failed_id: Mapped[str | None] = mapped_column(String(64))
    ml_prediction: Mapped[int | None] = mapped_column(Integer)
    ml_risk_score: Mapped[float | None] = mapped_column(Float)
    signals_json: Mapped[dict | None] = mapped_column(JSON)


class PaymentTestFailureRow(Base):
    __tablename__ = "payment_test_failures"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    payment_id: Mapped[str] = mapped_column(String(36), index=True)
    rule_code: Mapped[str] = mapped_column(String(32), index=True)
    description: Mapped[str] = mapped_column(Text)
    risk_category: Mapped[str | None] = mapped_column(String(128))


class PolicyDocumentRow(Base):
    __tablename__ = "policy_documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    slug: Mapped[str] = mapped_column(String(128), unique=True)
    title: Mapped[str] = mapped_column(String(256))
    rule_codes: Mapped[list] = mapped_column(JSON)
    body: Mapped[str] = mapped_column(Text)


class PolicyChunkRow(Base):
    __tablename__ = "policy_chunks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    document_id: Mapped[str] = mapped_column(String(36), index=True)
    section_title: Mapped[str] = mapped_column(String(256))
    content: Mapped[str] = mapped_column(Text)
    rule_codes: Mapped[list] = mapped_column(JSON)


class InvestigationRow(Base):
    __tablename__ = "investigations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    payment_id: Mapped[str] = mapped_column(String(36), index=True)
    query_hash: Mapped[str | None] = mapped_column(String(64), index=True)
    user_query: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), default="completed")
    report: Mapped[str] = mapped_column(Text)
    citations_json: Mapped[list] = mapped_column(JSON, default=list)
    trace_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AuditLogRow(Base):
    __tablename__ = "audit_log"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    action: Mapped[str] = mapped_column(String(64))
    entity_type: Mapped[str] = mapped_column(String(32))
    entity_id: Mapped[str] = mapped_column(String(64), index=True)
    detail_json: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
