# crypto-orderflow

**Real-time market microstructure: CVD (cumulative volume delta), buy/sell pressure ratio, aggressive market orders, whale trades (>$100k) and order-book imbalance.**

- **Route**: `GET https://api.xynaptic.io/v1/crypto-orderflow?pair=BTCUSD`
- **Price**: **$0.05** per call (same on all five advertised networks: Base, Polygon, Arbitrum, Solana, Robinhood)
- **Required parameter**: `pair` (e.g. `BTCUSD`)
- **Output**: JSON with `pair`, scalar `cvd`, `buy_sell_ratio`, `book_imbalance`, a `whales` array and a short `summary`

```bash
curl -s 'https://api.xynaptic.io/v1/crypto-orderflow?pair=BTCUSD'
# -> 402 Payment Required (x402 v2 challenge, 0.05 USDC)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "crypto-orderflow",
  "pair": "BTCUSD",
  "cvd": -12.4,
  "buy_sell_ratio": 0.87,
  "book_imbalance": 0.62,
  "whales": [
    { "usd": 250000, "side": "buy" }
  ],
  "summary": "BTC tape: sellers dominant, book leans bid."
}
```

**Limits**: one pair per call, sourced from Kraken's live tape and order book — so pairs not listed on Kraken are not covered. No historical CVD series, no depth beyond the summary imbalance, no candle data. The catalog does not state the time window over which `cvd` and `whales` are aggregated, nor whether `pair` accepts symbols other than the `BTCUSD` form.

*Verified 2026-12-28: `GET` with `?pair=BTCUSD` and with no parameter both answer 402 + x402 v2 challenge on all five networks, never 500. Price and fields read from the live catalog and the decoded 402 challenge (`amount: 50000`).*
