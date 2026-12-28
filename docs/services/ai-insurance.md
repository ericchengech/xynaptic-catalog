# ai-insurance

**The insurance vertical agent: coverage families, ORIAS broker registry, premium decomposition plus an LLM synthesis of your question. Legal information (France).**

- **Route**: `POST https://api.xynaptic.io/v1/ai-insurance` (`Content-Type: application/json`)
- **Price**: **$0.08** per call (same on all five advertised networks: Base, Polygon, Arbitrum, Solana, Robinhood)
- **Required body**: `question` (string); optional `type`, `broker_name`, `orias`
- **Output**: `insurance.analysis` object with `choices[0].message.content`, token `usage`, the `tools` that ran, a `data_snapshot` and an `answer`

```bash
curl -s -X POST https://api.xynaptic.io/v1/ai-insurance \
  -H 'Content-Type: application/json' \
  -d '{"question":"Is water damage covered by home insurance?"}'
# -> 402 Payment Required (x402 v2 challenge, 0.08 USDC)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (trimmed from the catalog example):

```json
{
  "object": "insurance.analysis",
  "model": "deepseek-flash",
  "choices": [
    { "index": 0, "message": { "role": "assistant", "content": "..." } }
  ],
  "usage": { "prompt_tokens": 1233, "completion_tokens": 276, "total_tokens": 1509 },
  "tools": [
    {}
  ],
  "service": "ai-insurance",
  "question": "...",
  "data_snapshot": { "garanties": {} },
  "answer": "...",
  "summary": "insurance analysis: 1 tool(s) + LLM synthesis (deepseek-flash)"
}
```

**Limits**: informational and legal information for France only — not a personalised insurance recommendation or a quote, and no insurer endorsement. ORIAS broker lookups depend on the registry data returned by the tool. The model is fixed by the router (`deepseek-flash` in the example) — no model choice in the body. The catalog example leaves `tools` and `data_snapshot` essentially empty, so the exact tool names and per-tool fields are not documented — check the returned `tools` array rather than assuming a name. No streaming, no conversation memory between calls.

*Verified 2026-12-28: `POST` with a valid body and with `{}` both answer 402 + x402 v2 challenge on all five networks, never 500. The payment gate precedes body validation, so the 400 path is unobservable without paying. Price, body fields and response shape read from the live catalog.*
