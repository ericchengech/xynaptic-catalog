# Wallet Watch — Xynaptic service reference

> Continuous monitoring of an EVM wallet against address-poisoning attacks. **Prepaid pass, no subscription** — 12 / 30 / 120 USDC for 30 / 90 / 365 days (one wallet, one network), paid in USDC via [x402](https://x402.org) on Base, Polygon, Arbitrum or Robinhood. Live on the catalog: https://xynaptic.io

**What it does.**

Address poisoning: an attacker generates look-alike addresses (same prefix/suffix, or homoglyph tricks like `0`→`o`, `l`→`1`) and dusts your transaction history, hoping a future copy-paste picks the decoy.

Wallet Watch scans recent on-chain activity around your wallet and flags look-alike counterparties:

- **Multi-wallet references (E1)**: declare up to 5 extra client wallets via `refs` — look-alikes of *any* of them are flagged, with `matched_reference` telling you which wallet was being imitated. A watch on your merchant wallet can therefore catch an attacker imitating your QA wallet.
- **Fake-token campaigns (E2)**: look-alike transfers in *unofficial* tokens (counterfeit "USDC", homoglyph token names) are reported as `suspects_info[]` — informational, not balance alerts, since a fake token cannot drain anything.
- **Webhook alert** (optional, https-only) fired when `suspects` is non-empty.

**How to use — prepaid pass.**

A pass binds to **one wallet + one network** for its whole validity. Renew manually by buying a new pass.

```
# 1. Buy a pass (3 tiers, chosen once, prepaid in USDC)
POST https://api.xynaptic.io/v1/wallet-watch/pass
   body: { "months": 1 | 3 | 12 }
-> 402 Payment Required:
     1 month  = 12 USDC  -> 30 days
     3 months = 30 USDC  -> 90 days
     12 months= 120 USDC -> 365 days
-> sign & retry with PAYMENT-SIGNATURE (x402 EIP-3009)
-> 200: { pass_id: "wwp_…", pass_secret: "xyn_…", months, days, price_usd,
          expires_at, how_to_use }

# 2. Register the watched wallet with the pass
POST https://api.xynaptic.io/v1/wallet-watch/register
   header: X-WWPASS: <pass_id>|<pass_secret>
   body: { "wallet": "0x…", "network": "base",
           "webhook_url": "https://yourapp/hook",   // optional
           "refs": ["0xQA-wallet", "0xother"] }     // optional, max 5
-> 200: { service, action: "register", wallet, network, watch_id,
          webhook_configured, pass_id, expires_at, next_step }

# 3. Read the scan (free while the pass is active)
POST https://api.xynaptic.io/v1/wallet-watch/status
   body: { "wallet": "0x…", "network": "base", "refs": ["0x…"] }   // refs optional override
-> 200 JSON:
{
  "txs_checked": 24,
  "source": "blockscout",
  "blocks_scanned": 90000,
  "suspects": [ { "counterparty": "0x...", "tx_hash": "0x...", "reason": "near_identical",
                  "distance": 1, "matched_reference": "0x...", "homoglyph_folded": true } ],
  "suspects_info": [ { "hash": "0x...", "from": "0x...", "token": "0x...",
                       "token_symbol": "USDC", "matched_reference": "0x..." } ],
  "refs_watched": ["0xwatched", "0xref1"],
  "last_checked": "2026-11-18T11:44:29Z",
  "webhook_notified": false
}

# Optional: check the pass itself (no payment)
POST https://api.xynaptic.io/v1/wallet-watch/pass/status
   body: { "pass_id": "wwp_…", "pass_secret": "xyn_…" }
-> 200: { ok, object: "pass", pass_id, months, days, price_usd, wallet, network,
          status, expired, expires_at }
```

**Legacy one-step payment.** `POST /v1/wallet-watch/register` without `X-WWPASS` still answers a
12 USDC x402 challenge and creates a 30-day pass on payment (`months=1`, one wallet + one network).
Prefer `POST /v1/wallet-watch/pass` for the 90-day and 365-day tiers.

**Real response (live 2026-11-18, merchant wallet watched with its QA wallet as ref — caught the 2026-11-16 poisoning twin):**

```json
{
  "txs_checked": 35, "source": "blockscout", "blocks_scanned": 90000,
  "suspects": [{
    "counterparty": "0x8e812CDC6c95C3ee5d822CA8A63fe6bc7dcC9A3",
    "tx_hash": "0x998520504645e0cd099c7ab9f47a6a400c7498c537c604de9bd1d559d9d8acb0",
    "matched_reference": "0x8e813831d30c47aca0e12e92c35fe341eed0c9a3",
    "reason": "shared_affixes", "distance": 27,
    "shared_prefix": 4, "shared_suffix": 4,
    "homoglyph_only": false, "homoglyph_folded": false
  }],
  "suspects_info": [],
  "refs_watched": ["0x4ff893df9ab8603d5460fbbaee0d9b8c0fa4d5e9", "0x8e813831d30c47aca0e12e92c35fe341eed0c9a3"],
  "last_checked": "2026-11-18T12:09:56Z", "webhook_notified": false,
  "disclaimer": "heuristic look-alike detection on recent USDC transfers of the watched wallet + up to 5 reference wallets; unofficial-token look-alike transfers reported as suspects_info (informational) — always verify addresses character by character before signing."
}
```
The imitated wallet here is the *reference* (QA), not the watched one — exactly the cross-wallet case E1 covers.

**Networks.** `base`, `polygon`, `arbitrum`, `robinhood` (EVM only; Robinhood Chain reads via Blockscout).
One pass covers one wallet on one network; a second wallet or network needs a second pass.

**Detection heuristic.** Homoglyph folding (`o→0`, `i/l→1`) then Levenshtein distance ≤ 3 (`near_identical`) or shared prefix+suffix ≥ 4 (`shared_affixes`). Always verify addresses character by character before signing.

**Error cases.**

- `400` on `/pass` — `months` not `1`, `3` or `12` (response lists the three tiers)
- `400` on `/register` — `wallet` missing/invalid, unsupported network, `refs` > 5 or invalid entries, `refs` containing the watched wallet, webhook not https or pointing at localhost/private/literal-IP targets (anti-SSRF)
- `403` — wrong `pass_secret` on `/pass/status` or `X-WWPASS`
- `404` on `/register` / `/status` — `pass_id` or wallet not found
- `409` on `/register` — wallet already registered on that network, or pass already bound to another wallet+network
- `410` on `/register` — pass expired (buy a new pass)

**Try it without paying.**

```
GET https://api.xynaptic.io/v1/wallet-watch
-> 402 with accepts[] (Base / Polygon / Arbitrum / Robinhood, USDC) and the pass flow
POST https://api.xynaptic.io/v1/wallet-watch/pass  {"months":1}
-> 402 challenge 12 USDC / 30 days
```

*Update 2026-12-26: prepaid pass (12/30/120 USDC for 30/90/365 days) replaces the monthly subscription; `X-WWPASS` binds a pass to one wallet + network; `POST /v1/wallet-watch/pass/status` checks it. Legacy `wallet-poisoning-watch` name kept for this doc slug.*
