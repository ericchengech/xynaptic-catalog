# security-insider

**Insider transactions (Form 4) of a US listed company: the 15 most recent filings with the officers who filed, dates and accession links.**

- **Route**: `GET https://api.xynaptic.io/v1/security-insider?ticker=AAPL`
- **Price**: **$0.02** per call (same on all five advertised networks: Base, Polygon, Arbitrum, Solana, Robinhood)
- **Required parameter**: `ticker` (US stock symbol, e.g. `AAPL`)
- **Output**: JSON with `ticker`, a `filings` array (Form 4, filed date, accession) and a short `summary`

```bash
curl -s 'https://api.xynaptic.io/v1/security-insider?ticker=AAPL'
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "security-insider",
  "ticker": "AAPL",
  "filings": [
    {
      "form": "4",
      "filed": "2026-09-24",
      "accession": "0001140361-26-037584"
    }
  ],
  "summary": "15 recent Form 4 filings."
}
```

**Limits**: US SEC Form 4 filings only, capped at the 15 most recent per ticker. No historical archive, no ownership breakdown, no price or valuation commentary. The catalog example shows `form` and `accession` but not the officer name or transaction amount — treat those fields as not guaranteed until observed in a paid response.

*Verified 2026-12-28: `GET` with a valid `ticker` and with no parameter both answer 402 + x402 v2 challenge on all five networks, never 500. The payment gate precedes parameter validation, so a 400 path cannot be observed without paying. Price and fields read from the live catalog.*
