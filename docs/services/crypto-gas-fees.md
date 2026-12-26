# crypto-gas-fees

**Live gas prices across chains (Ethereum, Base) with slow/average/fast tiers in Gwei plus an estimated transfer cost.**

- **Route**: `GET https://api.xynaptic.io/v1/crypto-gas-fees`
- **Price**: **$0.02** per call (same on all five networks)
- **Parameters**: none
- **Output**: JSON with per-chain gas tiers in Gwei and a one-line `summary`

```bash
curl -s https://api.xynaptic.io/v1/crypto-gas-fees
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "service": "crypto-gas-fees",
  "ethereum": { "slow": 0.29, "average": 0.78, "fast": 2.05 },
  "base": { "slow": 0.01 },
  "summary": "ETH fast 2.05 Gwei, Base 0.01."
}
```

**Limits**: the catalog covers only Ethereum and Base — no other chains are documented, and the
`base` example shows only `slow`, so do not assume the same tier set on every chain. The
description mentions an estimated transfer cost, but the example does not show its key: check
the shape after a paid call before reading it. Values are in Gwei, not USD; converting to a
transfer cost in USDC is left to the caller. The feed is live (no timestamp in the example), so
snapshot values between calls. No parameters, no pagination, no history.

*Verified 2026-12-21: `GET` answers `402` + x402 v2 challenge on all five networks (20000 atomic
units = $0.02) without payment, no 500. Chains, tiers and price read from the live catalog.*
