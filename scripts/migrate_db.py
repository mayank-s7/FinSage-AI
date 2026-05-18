"""Add missing columns on existing SQLite DB. Run: python scripts/migrate_db.py"""
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "finsage.db"


def main():
    if not DB.exists():
        print("No DB yet — run ingest first.")
        return
    conn = sqlite3.connect(DB)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(investigations)").fetchall()}
    if "query_hash" not in cols:
        conn.execute("ALTER TABLE investigations ADD COLUMN query_hash VARCHAR(64)")
        conn.execute("CREATE INDEX IF NOT EXISTS ix_investigations_query_hash ON investigations (query_hash)")
        print("Added query_hash to investigations")
    if not conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='audit_log'"
    ).fetchone():
        conn.executescript("""
        CREATE TABLE audit_log (
            id VARCHAR(36) PRIMARY KEY,
            action VARCHAR(64) NOT NULL,
            entity_type VARCHAR(32) NOT NULL,
            entity_id VARCHAR(64) NOT NULL,
            detail_json JSON,
            created_at DATETIME
        );
        CREATE INDEX ix_audit_log_entity_id ON audit_log (entity_id);
        """)
        print("Created audit_log table")
    conn.commit()
    conn.close()
    print("Migration done.")


if __name__ == "__main__":
    main()
