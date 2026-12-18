# Industry & Commodities — Xynaptic service reference

> 11 pay-per-request services. No API key. No subscription. Pay in USDC via [x402](https://x402.org) on Base, Solana or Polygon. Machine-readable catalog: https://api.xynaptic.io

**How x402 works**

`GET` any endpoint → `402 Payment Required` → sign EIP-3009 (or any x402 client / Solana / Polygon) → retry with `PAYMENT-SIGNATURE` header → `200` JSON, agent-ready.

---

## `commodity-price` — $0.02

`GET https://api.xynaptic.io/v1/commodity-price` — `(asset ou assets)`

**What it does.**

Xynaptic Commodity Price — live commodity prices: Brent, WTI, natural gas, copper, aluminum, gold, silver, platinum, palladium, lithium, coal, wheat and 20+ more, with daily change. GET ?asset=copper (or ?assets=copper,gold). Live futures data.

**How to use.**

```
GET https://api.xynaptic.io/v1/commodity-price (asset ou assets)
-> 402 Payment Required (price: $0.02)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: facts, assessment, summary — agent-ready
```

---

## `battery-metals-brief` — $0.03

`GET https://api.xynaptic.io/v1/battery-metals-brief` — `(?assets=filtre — brief metaux batterie/EV : lithium, cuivre, platine, palladium)`

**What it does.**

Xynaptic Battery Metals Brief — the EV-transition metals reading in one call: lithium, copper, platinum, palladium prices with daily moves, plus aluminum and silver — the battery and catalyst chain — and a composite tension verdict for EV supply chains. GET no params (optional ?assets=lithium,copper).

**How to use.**

```
GET https://api.xynaptic.io/v1/battery-metals-brief (?assets=filtre — brief metaux batterie/EV : lithium, cuivre, platine, palladium)
-> 402 Payment Required (price: $0.03)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: facts, assessment, summary — agent-ready
```

---

## `industrial-raw-materials` — $0.02

`GET https://api.xynaptic.io/v1/industrial-raw-materials`

**What it does.**

Xynaptic Raw Materials — the raw materials panorama by family: energy (oil, gas, coal), metals (copper, aluminum, gold, zinc), agriculture (wheat, corn, soy, coffee, sugar) — current prices and daily moves in one call. GET (?family=metals).

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-raw-materials
-> 402 Payment Required (price: $0.02)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: facts, assessment, summary — agent-ready
```

---

## `industrial-price` — $0.02

`GET https://api.xynaptic.io/v1/industrial-price` — `(sector?)`

**What it does.**

Xynaptic Industrial Price — French industrial producer price indices (IPPI) from INSEE official statistics: monthly price evolution by industrial sector. GET ?sector=all. Official French data.

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-price (sector?)
-> 402 Payment Required (price: $0.02)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: facts, assessment, summary — agent-ready
```

---

## `industrial-market` — $0.03

`GET https://api.xynaptic.io/v1/industrial-market` — `(sector?)`

**What it does.**

Xynaptic Industrial Market — industrial sector profile: producer price indices (INSEE), commodity input costs, live sector press — a one-call market synthesis. GET ?sector=manufacturing.

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-market (sector?)
-> 402 Payment Required (price: $0.03)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: facts, assessment, summary — agent-ready
```

---

## `industrial-news` — $0.02

`GET https://api.xynaptic.io/v1/industrial-news` — `(summarize?)`

**What it does.**

Xynaptic Industrial News — live industrial/manufacturing press feed (Google News RSS): real titled articles + optional LLM synthesis. GET (&summarize=true).

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-news (summarize?)
-> 402 Payment Required (price: $0.02)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: facts, assessment, summary — agent-ready
```

---

## `industrial-energy` — $0.02

`GET https://api.xynaptic.io/v1/industrial-energy` — `(region?)`

**What it does.**

Xynaptic Industrial Energy — energy costs for industrial users: spot electricity prices, gas prices, and the energy transition context — what energy costs mean for production. GET ?region=fr.

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-energy (region?)
-> 402 Payment Required (price: $0.02)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: facts, assessment, summary — agent-ready
```

---

## `industrial-production-risk` — $0.03

`GET https://api.xynaptic.io/v1/industrial-production-risk`

**What it does.**

Xynaptic Production Risk — describe your production chain (suppliers, materials, locations), we analyze fragility points: single-sourcing, volatile input prices, geographic concentration. POST { description, materials?, suppliers? }. LLM composite.

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-production-risk
-> 402 Payment Required (price: $0.03)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: facts, assessment, summary — agent-ready
```

---

## `industrial-supply` — $0.02

`GET https://api.xynaptic.io/v1/industrial-supply` — `(sector)`

**What it does.**

Xynaptic Industrial Supply — supply/demand tension reading for a sector: input price evolution (commodities + IPPI), sector press signals — a transparent tension indicator. GET ?sector=metallurgy. Composite, honest method.

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-supply (sector)
-> 402 Payment Required (price: $0.02)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: facts, assessment, summary — agent-ready
```

---

## `industrial-logistics-risk` — $0.03

`GET https://api.xynaptic.io/v1/industrial-logistics-risk`

**What it does.**

Xynaptic Logistics Risk — current logistics disruptions affecting French/European flows: rail strikes (SNCF official data), sector press, + your specific route analysis. GET ?mode=rail (or POST a route description).

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-logistics-risk
-> 402 Payment Required (price: $0.03)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: facts, assessment, summary — agent-ready
```

---

## `industrial-factory-status` — $0.02

`GET https://api.xynaptic.io/v1/industrial-factory-status`

**What it does.**

Xynaptic Factory Status — the publicly known state of an industrial site: press mentions, company registry (active?), recent announcements. GET ?site=Nom+d+usine. Public information composite — not internal telemetry.

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-factory-status
-> 402 Payment Required (price: $0.02)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: facts, assessment, summary — agent-ready
```

---

## `industrial-trade-price` — $0.03

`GET https://api.xynaptic.io/v1/industrial-trade-price` — `(product, origin)`

**What it does.**

Xynaptic Industrial Trade Price — monthly unit value of EU imports by product and country of origin, from Eurostat Comext (customs value divided by net mass, EUR per tonne). Eleven months of history, with the monthly tonnage published alongside every price so a thin month cannot pass for a market. Public source, redistributable under attribution. Not a market assessment: a customs code mixes grades, and Chinese steel volumes are reduced by anti-dumping duties.

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-trade-price?product=7208&origin=CN
-> 402 Payment Required (price: $0.03)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: monthly unit values, tonnage, coverage and caveats
```

---

## `industrial-material-series` — $0.50

`GET https://api.xynaptic.io/v1/industrial-material-series` — `(series_id)`

**What it does.**

Twelve months of history for one material series, by origin: the published value, its USD conversion with the ECB reference rate and the rate date, the 12-month median, min and max. Fixed depth of twelve months — the price is the analysis, not a quote. Coverage block states what is and is not published.

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-material-series?series_id=steel.HRC.in
-> 402 Payment Required (price: $0.50)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: series, points (EUR + USD + fx_rate + fx_date), stats, coverage
```

---

## `industrial-material-compare` — $1.00

`GET https://api.xynaptic.io/v1/industrial-material-compare` — `(series_prefix)`

**What it does.**

One material, every origin we cover, compared over twelve months: latest price per origin, 12-month median, the gap to the cheapest and the ranking a buyer needs to choose a supplier. The decision product for procurement.

**How to use.**

```
GET https://api.xynaptic.io/v1/industrial-material-compare?series_prefix=steel.HRC
-> 402 Payment Required (price: $1.00)
-> sign & retry with PAYMENT-SIGNATURE header
-> 200 JSON: origins, ranking, cheapest, spread_pct_vs_cheapest, coverage
```
