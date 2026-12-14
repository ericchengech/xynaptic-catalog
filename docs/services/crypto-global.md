# crypto-global

**Global crypto market snapshot: total market cap, BTC/ETH dominance, 24h volume and a market-trend verdict.**

- **Route**: `GET https://api.xynaptic.io/v1/crypto-global`
- **Price**: $0.02 per call (USDC, x402 v2)
- **Parameters**: none
- **Output**: JSON with `total_mcap_usd_t`, `btc_dominance`, `volume_24h_usd_b`, `summary`

```bash
curl -s https://api.xynaptic.io/v1/crypto-global
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE -> 200
```

**Response shape** (catalog example):

```json
{
  "service": "crypto-global",
  "total_mcap_usd_t": 2.88,
  "btc_dominance": 57.8,
  "volume_24h_usd_b": 85.2,
  "summary": "Global crypto: 2.88T$ mcap, BTC dominance 57.8%, 24h volume 85.2B$."
}
```

**Limits**: aggregates only — no per-coin prices (use [`crypto-price`](crypto-price.md) or
`crypto-market` for those) and no history, so it cannot produce a trend line on its own.
Units are truncated in the field names: market cap in **trillions of USD**, volume in
**billions of USD**. Single upstream (CoinMarketCap Pro per the catalog description), so a
stale reading is possible when the upstream lags.

*Verified 2026-12-14: endpoint answers `402` + x402 v2 challenge (20000 atomic = $0.02 on
`eip155:8453`, `137`, `42161`, Solana, `4663`) without payment — no 500. Price, description and
example read from the live catalog.*
