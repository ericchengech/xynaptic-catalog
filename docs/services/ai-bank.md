# ai-bank

**Banking and card vertical agent: takes a question plus IBAN / BIC / BIN / counterparty name, runs the official validation tools and returns an LLM synthesis.**

- **Route**: `POST https://api.xynaptic.io/v1/ai-bank` (`Content-Type: application/json`)
- **Price**: **$0.08** per call (same on all five networks)
- **Required body**: `question` (string); optional `iban`, `bic`, `bin`, `counterparty_name`
- **Output**: `banking.analysis` object with the answer, token usage, tools run and a `data_snapshot`

```bash
curl -s -X POST https://api.xynaptic.io/v1/ai-bank \
  -H 'Content-Type: application/json' \
  -d '{"question":"Can I pay this supplier by transfer?","iban":"FR1420041010050500013M02606","bic":"BNPAFRPPXXX"}'
# -> 402 Payment Required (x402 v2 challenge, $0.08)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (trimmed from the catalog example):

```json
{
  "object": "banking.analysis",
  "model": "deepseek-flash",
  "choices": [{}],
  "usage": { "prompt_tokens": 189, "completion_tokens": 98, "total_tokens": 287 },
  "tools": [{}, {}],
  "service": "ai-bank",
  "question": "...",
  "data_snapshot": { "iban": {}, "bic": {}, "sanctions": {} },
  "answer": "...",
  "summary": "bank analysis: 3 tool(s) + LLM synthesis (deepseek-flash)"
}
```

**Limits**: `choices` and `tools` are empty objects in the published example, so the authoritative answer field is `answer` (also mirrored in `choices[0].message.content` when present) — read `answer` first. Validation tools check structure and screening lists; they do not confirm that funds will arrive, that a beneficiary is honest, or that a payment is authorised. Sanctions screening is name-based and returns candidates, not proof. Not financial or compliance advice.

*Verified 2026-12-07: `POST` with a valid body answers 402 + x402 v2 challenge on all five networks, never 500. The payment gate precedes body validation, so a missing `question` cannot be observed as a 400 without paying. Price, body fields and response shape read from the live catalog.*
