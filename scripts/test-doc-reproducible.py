#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test-doc-reproducible.py — preuve que les docs generes sont reproductibles.

1. gen-catalog-docs.py --check doit etre VERT : llms.txt / llms-full.txt =
   sortie du generateur, aucune edition a la main tolerée.
2. Test negatif : si llms-full.txt est retampe (ligne Robinhood retiree),
   --check doit echouer.

Usage : python3 scripts/test-doc-reproducible.py
"""
import shutil, subprocess, sys, tempfile, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "scripts", "gen-catalog-docs.py")
FULL = os.path.join(ROOT, "llms-full.txt")


def check():
    return subprocess.run([sys.executable, GEN, "--check"],
                          cwd=ROOT, capture_output=True, text=True).returncode


def main():
    # 1. Docs reproductibles : check vert sur l'arbre tel quel.
    if check() != 0:
        print("ECHEC : catalog:check est ROUGE, llms-full.txt diverge du generateur")
        return 1
    print("OK     : catalog:check vert — docs = generateur (tagline soften + Robinhood inclus)")

    # 2. Negatif : retamper llms-full.txt (retirer la ligne Robinhood) doit rendre le check rouge.
    bak = tempfile.mktemp(suffix=".bak")
    shutil.copyfile(FULL, bak)
    try:
        with open(FULL, encoding="utf-8") as f:
            lignes = f.readlines()
        with open(FULL, "w", encoding="utf-8") as f:
            f.writelines(l for l in lignes if "Robinhood Chain (eip155:4663)" not in l)
        if check() == 0:
            print("ECHEC : un llms-full.txt retampe passe encore le check")
            return 1
        print("OK     : un llms-full.txt retampe (Robinhood retire) fait echouer le check")
    finally:
        shutil.move(bak, FULL)

    if check() != 0:
        print("ECHEC : l'arbre n'est pas revenu a l'etat initial")
        return 1
    print("OK     : arbre restaure, check vert")
    return 0


if __name__ == "__main__":
    sys.exit(main())
