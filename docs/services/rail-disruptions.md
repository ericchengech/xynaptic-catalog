# rail-disruptions

**Active French rail disruptions (strikes, works, cancellations, incidents, derailments) with importance scoring and agent-ready actions.**

- **Route**: `GET https://api.xynaptic.io/v1/rail-disruptions`
- **Price**: **$0.02** per call (same on all five networks)
- **Parameters**: none
- **Output**: JSON with `assessment`, `summary` and the disruption records; refreshed every 2 hours

```bash
curl -s https://api.xynaptic.io/v1/rail-disruptions
# -> 402 Payment Required (x402 v2 challenge, 0.02 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "service": "rail-disruptions",
  "generated_at": "2026-09-23T10:00:00Z",
  "assessment": { "active_disruptions": 3 },
  "summary": "3 perturbations ferroviaires actives en France (12h)."
}
```

**Limits**: France only. The catalog describes active disruptions over a 12-hour window refreshed
every 2 hours, so between refreshes the feed can be up to 2 hours old; no archive or pagination
is documented. The example only shows `service`, `generated_at`, `assessment.active_disruptions`
and `summary` — the per-disruption array and its fields (importance score, actions) are described
in prose but not shown in the example: validate the shape after a paid call before relying on a
specific key. The summary is in French; do not assume an English copy. The call is unauthenticated
and parameterless, so the only cost control is the 402 gate.

*Verified 2026-12-21: `GET` answers `402` + x402 v2 challenge on all five networks (20000 atomic
units = $0.02) without payment, no 500. Window, refresh rate and coverage read from the live
catalog description.*
