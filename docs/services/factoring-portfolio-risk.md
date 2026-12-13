# factoring-portfolio-risk

**Portfolio-level invoice risk for a factor: sector concentration, riskiest debtors, total exposure, DSO hint and a diversification verdict.**

- **Route**: `GET https://api.xynaptic.io/v1/factoring-portfolio-risk?sirens=552032534,652014051` or `POST` the same route with an invoice list
- **Price**: **$0.10** per call (same on all five networks)
- **Input** (one of): `?sirens=` — comma-separated SIRENs; or `POST {"invoices":[{"debtor_siren":"552032534","amount":12000,"days":45}]}`
- **Output**: JSON with invoice count, total exposure in EUR, `top_risky` entries and a summary verdict

```bash
curl -s "https://api.xynaptic.io/v1/factoring-portfolio-risk?sirens=552032534,652014051"
# -> 402 Payment Required (x402 v2 challenge, $0.10)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

```bash
curl -s -X POST https://api.xynaptic.io/v1/factoring-portfolio-risk \
  -H 'Content-Type: application/json' \
  -d '{"invoices":[{"debtor_siren":"552032534","amount":12000,"days":45}]}'
# -> 402 Payment Required (same price)
```

**Response shape** (from the catalog example):

```json
{
  "service": "factoring-portfolio-risk",
  "invoices": 25,
  "total_exposure_eur": 312000,
  "top_risky": [{ "siren": "123", "risk": "high" }],
  "summary": "25 invoices, 312k EUR exposure, concentration retail 42% — diversify."
}
```

**Limits**: French companies only (SIREN identifiers). The GET form carries SIRENs but no amounts or due dates, so the exposure figures it can compute are necessarily coarser than with the POST body — use POST when you know the invoice amounts. Informational, not financial advice. Single-debtor assessment: `factoring-debtor-risk`. No documented portfolio size cap.

*Verified 2026-12-07: GET with and without `?sirens=` answers 402 + x402 v2 challenge on all five networks, never 500. The payment gate precedes body/param validation, so 400 responses are only observable after payment. Price and description read from the live catalog; the POST body shape is the one documented in the catalog description.*
