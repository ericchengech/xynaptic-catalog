# ai-validate

**Devil's advocate: submit a thesis, and it is stress-tested against real company, market and news data plus an adversarial LLM review, returning a verdict with confidence.**

- **Route**: `POST https://api.xynaptic.io/v1/ai-validate` (`Content-Type: application/json`)
- **Price**: **$0.10** per call (same on all five networks)
- **Required body**: `thesis` (string, max 4000 characters); optional `subject` (a SIREN or a crypto symbol)
- **Output**: OpenAI-style completion plus a `tools` trace; the catalog describes strengths, weaknesses, cited contradictions, counter-thesis, verdict and confidence

```bash
curl -s -X POST https://api.xynaptic.io/v1/ai-validate \
  -H 'Content-Type: application/json' \
  -d '{"thesis":"Bitcoin will close above $100k before the end of 2026.","subject":"BTC"}'
# -> 402 Payment Required (x402 v2 challenge, 0.10 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "id": "xyn-validate-8f3c1a9b2e",
  "object": "validate.verdict",
  "created": 1762725600,
  "model": "deepseek-flash",
  "system_fingerprint": "xynaptic-v2.1",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Verdict: partially supported. Two strengths, three weaknesses, one factual contradiction."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": { "prompt_tokens": 812, "completion_tokens": 96, "total_tokens": 908 },
  "service": "ai-validate",
  "question": "Example request",
  "summary": "validate analysis: LLM synthesis",
  "tools": [],
  "xynaptic": {
    "service": "validate",
    "provider": "zai",
    "model_requested": "auto",
    "model_used": "deepseek-flash",
    "routing": "direct",
    "fallback_used": false
  }
}
```

**Limits**: the catalog names the verdict values (`supported` | `partially_supported` |
`contradicted`) and mentions confidence, strengths, weaknesses, contradictions and a
counter-thesis, but the example shows them only in prose inside the assistant message — the
exact JSON keys (if any separate from `choices[]`) are **not published** and were not observed,
since a paid call is required. `thesis` is capped at 4000 characters. In the example `tools` is
empty and `summary` says "LLM synthesis", so coverage of live lookups can vary by submission.
The model is routed automatically; read `xynaptic.model_used`. No memory, streaming or
pagination is documented.

*Verified 2026-12-21: `POST` with a valid body answers `402` + x402 v2 challenge on all five
networks (100000 atomic units = $0.10), no 500. The payment gate precedes body validation, so an
over-long or missing `thesis` cannot be observed as a 400 without paying. Price, body, verdict
values and response shape read from the live catalog.*
