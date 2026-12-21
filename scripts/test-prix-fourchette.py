#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test-prix-fourchette.py — la fourchette de prix annoncee doit venir du catalogue.

Constat du 21/12 : l'entete de llms-full.txt annoncait "Prices $0.001-$0.50"
alors que le catalogue servi facture $0.02 minimum (services payants) et $12
maximum (wallet-watch), avec $1 (security-sim) et $2 (repo-security-audit-large)
entre les deux. Le generateur ecrivait cette fourchette en dur : un agent qui
dimensionne son budget sur l'entete sous-estimait le plafond d'un facteur 24.

Le test est hors-ligne (aucun reseau) :
  1. llms-full.txt : la fourchette de l'entete = les prix listes dans le fichier
     (fichier genere depuis le catalogue live et deja verrouille par catalog:check).
  2. Le generateur derive la fourchette d'un catalogue fixture ($0.02-$12),
     preuve que la valeur n'est plus en dur.
  3. Negatif : un entete retampe en "$0.001-$0.50" est detecte.

Usage : python3 scripts/test-prix-fourchette.py   (exit 1 si divergence)
"""
import importlib.util
import os
import re
import sys

DEPOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(DEPOT, "llms-full.txt")
GEN = os.path.join(DEPOT, "scripts", "gen-catalog-docs.py")

RE_ENTETE = re.compile(r"Prices \$([0-9.]+)-\$([0-9.]+),")
RE_SERVICE = re.compile(r"^### [a-z0-9-]+ — \$([0-9.]+)\s*$", re.M)


def charger_generateur():
    spec = importlib.util.spec_from_file_location("gen_catalog_docs", GEN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fourchette_fichier(texte):
    """(min, max) des prix payants listes dans un llms-full.txt."""
    prix = [float(x) for x in RE_SERVICE.findall(texte) if float(x) > 0]
    if not prix:
        return None
    return min(prix), max(prix)


def verifier_texte(texte):
    """Rend la liste des ecarts entre entete et prix listes."""
    m = RE_ENTETE.search(texte.splitlines()[0] if texte.splitlines() else "")
    if not m:
        return ["entete sans fourchette 'Prices $x-y' lisible"]
    annonce = (float(m.group(1)), float(m.group(2)))
    reelle = fourchette_fichier(texte)
    if reelle is None:
        return ["aucun prix payant lisible dans le fichier"]
    if abs(annonce[0] - reelle[0]) > 1e-9 or abs(annonce[1] - reelle[1]) > 1e-9:
        return ["entete annonce $%g-$%g, prix listes $%g-$%g"
                % (annonce[0], annonce[1], reelle[0], reelle[1])]
    return []


def main():
    echecs = []

    with open(FULL, encoding="utf8") as f:
        texte = f.read()
    ecarts = verifier_texte(texte)
    if ecarts:
        echecs += ecarts
    else:
        f = fourchette_fichier(texte)
        print("OK     : llms-full.txt annonce $%g-$%g = prix listes" % f)

    gen = charger_generateur()
    fixture = {"services_count": 3, "services": [
        {"service": "gratuit", "price_usd": 0, "prices_by_network": {}, "description": "", "endpoint": "/v1/gratuit"},
        {"service": "petit", "price_usd": 0.02, "prices_by_network": {}, "description": "", "endpoint": "/v1/petit"},
        {"service": "cher", "price_usd": 12, "prices_by_network": {}, "description": "", "endpoint": "/v1/cher"},
    ]}
    entete = gen.corps_llms_full(fixture, []).splitlines()[0]
    if "Prices $0.02-$12," not in entete:
        echecs.append("generateur n'a pas derive $0.02-$12 : %r" % entete[:160])
    else:
        print("OK     : generateur derive la fourchette du catalogue ($0.02-$12)")

    piege = texte.replace("Prices $%g-$%g," % fourchette_fichier(texte),
                          "Prices $0.001-$0.50,", 1)
    if piege == texte or not verifier_texte(piege):
        echecs.append("entete retampe a $0.001-$0.50 NON detecte")
    else:
        print("OK     : negatif — entete retampe a $0.001-$0.50 detecte")

    if echecs:
        print("\nECHEC : la fourchette annoncee diverge du catalogue :")
        for e in echecs:
            print("  - " + e)
        return 1
    print("\nOK : la fourchette de prix annoncee vient du catalogue")
    return 0


if __name__ == "__main__":
    sys.exit(main())
