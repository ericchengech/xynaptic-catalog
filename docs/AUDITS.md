# Audits publics — comment vérifier Xynaptic sans payer

Xynaptic publie deux **preuves datées** de son fonctionnement. Elles sont en lecture seule,
gratuites, et reproductibles par n'importe qui. Aucun paiement n'est nécessaire.

## 1. Audit du catalogue (« sweep »)

**À quoi ça sert.** Vérifier que chaque service annoncé dans le catalogue est réellement
appelable et facturé au prix affiché — sans faire confiance à une capture d'écran.

**Ce qui est contrôlé, service par service :**
1. un appel **sans en-tête de paiement** renvoie bien `HTTP 402` avec un challenge x402 exploitable (`accepts[]`) ;
2. le **prix du challenge** est identique au prix publié (`prices_by_network`, USDC 6 décimales) ;
3. la **page publique** `/s/<service>` répond `HTTP 200`.

**Publié sur :**
- dernier audit : https://api.xynaptic.io/trust/sweep/latest.txt
- audit daté (immuable) : `https://api.xynaptic.io/trust/sweep/AAAA-MM-JJ.txt`

**Reproduire soi-même** (aucun paiement, aucune écriture) :

```bash
# exemple sur un service
curl -s -i https://api.xynaptic.io/v1/crypto-price | head -20
# -> HTTP/2 402 + corps JSON contenant accepts[] (network, payTo, asset, maxAmountRequired)

# comparer avec le prix publié
curl -s https://api.xynaptic.io/ | jq '.services[] | select(.service=="crypto-price") | .prices_by_network'
```

## 2. QA MCP de bout en bout

**À quoi ça sert.** Prouver que le serveur MCP (`mcp.xynaptic.io/mcp`) fonctionne réellement :
poignée de main, découverte des outils, et un appel d'outil avec sa réponse.

**Séquence rejouée :** `initialize` → `tools/list` → `tools/call`, puis transcription publiée.

**Publié sur :**
- dernier essai : https://api.xynaptic.io/trust/mcp/latest.txt
- essai daté (immuable) : `https://api.xynaptic.io/trust/mcp/AAAA-MM-JJ.txt`

**Reproduire soi-même :**

```bash
curl -s -X POST https://mcp.xynaptic.io/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"verif","version":"1.0"}}}'
```

## Portée et limites

- Les audits sont **non destructifs** : aucun paiement, aucune écriture, aucune mutation.
- Ils respectent le rate-limit public (10 requêtes / 10 s par IP) ; les audits longs temporisent.
- Un audit peut relever des **anomalies** (endpoint muet, prix incohérent, page absente). Elles sont
  listées telles quelles, avec le service et le contrôle en échec. Elles ne sont pas corrigées
  automatiquement : elles deviennent une liste de correctifs.
- Les fichiers datés ne sont **jamais réécrits** : une URL = un audit.

## Contact

`contact@xynaptic.io` — précisez l'URL de l'audit concerné.

## Premiers audits publiés

| Date | Audit | Résultat |
|---|---|---|
| 2026-12-02 | Catalogue (220 services) | **220/220 conformes, 0 anomalie** — rev.2 après correctif |
| 2026-12-02 | MCP E2E | `initialize` + `tools/list` (24 outils) + `tools/call` → challenge x402 sur 5 réseaux |

- https://api.xynaptic.io/trust/sweep/2026-12-02.txt
- https://api.xynaptic.io/trust/mcp/2026-12-02.txt

La rev.1 du sweep (13:53 UTC) avait relevé 7 écarts : 2 faux positifs sur des routes gratuites
(corrigés dans la logique d'audit) et 5 services POST dont le pré-vol GET annonçait le prix de base
au lieu du prix par réseau (corrigé côté worker, vérifié en live). Le détail figure en pied du fichier daté.

## What is real, what is simulated

- **Try it buttons on the site (free sandbox).** The three "Try it — free, no payment" buttons call `/v1/demo/*` for
  `crypto-price`, `energy-price` and `company-search`. These calls are **free, need no API key and trigger no payment**;
  the response carries an `X-Demo-Remaining` header with the daily quota left.
- **Normal endpoints (`/v1/<service>`).** A call without payment returns **HTTP 402** with the exact price and payment
  options. Nothing is delivered until the payment is settled. That is the real, paid path.
- **Examples in the docs and on service pages.** They show the request shape. Unless they point explicitly to
  `/v1/demo/*`, they describe the paid path and **can trigger a real payment** if replayed with a funded wallet.
- **The public audits (`/trust/sweep/*`, `/trust/mcp/*`).** Generated with read-only calls: no payment, no write.
  They verify challenges, prices and reachability — they never settle a payment.
