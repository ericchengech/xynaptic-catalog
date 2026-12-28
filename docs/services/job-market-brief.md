# job-market-brief

**Recruitment tensions for any French department, from the official BMO survey (France Travail / Dares, 2026): top-10 hardest-to-fill jobs, or one job's hiring projects and difficulty share.**

- **Route**: `GET https://api.xynaptic.io/v1/job-market-brief?dept=45` (optionally `&metier=infirmier`)
- **Price**: **$0.02** per call (same on all five advertised networks: Base, Polygon, Arbitrum, Solana, Robinhood)
- **Required parameter**: `dept` (French department number, e.g. `45` for Loiret)
- **Output**: JSON with `dept`, `nom_dept`, a `top_tensions` array (`metier`, `projets`, `difficiles`) and a short `summary`

```bash
curl -s 'https://api.xynaptic.io/v1/job-market-brief?dept=45'
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "job-market-brief",
  "dept": "45",
  "nom_dept": "Loiret",
  "top_tensions": [
    { "metier": "Aides de cuisine", "projets": 952, "difficiles": 330 }
  ],
  "summary": "Loiret: top tension = aides de cuisine (330 projets difficiles)."
}
```

**Limits**: France only, department level — no city or company granularity, no salary data, no individual job listings. Based on the 2026 BMO survey, so it is an annual statistical picture, not a live job board. `metier` is described as optional but its exact matching behaviour (accent/case, partial names) is undocumented.

*Verified 2026-12-28: `GET` with `?dept=45` and with no parameter both answer 402 + x402 v2 challenge on all five networks, never 500. Price and fields read from the live catalog.*
