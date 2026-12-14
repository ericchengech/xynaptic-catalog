# wallet-screen

**Pre-transaction screening of a Bitcoin or EVM address: on-chain profile plus risk signals and an overall risk level.**

- **Route**: `GET https://api.xynaptic.io/v1/wallet-screen?address=<addr>&chain=btc|eth`
- **Price**: $0.03 per call (USDC, x402 v2)
- **Required params**: `address` (the address to screen), `chain` (`btc` or `eth`)
- **Output**: JSON with `address`, `chain`, `balance`, `tx_count`, `signals[]`, `risk_level`, `summary`

```bash
curl -s "https://api.xynaptic.io/v1/wallet-screen?address=0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045&chain=eth"
# -> 402 Payment Required (x402 v2 challenge, 0.03 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE -> 200
```

**Response shape** (catalog example):

```json
{
  "service": "wallet-screen",
  "address": "0x...",
  "chain": "eth",
  "balance": 12.5,
  "tx_count": 340,
  "signals": [{ "type": "high_activity", "severity": "info" }],
  "risk_level": "clear",
  "summary": "Established active wallet, no red flags — screening clear."
}
```

**Limits**: informational screening, **not** a compliance or KYC decision — do not use it as the
sole basis to block a transfer. Signal types named by the catalog: empty/drained wallet, contract
address, low activity, high exposure, each with a `severity`; the closed list is not published,
so parse `signals[]` by `type` rather than assuming a fixed set. Two chains only (`btc`, `eth`) —
EVM is handled through the `eth` profile, no per-chain selection. Like every paid route, the
payment gate fires before parameter validation: a call with no `address` still answers `402`,
not `400`.

*Verified 2026-12-14: with a real address the route answers `402` + x402 v2 challenge (30000
atomic = $0.03) and no 500; a bare `/v1/wallet-screen` also answers 402, confirming payment
comes first. Price and description read from the live catalog.*
