# company-international-profile

**Global company identity from a single registry identifier: LEI, US CIK, UK company number, Canada corp_id or Australia ABN.**

- **Route**: `GET https://api.xynaptic.io/v1/company-international-profile`
- **Price**: **$0.03** per call (same on all five networks)
- **Identifiers**: one of `lei`, `cik`, `company_number`, `corp_id`, `abn`
- **Output**: JSON with identity fields, status, address, jurisdiction, legal form, local identifiers and source

```bash
# France/global — GLEIF LEI
curl -s "https://api.xynaptic.io/v1/company-international-profile?lei=969500KMUQ2B6CBAF162"

# US — SEC EDGAR CIK (Apple Inc.)
curl -s "https://api.xynaptic.io/v1/company-international-profile?cik=0000320193"

# UK — Companies House company number (Tesco PLC)
curl -s "https://api.xynaptic.io/v1/company-international-profile?company_number=00445790"

# Canada — Corporations Canada corpId (Shopify Commerce Inc.)
curl -s "https://api.xynaptic.io/v1/company-international-profile?corp_id=4368525"

# Australia — ABN Lookup (Woolworths Group Limited)
curl -s "https://api.xynaptic.io/v1/company-international-profile?abn=88000014675"
```

**Response shapes** (from paid staging/prod tests):

```json
{
  "service": "company-international-profile",
  "lei": "W38RGI023J3WT1HWRP32",
  "legal_name": "Siemens Aktiengesellschaft",
  "status": "ISSUED",
  "country": null,
  "legal_address": {"city": "München", "region": "DE-BY", "postal_code": "80333", "country": "DE"},
  "legal_jurisdiction": null,
  "legal_form": "6QQB",
  "summary": "Siemens Aktiengesellschaft — LEI ISSUED, München ?."
}
```

```json
{
  "service": "company-us-profile",
  "legal_name": "Apple Inc.",
  "status": "ACTIVE",
  "country": "US",
  "tickers": ["AAPL"],
  "sic_description": "Electronic Computers",
  "legal_address": {"line": "ONE APPLE PARK WAY", "city": "CUPERTINO", "region": "CA", "postal_code": "95014", "country": "US"},
  "data": {"source": "SEC EDGAR (US public company filings)", "cik": "0000320193"}
}
```

**Limits**: identity only — no financials, no officers, no ownership tree, no sanctions screening (use `sanctions-screen` or the supplier/KYB Skills for screening). GLEIF covers entities with an LEI; local registries improve coverage for US public companies (SEC), UK companies (Companies House public), Canadian federal corporations and Australian ABN holders. For CN/JP/KR, local registry depth is not yet enabled and the generic search falls back to GLEIF where available.

*Verified 2026-12-28: paid tests `Apple Inc.` (CIK 0000320193), `TESCO PLC` (UK 00445790), `Shopify Commerce Inc.` (CA 4368525) and `WOOLWORTHS GROUP LIMITED` (AU 88000014675) return 200 with the identity payload.*
