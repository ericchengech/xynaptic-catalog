# ai-energy

**Energy vertical agent: live spot prices and industrial energy costs are collected as tools, then an LLM synthesis answers your question.**

- **Route**: `POST https://api.xynaptic.io/v1/ai-energy` (`Content-Type: application/json`)
- **Price**: **$0.06** per call (same on all five networks)
- **Required body**: `question` (string); optional `region` to scope the lookup
- **Output**: OpenAI-style completion plus a `data_snapshot`, a `tools` trace and an `answer` field

```bash
curl -s -X POST https://api.xynaptic.io/v1/ai-energy \
  -H 'Content-Type: application/json' \
  -d '{"question":"When is off-peak power cheapest this week?","region":"FR"}'
# -> 402 Payment Required (x402 v2 challenge, 0.06 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "object": "energy.analysis",
  "model": "deepseek-flash",
  "choices": [
    { "index": 0, "message": { "role": "assistant", "content": "…" }, "finish_reason": "stop" }
  ],
  "usage": { "prompt_tokens": 431, "completion_tokens": 382, "total_tokens": 813 },
  "service": "ai-energy",
  "question": "When is off-peak power cheapest this week?",
  "tools": [
    { "name": "spot", "status": "completed" },
    { "name": "industrial", "status": "completed" }
  ],
  "data_snapshot": { "spot": {}, "industrial": {} },
  "answer": "…",
  "summary": "energy analysis: 2 tool(s) + LLM synthesis (deepseek-flash)"
}
```

**Limits**: the catalog example shows `tools` as two entries and `data_snapshot` with `spot` and
`industrial` blocks, but their exact field names are not published — validate the shape after a
paid call before depending on specific keys. The tool set is chosen by the agent, not by the
caller, and the model is routed automatically (`deepseek-flash` in the example): read
`model` / `summary` rather than assuming. No pagination or history is documented. The response
carries both a `choices[].message.content` and a top-level `answer`; the catalog example does not
state which one to treat as canonical. `region` is optional and its accepted values are not
listed.

*Verified 2026-12-21: `POST` with a valid body answers `402` + x402 v2 challenge on all five
networks (60000 atomic units = $0.06), no 500. The payment gate precedes body validation, so a
missing `question` cannot be observed as a 400 without paying. Price, body and response shape
read from the live catalog.*
