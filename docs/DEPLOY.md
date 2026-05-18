# Deploy FinSage AI (free tier)

## 1. Database — Neon

1. Create a project at https://neon.tech
2. Copy the connection string and set:
   `DATABASE_URL=postgresql+asyncpg://user:pass@host/db`
3. Run locally once: `python scripts/ingest_payments.py` then upload or re-run ingest against Neon.

## 2. API — Render

1. Connect GitHub repo `mayank-s7/FinSage-AI`
2. Use `render.yaml` or New Web Service → Docker → `apps/api/Dockerfile`
3. Set env: `GROQ_API_KEY`, `DATABASE_URL`, `CORS_ORIGINS`

## 3. Frontend — Vercel

1. Import repo, root directory `apps/web`
2. Update `vercel.json` rewrite URL to your Render API host
3. Deploy

## 4. Post-deploy

```bash
python scripts/seed_policies.py
python scripts/ingest_payments.py
```

Use a one-off Render shell or local machine pointed at Neon for ingestion.
