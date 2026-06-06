---
name: Fraud Explainer architecture
description: Architecture decisions for the standalone FastAPI fraud analysis app.
---

The Fraud Explainer lives in `fraud-explainer/` as a standalone Python project, NOT part of the pnpm workspace.

- **Workflow name**: "Fraud Explainer" on port 8000 (`outputType: "webview"`)
- **Runtime**: Python 3.11, installed via `installProgrammingLanguage({ language: "python-3.11" })`
- **Auth**: itsdangerous URLSafeSerializer signing session UUIDs into HttpOnly cookies. In-memory `sessions` dict. NO JWT.
- **Data**: `fraud-explainer/data.py` — 15 synthetic transactions, SHAP-style feature importances, comparable case stats
- **AI**: Grok 3 called per-transaction explanation request (`POST /api/explain/{id}`)
- **Templates**: Jinja2 server-rendered HTML — no frontend build step

**Why:** User requested plain HTML/CSS/JS + FastAPI, no JWT, and Grok as LLM. Keeping it fully standalone avoids pnpm workspace conflicts.
