# battery-metals-brief

**One call for the EV-transition metals: lithium, copper, platinum, palladium, plus aluminium and silver, with daily moves and a tension verdict.**

- **Route**: `GET https://api.xynaptic.io/v1/battery-metals-brief`
- **Price**: $0.03 per call (USDC, x402 v2)
- **Parameters**: none; optional `?assets=lithium,copper` to restrict the set
- **Output**: JSON with `metals[]` (`asset`, `price`, `change_pct`), `tension`, `summary`

```bash
curl -s https://api.xynaptic.io/v1/battery-metals-brief
# -> 402 Payment Required (x402 v2 challenge, 0.03 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE -> 200

curl -s "https://api.xynaptic.io/v1/battery-metals-brief?assets=lithium,copper"
# same challenge; narrower payload once paid
```

**Response shape** (catalog example):

```json
{
  "service": "battery-metals-brief",
  "metals": [
    { "asset": "lithium", "price": 8450, "change_pct": -1.2 },
    { "asset": "copper", "price": 6.77, "change_pct": 1.18 }
  ],
  "tension": "moderate",
  "summary": "Battery metals: copper up, lithium easing — moderate tension."
}
```

**Limits**: fixed instrument set (lithium, copper, platinum, palladium, aluminium, silver);
`?assets=` filters that set, it does not add instruments. One price per metal with no unit or
currency field in the example (lithium and copper are on different scales — 8450 vs 6.77 — so do
not compare `price` values across metals), and no contract or delivery month. `tension` is a
composite verdict (`moderate` in the example); the full scale is not documented — read it as an
ordinal label, not a number. No history and no daily series, only the latest move.

*Verified 2026-12-14: endpoint answers `402` + x402 v2 challenge (30000 atomic = $0.03 on
`eip155:8453`, `137`, `42161`, Solana, `4663`) without payment, no 500. Instruments, optional
`assets` filter and example read from the live catalog.*
