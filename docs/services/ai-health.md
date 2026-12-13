# ai-health

**Health vertical agent: official drug labels (openFDA) plus live health press, synthesised by an LLM into one answer.**

- **Route**: `POST https://api.xynaptic.io/v1/ai-health` (`Content-Type: application/json`)
- **Price**: **$0.06** per call (same on all five networks)
- **Required body**: `question` (string); optional `drug` (name) to anchor the label lookup
- **Output**: `health.analysis` object with `choices[0].message.content`, token usage, the tools that ran and a `data_snapshot`

```bash
curl -s -X POST https://api.xynaptic.io/v1/ai-health \
  -H 'Content-Type: application/json' \
  -d '{"question":"Is low-dose aspirin safe for daily use?","drug":"aspirin"}'
# -> 402 Payment Required (x402 v2 challenge, $0.06)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (trimmed from the catalog example):

```json
{
  "object": "health.analysis",
  "model": "deepseek-flash",
  "choices": [
    { "index": 0, "message": { "role": "assistant", "content": "..." } }
  ],
  "usage": { "prompt_tokens": 327, "completion_tokens": 237, "total_tokens": 564 },
  "tools": [
    { "name": "health-drug-info", "status": "completed" },
    { "name": "health-news", "status": "completed" }
  ],
  "service": "ai-health",
  "question": "...",
  "data_snapshot": { "drug": {} },
  "summary": "health analysis: 2 tool(s) + LLM synthesis (deepseek-flash)",
  "llm_status": "ok"
}
```

**Limits**: informational only, explicitly not medical advice. US label data (openFDA), so EU-only products may not be covered. The model is fixed by the router (`deepseek-flash` in the example) — no model choice in the body. `llm_status` and per-tool `status` must be checked: a `completed` tool set with a degraded LLM still returns 200. No streaming, no conversation memory between calls.

*Verified 2026-12-07: `POST` with a valid body and with an empty body both answer 402 + x402 v2 challenge on all five networks, never 500. The payment gate precedes body validation, so the 400 path is unobservable without paying. Price, body fields and response shape read from the live catalog example.*
