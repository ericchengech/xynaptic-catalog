# company-international-profile

**Global company identity by LEI: legal name, legal address, country, jurisdiction, legal form, registration authority and LEI status with dates.**

- **Route**: `GET https://api.xynaptic.io/v1/company-international-profile?lei=969500KMUQ2B6CBAF162`
- **Price**: **$0.03** per call (same on all five networks)
- **Required parameter**: `lei` — 20-character Legal Entity Identifier
- **Output**: JSON with the identity fields and a summary line

```bash
curl -s "https://api.xynaptic.io/v1/company-international-profile?lei=969500KMUQ2B6CBAF162"
# -> 402 Payment Required (x402 v2 challenge, $0.03)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "company-international-profile",
  "lei": "969500KMUQ2B6CBAF162",
  "legal_name": "DANONE",
  "country": "FR",
  "jurisdiction": "FR",
  "legal_form": "K65D",
  "status": "ISSUED",
  "summary": "DANONE, Paris FR — LEI active."
}
```

**Limits**: identity only — no financials, no officers, no ownership tree, no sanctions screening. LEI coverage is good for registered legal entities but many small businesses have none, and an LEI does not mean the entity is trading. `status` is GLEIF's (`ISSUED` / `LAPSED` / `RETIRED`); a lapsed LEI is stale reference data, not a risk signal by itself. To find an LEI from a name, use `company-international-search`.

*Verified 2026-12-07: unpaid request answers 402 + x402 v2 challenge on all five networks, never 500. The payment gate precedes parameter validation, so a missing `lei` cannot be observed as a 400 without paying. Price and description read from the live catalog.*
