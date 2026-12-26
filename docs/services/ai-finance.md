# ai-finance

**Finance agent: crypto price, orderflow, derivatives and risk data are collected as tools, then an LLM analyst synthesizes trend, levels and a risk verdict.**

- **Route**: `POST https://api.xynaptic.io/v1/ai-finance` (`Content-Type: application/json`)
- **Price**: **$0.05** per call (same on all five networks)
- **Required body**: `asset` (e.g. `BTC`); optional `question`
- **Output**: OpenAI-style completion plus a `tools` trace and a `xynaptic` metadata block

```bash
curl -s -X POST https://api.xynaptic.io/v1/ai-finance \
  -H 'Content-Type: application/json' \
  -d '{"asset":"BTC","question":"Is the current funding rate stretched?"}'
# -> 402 Payment Required (x402 v2 challenge, 0.05 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "id": "xyn-finance-8f3c1a9b2e",
  "object": "market.analysis",
  "created": 1762725600,
  "model": "deepseek-flash",
  "system_fingerprint": "xynaptic-v2.1",
  "choices": [
    {
      "index": 0,
      "message": { "role": "assistant", "content": "BTC: momentum positive, funding neutral…" },
      "finish_reason": "stop"
    }
  ],
  "usage": { "prompt_tokens": 812, "completion_tokens": 96, "total_tokens": 908 },
  "service": "ai-finance",
  "question": "Example request",
  "summary": "finance analysis: 2 tool(s)",
  "tools": [
    { "name": "crypto-price", "status": "completed" },
    { "name": "crypto-risk", "status": "completed" }
  ],
  "xynaptic": {
    "service": "finance",
    "provider": "zai",
    "model_requested": "auto",
    "model_used": "deepseek-flash",
    "routing": "direct",
    "fallback_used": false
  }
}
```

**Limits**: crypto markets first — the catalog documents no equities, FX or commodities coverage.
The tool set is chosen by the agent, not by the caller, and the example shows a 2-tool run even
when more data exists. The model is routed automatically; `xynaptic.model_used` and
`fallback_used` tell you what actually ran. No conversation memory, streaming or pagination is
documented; one payment covers one analysis. `summary` reports the tool count, which can be
lower than expected when a lookup returns nothing.

*Verified 2026-12-21: `POST` with a valid body answers `402` + x402 v2 challenge on all five
networks (50000 atomic units = $0.05), no 500. The payment gate precedes body validation, so a
missing `asset` cannot be observed as a 400 without paying. Price, body and response shape read
from the live catalog.*
