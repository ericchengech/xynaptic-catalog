#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test-prix-sync.py — preuve que les prix publies ne peuvent plus diverger du 402.

Constat du 07/12 : le plancher unique 0,02 $ (04/12) etait passe dans le 402 et
dans le catalogue servi, mais l'entete manuelle de llms.txt (section Payments)
annoncait encore "Base: minimum $0.01 / Solana $0.01 / Robinhood $0.01" et des
exemples a $0.01/$0.015. Un agent lisant la doc payait deux fois le prix annonce.

1. gen-catalog-docs.py --check doit etre VERT (l'entete et la zone regeneree
   sont alignees sur le catalogue servi, donc sur le 402).
2. Negatif : retamper le plancher de llms.txt ($0.02 -> $0.01) doit rendre le
   check ROUGE (c'est la regression du 04/12, desormais detectee).
3. check-402-sync.py doit etre VERT sur des fixtures catalogue/402 alignees.
4. Negatif : un catalogue qui annonce moins que le 402 doit etre signale.

Usage : python3 scripts/test-prix-sync.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "scripts", "gen-catalog-docs.py")
SYNC = os.path.join(ROOT, "scripts", "check-402-sync.py")
LLMS = os.path.join(ROOT, "llms.txt")


def run(*args):
    return subprocess.run([sys.executable, *args], cwd=ROOT,
                          capture_output=True, text=True)


def check_gen():
    return run(GEN, "--check").returncode


def main():
    ok = True

    # 1. Arbre aligne : check vert.
    if check_gen() != 0:
        print("ECHEC : catalog:check ROUGE — docs ou planchers divergent du catalogue servi")
        ok = False
    else:
        print("OK     : catalog:check vert — llms.txt (planchers compris) = generateur")

    # 2. Negatif : retamper un plancher de llms.txt doit rendre le check rouge.
    bak = tempfile.mktemp(suffix=".bak")
    shutil.copyfile(LLMS, bak)
    try:
        with open(LLMS, encoding="utf-8") as f:
            s = f.read()
        s2 = s.replace("| Base (eip155:8453) | $0.02 |", "| Base (eip155:8453) | $0.01 |", 1)
        assert s2 != s, "ligne plancher Base introuvable dans llms.txt"
        with open(LLMS, "w", encoding="utf-8") as f:
            f.write(s2)
        if check_gen() == 0:
            print("ECHEC : plancher retampe a $0.01 NON detecte par --check")
            ok = False
        else:
            print("OK     : plancher retampe a $0.01 -> catalog:check ROUGE (regression 04/12 detectee)")
    finally:
        shutil.copyfile(bak, LLMS)
        os.unlink(bak)

    # 3-4. check-402-sync sur fixtures (aucun reseau requis en test).
    cat_d = tempfile.mktemp(suffix=".json")
    q402 = tempfile.mktemp(suffix=".json")
    with open(q402, "w", encoding="utf-8") as f:
        json.dump({"accepts": [
            {"network": "base", "amount": "20000"},
            {"network": "eip155:137", "amount": "20000"},
            {"network": "eip155:42161", "amount": "20000"},
            {"network": "solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp", "amount": "20000"},
            {"network": "eip155:4663", "amount": "20000"},
        ]}, f)
    services = [{"service": "crypto-brief", "prices_by_network": {
        "base": 0.02, "polygon": 0.02, "arbitrum": 0.02, "solana": 0.02, "robinhood": 0.02}}]

    with open(cat_d, "w", encoding="utf-8") as f:
        json.dump({"services": services}, f)
    if run(SYNC, "--catalogue", cat_d, "--quarante-deux", q402).returncode != 0:
        print("ECHEC : fixtures alignees (0,02 partout) signalent a tort une divergence")
        ok = False
    else:
        print("OK     : fixtures alignees (0,02 $ partout) -> check-402-sync vert")

    services[0]["prices_by_network"]["base"] = 0.01  # le catalogue ment : moins cher que le 402
    with open(cat_d, "w", encoding="utf-8") as f:
        json.dump({"services": services}, f)
    r = run(SYNC, "--catalogue", cat_d, "--quarante-deux", q402)
    if r.returncode != 1 or "DIVERGENCE base" not in r.stdout:
        print("ECHEC : catalogue a $0.01 alors que le 402 prend $0.02 non signale")
        ok = False
    else:
        print("OK     : catalogue a $0.01 vs 402 a $0.02 -> DIVERGENCE signalee")

    print("RESULTAT :", "VERT" if ok else "ROUGE")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
