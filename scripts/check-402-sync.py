#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check-402-sync.py — le prix du catalogue servi doit etre celui du 402.

Source de verite = le 402 (accepts.amount) : c'est le montant reellement preleve
au reglement. Le catalogue servi (https://api.xynaptic.io/, prices_by_network)
nourrit gen-catalog-docs.py, donc llms.txt/llms-full.txt. Si le catalogue
annonce moins que le 402, un agent lit "$0.01" dans la doc et paie $0.02.

Cause connue : le 402 applique les PLANCHERS du worker, mais les metadonnees du
catalogue sont reconstruites separement (rebuild-metadata.py / KV). Le plancher
du 04/12 (0,02 partout) y est passe sans reconstruction.

Modes :
  live (defaut) : GET / et GET /v1/<service> sur https://api.xynaptic.io/
  --catalogue F --quarante-deux F : fichiers locaux (tests, fixtures) ;
  --quarante-deux 'https://host/v1/{s}' : modele d'URL pour le 402.

Verifie, pour chaque reseau, le service le moins cher du catalogue (celui qui
fixe le "minimum per call" des docs) et compare aux accepts du 402.
Exit 1 des qu'une valeur diverge, avec une ligne DIVERGENCE par reseau.
"""
import argparse
import json
import sys
import urllib.error
import urllib.request

API = "https://api.xynaptic.io"

# Les accepts enumere chaque reseau deux fois (nom court puis CAIP-2).
COURT = {
    "base": "base", "eip155:8453": "base",
    "polygon": "polygon", "eip155:137": "polygon",
    "arbitrum": "arbitrum", "eip155:42161": "arbitrum",
    "solana": "solana", "solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp": "solana",
    "robinhood": "robinhood", "eip155:4663": "robinhood",
}
RESEAUX = ["base", "polygon", "arbitrum", "solana", "robinhood"]


def charger(url_ou_fichier):
    if url_ou_fichier.startswith("http://") or url_ou_fichier.startswith("https://"):
        try:
            with urllib.request.urlopen(url_ou_fichier, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            # Un 402 est le cas nominal ici : son corps EST le defi x402.
            if e.code == 402:
                return json.loads(e.read().decode("utf-8"))
            raise
    with open(url_ou_fichier, encoding="utf-8") as f:
        return json.load(f)


def minimum_par_reseau(catalogue):
    """{reseau: (service, prix)} du service le moins cher annonce par le catalogue."""
    out = {}
    for s in catalogue.get("services", []):
        for r, p in (s.get("prices_by_network") or {}).items():
            if isinstance(p, (int, float)) and p > 0 and r in RESEAUX:
                if r not in out or p < out[r][1]:
                    out[r] = (s["service"], float(p))
    return out


def prix_402(quarante_deux, service):
    """{reseau: montant} annonce dans accepts du 402 du service."""
    out = {}
    for a in quarante_deux.get("accepts") or []:
        court = COURT.get(str(a.get("network", "")))
        if not court:
            continue
        try:
            montant = int(a.get("amount")) / 1_000_000
        except (TypeError, ValueError):
            continue
        out[court] = montant  # court et CAIP portent le meme montant
    if not out:
        raise SystemExit(f"ECHEC : 402 de {service} sans accepts exploitables")
    return out


def verifier(catalogue_url, quarante_deux_fn):
    catalogue = charger(catalogue_url)
    mini = minimum_par_reseau(catalogue)
    if not mini:
        raise SystemExit("ECHEC : aucun prices_by_network exploitable")
    # Un seul 402 par service distinct (les minima partagent souvent le meme).
    services = sorted({v[0] for v in mini.values()})
    prix402 = {}
    for s in services:
        prix402[s] = prix_402(charger(quarante_deux_fn(s)), s)
    ecarts = []
    for r in RESEAUX:
        if r not in mini:
            continue
        service, prix_cat = mini[r]
        annonces = prix402.get(service, {})
        if r not in annonces:
            ecarts.append(f"DIVERGENCE {r} : catalogue {prix_cat:g} mais 402 muet")
            continue
        if abs(annonces[r] - prix_cat) > 1e-9:
            ecarts.append(
                f"DIVERGENCE {r} : catalogue {prix_cat:g} $ pour {service} "
                f"mais le 402 preleve {annonces[r]:g} $")
    for s in services:
        for r, p in sorted(prix402[s].items()):
            print(f"402 {s} {r} : {p:g} $")
    if ecarts:
        print("\n".join(ecarts))
        print(f"ECARTS : {len(ecarts)} — la doc (catalogue -> llms.txt) ment sur "
              f"le prix reellement preleve.")
        return 1
    print("OK : chaque prix du catalogue egale le montant du 402 correspondant.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--catalogue", default=API + "/",
                    help="URL ou fichier du catalogue servi (JSON)")
    ap.add_argument("--quarante-deux", default=None,
                    help="fichier JSON (meme pour tous les services) ou modele "
                         "d'URL avec {s} ; defaut : live /v1/{s}")
    a = ap.parse_args()
    if a.quarante_deux:
        if "{s}" in a.quarante_deux:
            fn = lambda s: a.quarante_deux.replace("{s}", s)
        else:
            fn = lambda s: a.quarante_deux  # un seul 402 pour tous (fixture)
    else:
        fn = lambda s: API + "/v1/" + s
    return verifier(a.catalogue, fn)


if __name__ == "__main__":
    sys.exit(main())
