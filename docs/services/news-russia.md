# news-russia

**Structured Russia events from the last 3 hours (politics, economy, Ukraine war) with importance, lifecycle, entities, sectors, multi-source verification and agent-ready actions.**

- **Route**: `GET https://api.xynaptic.io/v1/news-russia`
- **Price**: **$0.02** per call (same on all five networks)
- **Parameters**: none
- **Output**: JSON with `generated_at`, `refresh` and `items[]`; each item carries `topic`, `headline`, `source` plus the v2 event fields

```bash
curl -s https://api.xynaptic.io/v1/news-russia
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "service": "news-russia",
  "generated_at": "...",
  "refresh": "every 2 hours",
  "items": [
    { "topic": "Russia", "headline": "...", "source": "..." }
  ]
}
```

**Limits**: a rolling 3-hour window refreshed every 2 hours — between refreshes the newest event
can be up to 2 hours old, and an event older than 3 hours disappears (no archive, no pagination).
The catalog describes per-item fields (importance, lifecycle, entities, sectors, multi-source
verification, agent-ready actions) but the example shows only `topic`, `headline` and `source`:
treat the rest as present-but-undocumented and validate the shape after a paid call before
depending on a specific key. Coverage is Russia-related events (politics, economy, Ukraine war),
not a general feed, and the catalog does not define how many sources count as "multi-source
verified".

*Verified 2026-12-21: `GET` answers `402` + x402 v2 challenge on all five networks (20000 atomic
units = $0.02) without payment, no 500. Window, refresh rate, scope and price read from the live
catalog description.*
