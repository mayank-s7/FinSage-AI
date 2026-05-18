from sqlalchemy.ext.asyncio import AsyncSession

from finsage.infrastructure.tables import AuditLogRow


async def log_action(
    session: AsyncSession,
    *,
    action: str,
    entity_type: str,
    entity_id: str,
    detail: dict | None = None,
) -> None:
    session.add(
        AuditLogRow(
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            detail_json=detail or {},
        )
    )
