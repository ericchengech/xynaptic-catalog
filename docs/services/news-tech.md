# news-tech

**Structured tech events from the last 3 hours (AI/LLM, GPU, quantum computing) with importance, lifecycle, entities, sectors, multi-source verification and agent-ready actions.**

- **Route**: `GET https://api.xynaptic.io/v1/news-tech`
- **Price**: **$0.02** per call (same on all five networks)
- **Parameters**: none
- **Output**: JSON with `items[]`; each item carries `topic`, `headline` plus the v2 event fields

```bash
curl -s https://api.xynaptic.io/v1/news-tech
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "service": "news-tech",
  "items": [
    { "topic": "AI", "headline": "..." }
  ]
}
```

**Limits**: a rolling 3-hour window refreshed every 2 hours — between refreshes the newest event
can be up to 2 hours old, and an event older than 3 hours disappears (no archive, no pagination).
The catalog describes per-item fields (importance, lifecycle, entities, sectors, multi-source
verification, agent-ready actions) but only `topic` and `headline` are shown in the example:
treat the rest as present-but-undocumented and validate the shape after a paid call before
depending on a specific key. Scope is tech (AI/LLM, GPU, quantum computing); this is not a
general news feed.

*Verified 2026-12-21: `GET` answers `402` + x402 v2 challenge on all five networks (20000 atomic
units = $0.02) without payment, no 500. Window, refresh rate, scope and price read from the live
catalog description.*
