# crypto-news

**Top crypto headlines (BTC, ETH, regulation, macro) with importance scoring, timestamp and source. Refreshed every 2 hours.**

- **Route**: `GET https://api.xynaptic.io/v1/crypto-news`
- **Price**: **$0.02** per call (same on all five advertised networks: Base, Polygon, Arbitrum, Solana, Robinhood)
- **Parameters**: none
- **Output**: JSON with `generated_at` and an `events` array (`importance`, `timestamp`, `source`, `headline`)

```bash
curl -s https://api.xynaptic.io/v1/crypto-news
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "crypto-news",
  "generated_at": "2026-09-23T10:00:00Z",
  "events": [
    {
      "importance": "high",
      "timestamp": "2026-09-23T09:12:00Z",
      "source": "Reuters",
      "headline": "ECB signals crypto regulation framework"
    }
  ]
}
```

**Limits**: headline digest refreshed every 2 hours, not a live news wire. No search, no filtering parameters, no full article text — only headline, source, timestamp and an `importance` label. For a live quote use `crypto-price`; for the daily market digest use `crypto-brief`.

*Verified 2026-12-28: without a payment header the endpoint answers 402 + x402 v2 challenge on Base, Polygon, Arbitrum, Solana and Robinhood, never 500. Price and description read from `GET https://api.xynaptic.io/` and the 402 challenge the same day.*
