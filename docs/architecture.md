# FinSage AI — Architecture

## Layers

| Layer | Path | Responsibility |
|-------|------|----------------|
| Domain | `apps/api/src/finsage/domain/` | Pydantic models, no I/O |
| Application | `application/` | Use cases (`InvestigationService`) |
| Infrastructure | `infrastructure/` | DB, repositories, SQL views |
| Agents | `agents/` | LangGraph pipeline + shared state |
| API | `api/` | HTTP routes, DTO mapping |

## Agent pipeline

```
Planner → Gather (SQL + Retrieval + Graph in parallel) → Compliance → Reasoning
```

Agents communicate via `InvestigationState`, not direct messages.

## Data

- **payments** — core facts + `signals_json` (all P2P rule columns)
- **payment_test_failures** — normalized `Tests_Failed`
- **policy_chunks** — synthetic RAG corpus
- **investigations** — audit trail of copilot runs

## Security

- SQL Agent uses fixed queries against allowlisted views only.
- Bank accounts masked at API and excluded from LLM prompts.
