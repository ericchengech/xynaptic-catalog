# artisan-plombier

**Find plumbers registered in a French department: official companies registry, active businesses only, with name, city and SIREN.**

- **Route**: `GET https://api.xynaptic.io/v1/artisan-plombier?dept=69`
- **Price**: **$0.02** per call (same on all five networks)
- **Required parameter**: `dept` — two-digit French department code (`69`, `75`, `2A`…); optional `city`
- **Output**: JSON with a `artisans` array (name, city), `count` and a summary line

```bash
curl -s "https://api.xynaptic.io/v1/artisan-plombier?dept=69"
# -> 402 Payment Required (x402 v2 challenge, $0.02)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (from the catalog example):

```json
{
  "service": "artisan-plombier",
  "dept": "69",
  "artisans": [{ "name": "DUPONT PLOMBIER", "city": "LYON" }],
  "count": 12,
  "summary": "12 plombier(s) actifs dans le dept 69."
}
```

**Limits**: company registry data only — no phone number, no rating, no availability, no quote. A SIREN is returned so contact details can be resolved separately through the registry. Department-wide results may be capped; the cap is not stated in the catalog, and `count` may exceed the number of entries actually returned. Sibling trades follow the same shape: `artisan-electricien`, `artisan-chauffagiste`, `artisan-menuisier`, `artisan-carreleur`, `artisan-macon`, `artisan-couvreur`, `artisan-peintre`, `artisan-serrurier`, `artisan-jardinier`.

*Verified 2026-12-07: unpaid request answers 402 + x402 v2 challenge on all five networks, never 500. The payment gate runs before parameter validation, so a missing `dept` cannot be observed as a 400 without paying. Price and description read from the live catalog.*
