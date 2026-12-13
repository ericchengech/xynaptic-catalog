# tender-search

**French public procurement notices (BOAMP) searchable by keyword, buyer, department and recency.**

- **Route**: `GET https://api.xynaptic.io/v1/tender-search?q=informatique`
- **Price**: **$0.02** per call (same on all five networks)
- **Required parameter**: `q` (keyword); optional `buyer`, `dept`, `days`, `limit`
- **Output**: JSON with the query, total match count and a `notices` array

```bash
curl -s "https://api.xynaptic.io/v1/tender-search?q=informatique&dept=75&days=30&limit=10"
# -> 402 Payment Required (x402 v2 challenge, $0.02)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "tender-search",
  "q": "informatique",
  "total": 8307,
  "notices": [
    {
      "idweb": "25-123456",
      "objet": "Prestations informatiques...",
      "famille_libelle": "Services informatiques",
      "code_departement": "75",
      "dateparution": "2026-09-20"
    }
  ],
  "summary": "8307 notices, 5 returned."
}
```

**Limits**: BOAMP notices only — this is the publication feed, so you get the notice, not the full tender dossier (DCE) or the award result. `total` is the number of matches before `limit`, and the default `limit` is not stated: budget several calls if you need exhaustive coverage. Full notice text and attachments must be fetched from the buyer's platform using `idweb`. French public buyers only; no EU-wide TED coverage is documented.

*Verified 2026-12-07: unpaid request answers 402 + x402 v2 challenge on all five networks, never 500. The payment gate precedes parameter validation, so a missing `q` cannot be observed as a 400 without paying. Price and description read from the live catalog.*
