# FinSage AI

**Multi-agent P2P payment risk intelligence** — ranked risk queue, payment drill-down, vendor 360, and a LangGraph investigation copilot with RAG over a synthetic policy corpus.

Repository: [github.com/mayank-s7/FinSage-AI](https://github.com/mayank-s7/FinSage-AI)

## What it does

- Surfaces high-risk payments from your P2P control test export (`payments_new.csv`)
- Drill-down per payment with failed rules and masked payee details
- Vendor summary across historical payments
- **Investigation copilot** — multi-agent pipeline: Planner → Gather (SQL ∥ Retrieval ∥ Graph) → Compliance → Reasoning
- Policy browser backed by markdown in `data/policies/`

See [docs/architecture.md](docs/architecture.md) for design detail and [docs/DEPLOY.md](docs/DEPLOY.md) for production deployment (Neon, Render, Vercel).

## Requirements

| Item | Notes |
|------|--------|
| Python 3.11+ | API, scripts, agents |
| Node.js 18+ | Next.js UI (`apps/web`) |
| `payments_new.csv` | **Not in git** — place at repo root locally (see [Data setup](#data-setup)) |
| `GROQ_API_KEY` | Optional — copilot falls back without LLM |

## Quick start (local)

### 1. Clone and configure environment

```powershell
git clone https://github.com/mayank-s7/FinSage-AI.git
cd FinSage-AI
copy .env.example .env
```

Edit `.env` and set at least:

- `GROQ_API_KEY` — optional, for investigation copilot ([Groq console](https://console.groq.com))
- `PAYMENTS_CSV_PATH` — defaults to `payments_new.csv` in repo root

**Do not commit `.env`.** Only `.env.example` is tracked as a template.

### 2. Install API dependencies

```powershell
cd apps\api
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
cd ..\..
```

### 3. Data setup

1. Add your payment export as `payments_new.csv` in the **repo root** (this file is gitignored).
2. Initialize the database and load data:

```powershell
# From repo root (API venv activated, or use apps\api\.venv\Scripts\python.exe)
$env:PYTHONPATH = "apps\api\src"
python scripts\seed_policies.py
python scripts\ingest_payments.py
python scripts\migrate_db.py
```

`seed_policies.py` loads synthetic policies from `data/policies/`.  
`ingest_payments.py` creates `data/finsage.db` (SQLite by default) and imports payments.

### 4. Run the API

**Option A — helper script (from repo root):**

```powershell
.\apps\api\run.ps1
```

**Option B — manual:**

```powershell
$env:PYTHONPATH = "apps\api\src"
apps\api\.venv\Scripts\uvicorn.exe finsage.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: http://localhost:8000/docs

### 5. Run the web UI

In a **second** terminal:

```powershell
cd apps\web
npm install
npm run dev
```

- UI: http://localhost:3000  
- Next.js proxies `/api/*` → `http://127.0.0.1:8000/api/v1/*` (see `apps/web/next.config.js`)

Keep **both** processes running. If the UI shows “API unavailable”, start the API on port 8000 first.

## Environment variables

| Variable | Purpose |
|----------|---------|
| `GROQ_API_KEY` | Groq LLM for investigation copilot |
| `GROQ_MODEL` | Model id (default `llama-3.3-70b-versatile`) |
| `DATABASE_URL` | Default SQLite: `sqlite+aiosqlite:///./data/finsage.db` |
| `API_HOST` / `API_PORT` | Uvicorn bind (default `0.0.0.0:8000`) |
| `CORS_ORIGINS` | Allowed browser origins |
| `INTERNAL_API_URL` | SSR calls from Next.js (default `http://127.0.0.1:8000/api/v1`) |
| `PAYMENTS_CSV_PATH` | Path to payment CSV for ingest |

For **Postgres** (optional), start Docker and point `DATABASE_URL` at it:

```powershell
docker compose up -d
# Then set DATABASE_URL=postgresql+asyncpg://finsage:finsage@localhost:5432/finsage in .env
```

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/health` | Health check |
| GET | `/api/v1/payments` | Ranked payment list (filters: risk, country, rule) |
| GET | `/api/v1/payments/{id}` | Payment detail + failures |
| GET | `/api/v1/vendors/{vendor_number}/summary` | Vendor 360 |
| POST | `/api/v1/investigations` | Run copilot investigation |
| GET | `/api/v1/policies` | Policy corpus metadata |

## Project layout

```
apps/api/          FastAPI + LangGraph agents
apps/web/          Next.js 14 dashboard
data/policies/     Synthetic RAG policy markdown (committed)
scripts/           seed, ingest, migrate, smoke_test
tests/             Lightweight API/policy tests
docs/              Architecture & deploy guides
```

## Tests & smoke check

```powershell
$env:PYTHONPATH = "apps\api\src"
pip install pytest
pytest tests/
python scripts\smoke_test.py
```

CI runs on push to `main` (see `.github/workflows/ci.yml`).

## What is **not** in git

| Path | Reason |
|------|--------|
| `.env` | API keys and secrets |
| `payments_new.csv` | May contain real payment / bank data |
| `data/*.db` | Generated local database |
| `node_modules/`, `.venv/`, `.next/` | Dependencies & build output |

Use `.env.example` as the template for local configuration.

## Deploy to production

Follow [docs/DEPLOY.md](docs/DEPLOY.md): Neon (Postgres), Render (API Docker image), Vercel (frontend). Set secrets only in the host dashboards — never in the repository.

## Disclaimer

Synthetic policies under `data/policies/` are for demonstration only — not legal or compliance advice.
