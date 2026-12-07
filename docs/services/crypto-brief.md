# crypto-brief

**Daily crypto digest, cached once per morning: BTC, ETH, SOL and ADA prices, 24h moves and the main headlines, as structured JSON.**

- **Route**: `GET https://api.xynaptic.io/v1/crypto-brief`
- **Price**: listed at **$0.015** in the catalog ($0.02 on Polygon and Arbitrum). The live x402 challenge currently asks **0.02 USDC** on every advertised network (Base, Polygon, Arbitrum, Solana, Robinhood) — see *Limits*.
- **Parameters**: none
- **Output**: JSON with a `prices` object keyed by ticker and a `headline` string

```bash
curl -s https://api.xynaptic.io/v1/crypto-brief
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "crypto-brief",
  "prices": {
    "BTC": { "usd": 81000, "chg_24h_pct": 1.2 }
  },
  "headline": "..."
}
```

**Parameters**: none. The catalog example only shows BTC; the description lists BTC, ETH, SOL and ADA, but the exact set of tickers returned is not stated anywhere machine-readable — treat anything beyond the four named assets as undocumented.

**Limits**: cached digest refreshed once each morning, not a live quote — use `crypto-brief-live` for a fetch at request time, `crypto-price` for a small live snapshot, or `crypto-market` for a wider board. USD only, no history, no arbitrary token lookup.

**Price note**: the catalog carries $0.015 base / Solana / Robinhood and $0.02 Polygon / Arbitrum, while the 402 challenge on 2026-12-07 requested `amount: 20000` (0.02 USDC) on all five networks. The on-chain price is what the challenge says, so budget $0.02 per call until the catalog and the challenge agree.

*Verified 2026-12-07: without a payment header the endpoint answers 402 + x402 v2 challenge on Base, Polygon, Arbitrum, Solana and Robinhood, never 500. Price and description read from `GET https://api.xynaptic.io/` and the 402 challenge on the same day.*
