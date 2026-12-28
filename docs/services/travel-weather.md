# travel-weather

**7-day daily forecast for any destination (open-meteo): min/max temperature, precipitation, wind, weather code and a best-day hint for trip planning.**

- **Route**: `GET https://api.xynaptic.io/v1/travel-weather?q=Jakarta` (or `?lat=-6.21&lon=106.85`)
- **Price**: **$0.02** per call (same on all five advertised networks: Base, Polygon, Arbitrum, Solana, Robinhood)
- **Required parameter**: one locator — `q` (city/destination name) or `lat` + `lon`
- **Output**: JSON with `q`, `days`, `best_day` and a short `summary`

```bash
curl -s 'https://api.xynaptic.io/v1/travel-weather?q=Jakarta'
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "travel-weather",
  "q": "Jakarta",
  "days": 7,
  "best_day": "2026-09-30",
  "summary": "7-day forecast: 24-33°C, rain likely on day 2."
}
```

**Limits**: 7-day forecast only — no hourly data, no historical weather, no marine/aviation forecast. One destination per call. Source is open-meteo, so forecast accuracy is open-meteo's; the catalog example only shows the summary fields, the per-day array shape is not spelled out.

*Verified 2026-12-28: `GET` with `?q=` and with no parameter both answer 402 + x402 v2 challenge on all five networks, never 500. Price and description read from `GET https://api.xynaptic.io/` and the 402 challenge the same day.*
