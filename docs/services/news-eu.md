# news-eu

**Structured European news events from the last 3 hours, with importance, lifecycle, entities, geography and sectors.**

- **Route**: `GET https://api.xynaptic.io/v1/news-eu`
- **Price**: $0.02 per call (USDC, x402 v2)
- **Parameters**: none
- **Output**: JSON with `items[]`; each item carries `topic`, `headline` plus the v2 event fields

```bash
curl -s https://api.xynaptic.io/v1/news-eu
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "service": "news-eu",
  "items": [
    { "topic": "EU", "headline": "..." }
  ]
}
```

**Limits**: a rolling 3-hour window refreshed every 2 hours — so between refreshes the newest
event can be up to 2 hours old, and an event older than 3 hours disappears (no archive, no
pagination). Europe only. The catalog describes per-item fields (importance, lifecycle,
entities, geography, sectors, multi-source verification, agent-ready actions) but only
`topic` and `headline` are shown in the example: treat the rest as present-but-undocumented and
validate the shape before relying on a specific key.

*Verified 2026-12-14: endpoint answers `402` + x402 v2 challenge (20000 atomic = $0.02) without
payment, no 500. Window, refresh rate and fields read from the live catalog description.*
