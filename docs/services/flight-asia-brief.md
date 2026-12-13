# flight-asia-brief

**Aviation panorama of a country: major airports with IATA codes and coordinates, and local airlines with their hubs. Wikidata open data.**

- **Route**: `GET https://api.xynaptic.io/v1/flight-asia-brief?country=Indonesia`
- **Price**: **$0.03** per call (same on Base, Polygon, Arbitrum, Solana and Robinhood)
- **Required parameter**: `country` — a country name, e.g. `Indonesia`, `Japan`, `France`
- **Output**: JSON with the country, airport and airline counts, and a summary line

```bash
curl -s "https://api.xynaptic.io/v1/flight-asia-brief?country=Indonesia"
# -> 402 Payment Required (x402 v2 challenge, $0.03)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "flight-asia-brief",
  "country": "Indonesia",
  "airports": 12,
  "airlines": 5,
  "summary": "Indonesia: 12 major airports, 5 airlines listed."
}
```

**Limits**: despite the name, the description says *any Asian (or world) country*, so non-Asian names are accepted in principle; airport coverage follows Wikidata's notion of "major airport" and is not exhaustive. Reference data only — no schedules, no live status, no fares. For a specific flight use `flight-status`; for airport conditions use `flight-airport-situation`. The full per-airport list is not shown in the catalog example, so the exact array field names should be checked on a first paid call.

*Verified 2026-12-07: unpaid requests (with and without `?country=`) answer 402 + x402 v2 challenge on all five networks, never 500. The payment gate runs before parameter validation, so a missing `country` cannot be observed as a 400 without paying. Price and description read from the live catalog.*
