# crypto-market

**Real-time market regime analysis: top 100 assets by market cap, gainers/losers, breadth, volatility, sentiment and regime (risk-on/risk-off). USD only.**

- **Route**: `GET https://api.xynaptic.io/v1/crypto-market`
- **Price**: **$0.02** per call (same on all five advertised networks: Base, Polygon, Arbitrum, Solana, Robinhood)
- **Parameters**: none
- **Output**: JSON with `generated_at`, a `market` object (`regime`, `volatility`, `sentiment`, `breadth`) and a short `summary`

```bash
curl -s https://api.xynaptic.io/v1/crypto-market
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "crypto-market",
  "generated_at": "2026-09-23T10:00:00Z",
  "market": {
    "regime": "range_bound",
    "volatility": "low",
    "sentiment": "neutral",
    "breadth": "48/100 up"
  },
  "summary": "Range-bound crypto market: 48/100 assets up 24h."
}
```

**Limits**: market-wide snapshot, not per-asset detail — use `crypto-price` for a quote or `crypto-orderflow` for microstructure. USD only, no history, no user-defined asset list. The exact enum values for `regime`/`volatility`/`sentiment` are not documented; the example shows `range_bound`, `low`, `neutral`.

*Verified 2026-12-28: without a payment header the endpoint answers 402 + x402 v2 challenge on all five networks, never 500. Price and description read from `GET https://api.xynaptic.io/` and the 402 challenge the same day.*
