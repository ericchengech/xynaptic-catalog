# Security notice — 2026-12-10 — Solana settlement drain

**Status: fixed.** Published for the record and for other x402 facilitators.

## What happened

On 10 December 2026 at 14:08 UTC, an external party drained the lamport balance of our
Solana fee-payer account through a crafted x402 settlement transaction.

Loss: **0.158 SOL** (≈ 9.40 USD). No private key was compromised. No merchant funds
(USDC) were affected. EVM settlement was never interrupted. Solana was withdrawn
from our advertised networks on 10 December while the verifier was hardened, and was
restored on 11 December after the fixes listed below shipped.

### Hardening shipped before Solana was re-enabled

- only `transferChecked` of the expected USDC mint, to the merchant's associated token
  account, is accepted — the destination token account is re-derived from `payTo`
  server-side and its owner checked (`solana.mjs`);
- the `System` program is rejected outright, so no lamport transfer can be smuggled in;
- `Associated Token Account` instructions are limited to a single `createIdempotent`
  for the merchant's own ATA (target, owner, mint and payer all verified);
- `ComputeBudget` is limited to `setComputeUnitLimit` capped at 1.4M CU;
- a blacklist of the attacker's accounts rejects any settlement transaction that
  references them.

## Mechanism

A Solana x402 settlement works like this: the client builds the transaction containing
a `transferChecked` of USDC to the merchant's token account, and the facilitator adds
its signature as fee payer.

Our verifier checked the USDC transfer (mint, destination, amount) and **ignored every
other instruction in the same transaction**. A transaction may legally contain several
instructions, and on Solana the fee payer's signature authorises all of them.

The attacker submitted a transaction with two instructions:

1. a legitimate `transferChecked` (which satisfied our check);
2. a `system transfer` from our fee payer to an address of their choosing.

We validated the first and signed the whole transaction. The second instruction
executed under our signature.

The 0.005 SOL credited to the fee payer before each attempt covered the fee of the
forged transaction, so it would pass simulation instead of being rejected.

## Indicators of compromise

- Receiving address: `EpYHbnkq6hdPPCoBhQ4hGPH5Gxq1GjuZW5o1ogkfJdrg`
  (active since 2026-12-06, over 1000 transactions — automated)
- Throwaway payer: `FoL7WE1W7JxA74rY8VdPZ6Bd4iwKBA4NhPjMJ72TmgDu`
  (5 transactions, created 2026-12-10 14:12 UTC, used only for this)
- Transactions:
  - `2r7voAPx8PYGChQuzPPfFto4LRxZz8paZXEbgGFug32ib7w6W5zTimF2uSbqvtgnia3B4Mpo1Ma1eMg8g4AfzGHf`
    — 0.158025157 SOL
  - `wzXpZmKgbZN7QP8va2PLhtGxt5Ns5NjN6vdr1qXHS29fuu462Bnh5NkEnpKMuJTEZCkVf17yj6wSL8zNt8mjLZq`
    — 0.00499 SOL

## Fix

Settlement transactions are now validated against an allow-list of programs:

- Token / Token-2022: exactly one `transferChecked`, checked as before
- ComputeBudget: only `setComputeUnitLimit`, capped (no `setComputeUnitPrice`)
- Associated Token Account: allowed for merchant ATA creation
- **System Program: rejected**
- Any other program: rejected

## Related public research

A related class of flaws in x402 facilitators was published on 22 October 2026
(25 vulnerabilities, 3 critical), fixed in `@x402/svm` 2.23.0. Root cause is the same:
decoding an instruction and acting on it without confirming its type first. No CVE was
assigned, so package audits do not flag it.

## For other facilitators

If you co-sign a client-supplied transaction, validate **every** instruction, by
program and by content, not only the one you are interested in. Keep the fee payer's
balance small: the loss here was bounded by the float we happened to hold, not by
anything we did right.
