# ticket-buy

**Buy prepaid credit (0.5–500 USDC, valid 30 days) and consume any Xynaptic service at 20/30/40% off with the `X-TICKET` header instead of signing a payment per call.**

- **Route**: `POST https://api.xynaptic.io/v1/ticket-buy`
- **Price**: the amount you buy — `amount_usd` between 0.5 and 500 (USDC, x402 v2); charged at network price
- **Body**: `{ "amount_usd": 1 }`
- **Output**: JSON with `ticket_id`, `ticket_secret`, `credit_usd`, `remaining_usd`, `network`, `discount_pct`, `expires_at`

```bash
curl -s -X POST https://api.xynaptic.io/v1/ticket-buy \
  -H 'Content-Type: application/json' -d '{"amount_usd":1}'
# -> 402 Payment Required (challenge = exactly 1.000000 USDC on Base)
# -> sign & retry with PAYMENT-SIGNATURE -> 200 with ticket_id + ticket_secret

# then, on any paid endpoint:
curl -s https://api.xynaptic.io/v1/crypto-price -H 'X-TICKET: tkt_...|xyn_...'
```

**Response shape** (catalog example):

```json
{
  "service": "ticket-buy",
  "ticket_id": "tkt_...",
  "ticket_secret": "xyn_...",
  "credit_usd": 0.5,
  "remaining_usd": 0.5,
  "network": "eip155:8453",
  "discount_pct": 20,
  "expires_at": "2027-01-30T11:01:36Z",
  "summary": "Prepaid ticket loaded: 0.50 USD, valid 30 days, 20/30/40% off all services."
}
```

**Discount tiers**: 20% for tickets from $0.50 to $99, 30% from $100 to $499, 40% from $500.

**Limits**: the challenge amount tracks `amount_usd` (e.g. `0.5` → 500000 atomic, `5` → 5000000, `500` → 500000000). Out-of-range values are rejected **before** payment:
`amount_usd: 0.1` and `501` both answer `400 {"error":"amount_usd must be between 0.5 and 500"}`.
An empty body still returns a 402 for the 0.50 minimum. `expires_at` is 30 days out; unused credit is lost at expiry.
A ticket is consumed server-side — keep `ticket_secret`, it is a bearer credential.

*Verified 2026-12-31: 402 challenges for 0.5 / 100 / 500 USDC; 400 for 0.1 and 501; paid QA purchase 0.50 USDC on Base confirmed.*
