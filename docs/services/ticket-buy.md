# ticket-buy

**Buy prepaid credit (0.5–20 USDC, valid 90 days) and consume any Xynaptic service at 20% off with the `X-TICKET` header instead of signing a payment per call.**

- **Route**: `POST https://api.xynaptic.io/v1/ticket-buy`
- **Price**: the amount you buy — `amount_usd` between 0.5 and 20 (USDC, x402 v2); charged at network price
- **Body**: `{ "amount_usd": 1 }`
- **Output**: JSON with `ticket_id`, `ticket_secret`, `credit_usdc`, `expires_at`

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
  "credit_usdc": 0.5,
  "expires_at": "2026-12-12T00:00:00Z",
  "summary": "Prepaid ticket created - send X-TICKET: tkt_...|xyn_... on any endpoint."
}
```

**Limits**: the challenge amount tracks `amount_usd` (probed: `0.5` → 500000 atomic, `5` →
5000000, `20` → 2000000×10 = 20000000). Out-of-range values are rejected **before** payment:
`amount_usd: 0.1` and `25` both answer `400 {"error":"amount_usd must be between 0.5 and 20"}` —
one of the rare routes where parameter validation precedes the payment gate. An empty body still
returns a 402 for the 0.50 minimum. `expires_at` is 90 days out; unused credit is lost at expiry.
A ticket is consumed server-side — keep `ticket_secret`, it is a bearer credential.

*Verified 2026-12-14: 402 challenges decoded for 0.5 / 5 / 20 USDC; 400 observed for 0.1 and 25;
empty body returns a 0.50 challenge. Price floor and range text read from the live challenge.*
