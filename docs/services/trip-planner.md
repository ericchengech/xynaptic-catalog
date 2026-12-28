# trip-planner

**Full train itinerary between two French stations or cities (SNCF): times, duration, transfers and a best pick.**

- **Route**: `GET https://api.xynaptic.io/v1/trip-planner?from=Paris&to=Lyon` (optional `&date=&time=`)
- **Price**: **$0.03** per call (same on all five advertised networks: Base, Polygon, Arbitrum, Solana, Robinhood)
- **Required parameters**: `from` and `to` (French station or city names)
- **Output**: JSON with `from`, `to`, `journeys` count, a `best` object (`departure`, `arrival`, `duration_min`, `transfers`, `co2_g`) and a short `summary`

```bash
curl -s 'https://api.xynaptic.io/v1/trip-planner?from=Paris&to=Lyon'
# -> 402 Payment Required (x402 v2 challenge, 0.03 USDC)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "trip-planner",
  "from": "Paris Gare de Lyon",
  "to": "Lyon Part-Dieu",
  "journeys": 3,
  "best": {
    "departure": "30/09 08:00",
    "arrival": "30/09 10:32",
    "duration_min": 152,
    "transfers": 0,
    "co2_g": 1129
  },
  "summary": "Paris → Lyon: 3 journeys, best 08:00 direct, 2h32."
}
```

**Limits**: French rail only (SNCF), station-to-station or city-to-city. No booking, no fare/price, no seat availability, no international legs. `date` and `time` are listed as optional but their accepted formats are not documented; the example timestamps use `DD/MM HH:MM`. Only the `best` journey is shown in the example — the full `journeys` array shape is not spelled out.

*Verified 2026-12-28: `GET` with `?from=Paris&to=Lyon` and with no parameter both answer 402 + x402 v2 challenge on all five networks, never 500. Price and fields read from the live catalog and the decoded 402 challenge (`amount: 30000`).*
