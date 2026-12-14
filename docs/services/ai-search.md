# ai-search

**Live web search plus LLM synthesis: a real search is run at request time and the answer is returned with its sources.**

- **Route**: `POST https://api.xynaptic.io/v1/ai-search`
- **Price**: $0.02 per call (USDC, x402 v2)
- **Body**: `{ "question": "…", "max_results": 5 }` — `max_results` is optional
- **Output**: OpenAI-compatible `choices[]` plus a `xynaptic` metadata block

```bash
curl -s -X POST https://api.xynaptic.io/v1/ai-search \
  -H 'Content-Type: application/json' \
  -d '{"question":"What changed in the x402 spec this quarter?","max_results":5}'
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "id": "xyn-search-8f3c1a9b2e",
  "object": "search.answer",
  "choices": [
    { "index": 0, "message": { "role": "assistant", "content": "…" }, "finish_reason": "stop" }
  ],
  "usage": { "prompt_tokens": 812, "completion_tokens": 96, "total_tokens": 908 },
  "service": "ai-search",
  "question": "…",
  "xynaptic": { "model_used": "deepseek-flash", "routing": "direct", "fallback_used": false }
}
```

**Limits**: one question per call, single-turn — no conversation memory ("nothing stored").
`max_results` defaults to 5 and is a search-depth knob, not a page size: sources are returned
alongside the synthesis, the catalog does not document pagination or a `next` cursor. The model
is routed automatically (`deepseek-flash` in the example); `xynaptic.model_requested` /
`model_used` tell you what actually ran, so read them instead of assuming a model. The exact key
holding the source list (`title + URL + snippet`) is described by the catalog but was **not
observed**, since a paid call is required — to confirm before depending on it.

*Verified 2026-12-14: `POST` answers `402` + x402 v2 challenge (20000 atomic = $0.02) without
payment and without a 500; a `GET` on the route also returns 402, so the method is not enforced
before the payment gate. Price and body read from the live catalog.*
