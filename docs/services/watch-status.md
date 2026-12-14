# watch-status

**Free status read for a watch created with `watch-put` and, when it has triggered, the decrypted result.**

- **Route**: `POST https://api.xynaptic.io/v1/watch-status`
- **Price**: free ($0.00)
- **Body**: `{ "watch_id": "wtc_…", "watch_secret": "xyn_…", "delete_after_read": true }`
  (`delete_after_read` is optional)
- **Output**: JSON with `status` (`waiting` | `triggered` | `expired`), `checks`, and `result`

```bash
curl -s -X POST https://api.xynaptic.io/v1/watch-status \
  -H 'Content-Type: application/json' \
  -d '{"watch_id":"wtc_a1b2c3d4e5f67890","watch_secret":"xyn_..."}'
# -> 200 with { "status": "waiting", "checks": 12 }
# -> 400 {"error":"fields required: watch_id + watch_secret"} when either field is missing
# -> 404 {"error":"WATCH_ID_UNKNOWN"} when the id was never created, purged or expired
```

**Response shape** (fields as described by the live catalog):

```json
{
  "status": "triggered",
  "checks": 214,
  "result": { "…": "decrypted server-side with your watch_secret" }
}
```

**Limits**: the read is useless without the `watch_secret` — the server decrypts the stored
result with it, so a leaked `watch_id` alone reveals nothing. A watch that has expired stops
being readable (`expired` status, then `WATCH_ID_UNKNOWN` after purge). No listing endpoint:
you must keep the `watch_id` you were given. Free endpoint, so no x402 challenge is raised.

*Verified 2026-12-14: `POST` with a bogus id answers `404 WATCH_ID_UNKNOWN`, empty body answers
`400 fields required: watch_id + watch_secret` — never a 500, and no payment challenge on this route.*
