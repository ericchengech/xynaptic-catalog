#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test-mcp-fallback.py — garde-fou sur ce que le pont MCP annonce quand il est seul.

Le pont index.js sert l'introspection en local (initialize, tools/list) pour
demarrer dans un bac a sable sans reseau. Deux valeurs y sont ecrites a la main
et derivent donc en silence :

  - serverInfo.version, qui doit etre la version du paquet (ce que l'agent
    appelant voit et signale dans ses rapports) ;
  - la liste de secours OUTILS_SECOURS, dont chaque description porte un prix
    ("price: $0.010 per call"). Ces prix viennent du catalogue, pas d'une
    relecture humaine.

Ce test lance le pont avec un endpoint INJOIGNABLE (127.0.0.1:9), donc le
chemin de secours est force, et compare ce qu'il annonce aux sources qui ne
mentent pas :

  - version  -> package.json
  - prix     -> llms-full.txt, qui est genere depuis le catalogue live
                (gen-catalog-docs.py) et deja verrouille par catalog:check.

Pourquoi : au 14/12/2026 le pont annoncait la version 1.3.17 alors que
package.json etait en 1.3.19, et crypto-price "$0.010 per call" alors que le
catalogue servi le facture $0.02. Un client MCP qui lit la liste de secours
sous-estimait donc le prix d'un facteur 2 sans aucun signal.

Usage : python3 scripts/test-mcp-fallback.py   (exit 1 si divergence)
"""
import json
import os
import re
import subprocess
import sys

DEPOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PONT = os.path.join(DEPOT, "index.js")
FULL = os.path.join(DEPOT, "llms-full.txt")
PAQUET = os.path.join(DEPOT, "package.json")

# Endpoint volontairement mort : poster() leve, tools/list retombe sur OUTILS_SECOURS.
ENDPOINT_MORT = "http://127.0.0.1:9/mcp"


def interroger():
    """Envoie initialize + tools/list au pont et rend les deux reponses."""
    entrees = "\n".join([
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                    "params": {"protocolVersion": "2025-06-18"}}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
    ]) + "\n"
    env = dict(os.environ, XYNAPTIC_MCP_ENDPOINT=ENDPOINT_MORT)
    p = subprocess.run(["node", PONT], input=entrees, capture_output=True,
                       text=True, timeout=60, env=env)
    if p.returncode != 0:
        sys.exit("test-mcp-fallback: le pont est sorti en %s\n%s" % (p.returncode, p.stderr[-800:]))
    out = {}
    for ligne in p.stdout.splitlines():
        ligne = ligne.strip()
        if not ligne:
            continue
        try:
            msg = json.loads(ligne)
        except ValueError:
            continue
        if msg.get("id") in (1, 2) and "result" in msg:
            out[msg["id"]] = msg["result"]
    if 1 not in out or 2 not in out:
        sys.exit("test-mcp-fallback: reponses initialize/tools/list illisibles\n%s" % p.stdout[:800])
    return out[1], out[2]


def prix_documentes():
    """{service: prix} depuis llms-full.txt (genere du catalogue live)."""
    prix = {}
    with open(FULL, encoding="utf8") as f:
        for ligne in f:
            m = re.match(r"^### ([a-z0-9-]+) — \$([0-9.]+)\s*$", ligne)
            if m:
                prix[m.group(1)] = float(m.group(2))
    return prix


def main():
    echecs = []
    init, liste = interroger()

    # 1. Version annoncee = version du paquet.
    with open(PAQUET, encoding="utf8") as f:
        version_paquet = json.load(f)["version"]
    version_pont = init.get("serverInfo", {}).get("version")
    if version_pont != version_paquet:
        echecs.append("serverInfo.version = %r, package.json = %r"
                      % (version_pont, version_paquet))
    else:
        print("OK      : serverInfo.version = package.json (%s)" % version_paquet)

    # 2. Chaque prix annonce dans la liste de secours = prix du catalogue.
    prix = prix_documentes()
    if not prix:
        sys.exit("test-mcp-fallback: aucun prix lisible dans llms-full.txt")
    outils = liste.get("tools") or []
    if not outils:
        echecs.append("tools/list de secours est vide")
    verifies = 0
    for outil in outils:
        nom = outil.get("name")
        if nom not in prix:
            continue  # xynaptic-status / xynaptic-catalog n'annoncent pas de prix fixe
        m = re.search(r"price:\s*\$([0-9]+(?:\.[0-9]+)?)", outil.get("description", ""))
        if not m:
            echecs.append("%s : aucun prix annonce alors que le catalogue le facture $%g"
                          % (nom, prix[nom]))
            continue
        annonce = float(m.group(1))
        if abs(annonce - prix[nom]) > 1e-9:
            echecs.append("%s : annonce $%g, catalogue $%g"
                          % (nom, annonce, prix[nom]))
        else:
            verifies += 1
            print("OK      : %s annonce $%g (catalogue)" % (nom, prix[nom]))
    if verifies == 0 and not echecs:
        echecs.append("aucun outil de secours payant n'a pu etre verifie")

    if echecs:
        print("\nECHEC : le pont annonce autre chose que la verite :")
        for e in echecs:
            print("  - " + e)
        return 1
    print("\nOK : la liste de secours et la version disent la meme chose que le depot")
    return 0


if __name__ == "__main__":
    sys.exit(main())
