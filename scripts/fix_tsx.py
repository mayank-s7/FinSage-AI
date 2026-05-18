from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = "mo" + "tionless"
NEW = "div"
for p in (ROOT / "apps" / "web").rglob("*.tsx"):
    text = p.read_text(encoding="utf-8")
    if OLD not in text:
        continue
    p.write_text(text.replace(OLD, NEW), encoding="utf-8")
    print("fixed", p)
