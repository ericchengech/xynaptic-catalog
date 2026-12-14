# ai-translate

**Bring-your-own-text structurer: paste raw CSV, table, email or listing and get clean JSON back.**

- **Route**: `POST https://api.xynaptic.io/v1/ai-translate`
- **Price**: $0.02 per call (USDC, x402 v2)
- **Body**: `{ "value": "<raw text, max 12000 chars>", "target_schema": "<short description of desired fields>" }`
  — `target_schema` is optional
- **Output**: OpenAI-compatible `choices[]` whose content is the structured JSON, plus a `xynaptic` block

```bash
curl -s -X POST https://api.xynaptic.io/v1/ai-translate \
  -H 'Content-Type: application/json' \
  -d '{"value":"name,city\nBob,Paris\nAda,London","target_schema":"one object per row: name, city"}'
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "id": "xyn-translate-8f3c1a9b2e",
  "object": "translate.result",
  "choices": [
    { "index": 0, "message": { "role": "assistant", "content": "Structured JSON returned for the pasted text, one object per row." }, "finish_reason": "stop" }
  ],
  "service": "ai-translate",
  "summary": "translate analysis: LLM synthesis",
  "xynaptic": { "model_used": "deepseek-flash", "routing": "direct", "fallback_used": false }
}
```

**Limits**: despite the name this is **not** a language translator — it is an LLM extraction
step that shapes text into JSON; nothing guarantees a translation. Hard cap of **12000
characters** per call (`value`), no documented batching, so long documents must be chunked by
the caller. The structured output lives as a string inside
`choices[0].message.content` (the catalog example shows a sentence, not the JSON payload), so
parse it yourself and expect model variance. One call, no state.

*Verified 2026-12-14: `POST` answers `402` + x402 v2 challenge (20000 atomic = $0.02) without
payment, no 500; `GET` also returns 402. Price, body shape and 12000-char cap read from the live
catalog description.*
