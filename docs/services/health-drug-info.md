# health-drug-info

**Official drug fact sheet from openFDA: active ingredient, brand and generic names, form, route, dosage-label highlights and warnings.**

- **Route**: `GET https://api.xynaptic.io/v1/health-drug-info?drug=aspirin` (or `?code=<NDC>`)
- **Price**: **$0.02** per call (same on all five networks)
- **Required parameter**: `drug` (name) or `code` (NDC product code)
- **Output**: JSON with the matched drug, active ingredient, forms, warning count and a summary

```bash
curl -s "https://api.xynaptic.io/v1/health-drug-info?drug=aspirin"
# -> 402 Payment Required (x402 v2 challenge, $0.02)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "health-drug-info",
  "drug": "aspirin",
  "active_ingredient": "ASPIRIN",
  "forms": ["TABLET"],
  "warnings": 2,
  "summary": "Aspirin: official label, 2 boxed warnings."
}
```

**Limits**: US labels (openFDA) — a drug marketed only in the EU may return nothing useful. Brand-name lookups can hit several labels and the catalog example does not show which one wins; pass an NDC code when the exact product matters. `warnings` is a count in the example, so read the returned label text rather than relying on the number alone. Informational only, not medical advice.

*Verified 2026-12-07: unpaid request answers 402 + x402 v2 challenge on all five networks, never 500. The payment gate precedes parameter validation, so the missing-parameter 400 cannot be observed without paying. Price and description read from the live catalog.*
