# FraudLens — BFSI Fraud Pattern Explainer

A fraud analysis tool for junior analysts at payments companies. Takes flagged transactions and model outputs (feature importances, risk scores), generates plain-language AI explanations via Grok, shows comparable case context, and lets analysts record their own decisions.

## Run & Operate

- **Fraud Explainer (main app)**: `cd fraud-explainer && uvicorn main:app --host 0.0.0.0 --port 8000 --reload`
- `pnpm --filter @workspace/api-server run dev` — run the base API server (port 5000)
- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages
- `pnpm --filter @workspace/api-spec run codegen` — regenerate API hooks and Zod schemas from the OpenAPI spec
- `pnpm --filter @workspace/db run push` — push DB schema changes (dev only)
- Required env: `DATABASE_URL` — Postgres connection string (base API server)
- Required env: `GROK_API_KEY` — xAI Grok API key (Fraud Explainer)
- Required env: `SESSION_SECRET` — signs session cookies (Fraud Explainer)

## Stack

- pnpm workspaces, Node.js 24, TypeScript 5.9
- **Fraud Explainer**: Python 3.11 + FastAPI + Uvicorn + Jinja2 templates (plain HTML/CSS/JS frontend)
- API: Express 5 (base monorepo)
- DB: PostgreSQL + Drizzle ORM (base monorepo)
- Validation: Zod (`zod/v4`), `drizzle-zod`
- API codegen: Orval (from OpenAPI spec)
- Build: esbuild (CJS bundle)
- AI: Grok 3 (xAI) via OpenAI-compatible Python client

## Where things live

- `fraud-explainer/main.py` — FastAPI app (routes, session auth, Grok API call)
- `fraud-explainer/data.py` — 15 synthetic flagged transactions (NeurIPS BAF + PaySim inspired)
- `fraud-explainer/templates/` — Jinja2 HTML templates (login, dashboard, transaction detail)
- `fraud-explainer/static/css/style.css` — dark BFSI theme
- `fraud-explainer/static/js/` — vanilla JS for dashboard filtering and transaction analysis
- `lib/api-spec/openapi.yaml` — OpenAPI spec (base monorepo)

## Architecture decisions

- FastAPI serves both API endpoints and HTML pages via Jinja2 templates — no separate frontend build needed.
- Session auth uses in-memory dict + itsdangerous signed cookies (no JWT, intentionally simple).
- Grok 3 is called as an OpenAI-compatible API (`https://api.x.ai/v1`) using the Python `openai` library.
- Synthetic fraud data is hardcoded in `data.py` — NeurIPS BAF + PaySim patterns, SHAP-style feature importances.
- Analyst decisions are recorded in-memory (session lifetime) — no persistence layer needed for the demo.

## Product

- Login with two analyst accounts (`analyst / fraud2024`, `senior / senior2024`)
- Dashboard: 15 flagged transactions with risk score bars, pattern badges, and status filters
- Transaction detail: metadata grid, animated risk gauge, feature importance bars (SHAP), AI explanation, comparable cases
- AI explanation: Grok generates plain-language reasoning broken into 4 sections (why flagged, what's suspicious, what to verify, historical context)
- Analyst decision: mark as Legitimate / Suspicious / Escalate to Senior

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Gotchas

- Fraud Explainer runs as a standalone Python app — not part of the pnpm workspace.
- In-memory session store (`sessions` dict in `main.py`) resets on server restart. Acceptable for demo.
- Grok 3 model name: `grok-3`. Base URL: `https://api.x.ai/v1`.
- `SESSION_SECRET` env var is already set in Replit Secrets.

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
