"""Policy seed smoke test."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "api" / "src"))

from finsage.config import ROOT as APP_ROOT


def test_policy_files_exist():
    policies = APP_ROOT / "data" / "policies"
    md_files = [p for p in policies.glob("*.md") if p.name != "README.md"]
    assert len(md_files) >= 4
