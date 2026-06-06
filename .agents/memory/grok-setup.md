---
name: Grok API setup
description: How to use xAI's Grok API with the Python openai client in this project.
---

The Grok API is OpenAI-compatible. Use the Python `openai` package:

```python
from openai import OpenAI
client = OpenAI(base_url="https://api.x.ai/v1", api_key=os.environ["GROK_API_KEY"])
```

- Model name: `grok-3` (most capable), `grok-3-mini` (faster/cheaper)
- `max_tokens` (not `max_completion_tokens`) works with Grok
- API key secret name: `GROK_API_KEY`

**Why:** User confirmed they use Grok (xAI) as their LLM provider. Replit AI integrations (OpenAI proxy) requires account upgrade which user declined.
