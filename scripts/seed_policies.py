"""
Seed synthetic policy markdown into DB.
Run from repo root: python scripts/seed_policies.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "api" / "src"))

from finsage.config import get_settings  # noqa: E402
from finsage.infrastructure.database import Base  # noqa: E402
from finsage.infrastructure.tables import PolicyChunkRow, PolicyDocumentRow  # noqa: E402

RULE_IN_TEXT = re.compile(r"P2P[A-Z0-9]+")


def _sync_db_url(async_url: str) -> str:
    return async_url.replace("sqlite+aiosqlite", "sqlite").replace("postgresql+asyncpg", "postgresql")


def _parse_sections(body: str) -> list[tuple[str, str]]:
    parts = re.split(r"\n(?=## )", body)
    sections = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if part.startswith("## "):
            lines = part.split("\n", 1)
            title = lines[0].replace("## ", "").strip()
            content = lines[1].strip() if len(lines) > 1 else ""
        else:
            title = "Overview"
            content = part
        sections.append((title, content))
    return sections


def run() -> None:
    policies_dir = ROOT / "data" / "policies"
    if not policies_dir.exists():
        print("No policies directory")
        sys.exit(1)

    settings = get_settings()
    (ROOT / "data").mkdir(exist_ok=True)
    engine = create_engine(_sync_db_url(settings.database_url))
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        for path in sorted(policies_dir.glob("*.md")):
            if path.name == "README.md":
                continue
            slug = path.stem
            body = path.read_text(encoding="utf-8")
            title_line = body.split("\n")[0].replace("# ", "").strip()
            rule_codes = sorted(set(RULE_IN_TEXT.findall(body)))

            doc = session.execute(select(PolicyDocumentRow).where(PolicyDocumentRow.slug == slug)).scalar_one_or_none()
            if not doc:
                doc = PolicyDocumentRow(slug=slug, title=title_line, rule_codes=rule_codes, body=body)
                session.add(doc)
                session.flush()
            else:
                doc.title = title_line
                doc.rule_codes = rule_codes
                doc.body = body

            from sqlalchemy import delete

            session.execute(delete(PolicyChunkRow).where(PolicyChunkRow.document_id == doc.id))

            for section_title, content in _parse_sections(body):
                if not content:
                    continue
                session.add(
                    PolicyChunkRow(
                        document_id=doc.id,
                        section_title=section_title,
                        content=content,
                        rule_codes=rule_codes,
                    )
                )
            print(f"Seeded {slug} ({len(rule_codes)} rule codes)")

        session.commit()
    print("Policies ready.")


if __name__ == "__main__":
    run()
