# watch-put

**Register a condition to be checked hourly for up to 30 days; the result is encrypted with your secret.**

- **Route**: `POST https://api.xynaptic.io/v1/watch-put`
- **Price**: $0.02 per call (USDC, x402 v2) on Base, Polygon, Arbitrum, Solana and Robinhood Chain
- **Body**: `{ "type": "…", "symbol" | "ticker" | "siren" | "keyword": "…", "price" | "pct" | "rsi": 0, "ttl_days": 30, "watch_secret": "…" }`
- **Output**: JSON with `watch_id`, `watch_secret`, `expires_at`, `summary`

```bash
curl -s -X POST https://api.xynaptic.io/v1/watch-put \
  -H 'Content-Type: application/json' \
  -d '{"type":"crypto_price_below","symbol":"btc","price":80000}'
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE -> 200 with watch_id + watch_secret
```

**Response shape** (catalog example):

```json
{
  "service": "watch-put",
  "type": "crypto_price_below",
  "symbol": "btc",
  "price": 80000,
  "watch_id": "wtc_a1b2c3d4e5f67890",
  "watch_secret": "xyn_...",
  "expires_at": "2026-10-26T00:00:00Z",
  "summary": "Watching BTC < 80000 for 30 days — checked hourly."
}
```

**Watch types** (from the live catalog): `crypto_price_above`, `crypto_price_below`,
`crypto_change_pct`, `company_officer_change`, `stock_price_above`, `stock_price_below`,
`stock_rsi_below`, `stock_rsi_above`, `energy_price_above`, `energy_price_below`,
`news_keyword`.

**Limits**: one condition per watch, one instrument per watch. Hourly polling, not streaming —
a trigger can lag the market by up to an hour. `ttl_days` defaults to 30 and the catalog
documents 30 days as the ceiling. `watch_secret` is optional in the request: supply it if you
want to choose the decryption secret, otherwise we generate one — and it is returned only once.
Read the result with the free [`watch-status`](watch-status.md).

*Verified 2026-12-14: endpoint answers `402` + x402 v2 challenge (20000 atomic USDC = $0.02 on
`eip155:8453`, `137`, `42161`, Solana and `4663`) without payment and without a 500; price,
types and body read from the live catalog (`https://api.xynaptic.io/`).*
