#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen-catalog-docs.py — source unique pour les docs de decouverte du depot catalogue.

Probleme resolu : llms.txt / llms-full.txt / compteurs du README etaient ecrits a la
main, donc ils derivaient a chaque nouveau service (201 annonces contre 220 reels,
aucune section Leisure ni Dev Tools). Ce script les REGENERE depuis les sources qui
ne mentent pas :

  - le catalogue servi   : https://api.xynaptic.io/   (services_count, prix, description)
  - la taxonomie domaine : https://xynaptic.io/docs   (18 domaines, 211 services)
    + https://xynaptic.io/trust                       (Audit & Security, 9 services)

et il aligne les compteurs qui portent le total dans README.md, docs/services/README.md,
llms.txt, llms-full.txt et package.json.

Modes
  (defaut)        regenere les fichiers dans le depot
  --check         n'ecrit rien, exit 1 si un fichier diverge de ce qui serait genere
  --offline       utilise les fichiers de /tmp au lieu du reseau

Ce qui n'est PAS touche : la prose redigee a la main (intro, quick start, notes).
Seules les zones balisees sont reecrites :

  llms.txt        : "## Services by domain" -> jusqu'a la section suivante
  llms-full.txt   : fichier entier (corps genere)

Un service present en prod mais absent des deux pages n'est pas perdu : il atterrit
dans une section "Newly deployed — not yet categorised", ce qui rend l'ecart visible
au lieu de le cacher.
"""
import json, os, re, sys, time, urllib.request, html

def _depot():
    """Le depot catalogue : variable d'env, sinon on remonte depuis le script jusqu'au
    package.json du paquet xynaptic-mcp, sinon le chemin de travail habituel.
    Ainsi le meme fichier marche depuis le workspace ET depuis npm run catalog:check."""
    env = os.environ.get("XYNAPTIC_CATALOG_DIR")
    if env and os.path.isdir(env):
        return env
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        pj = os.path.join(d, "package.json")
        if os.path.exists(pj):
            try:
                if "xynaptic" in json.load(open(pj, encoding="utf8")).get("name", ""):
                    return d
            except Exception:
                pass
        d = os.path.dirname(d)
    # 26/12 : le depot de travail vit dans ~/work/xynaptic-catalog sur le VPS.
    for cand in (os.path.expanduser("~/work/xynaptic-catalog"),
                 os.path.expanduser("~/xynaptic/CURRENT/xynaptic-catalog")):
        if os.path.isdir(cand):
            return cand
    return os.path.expanduser("~/work/xynaptic-catalog")


DEPOT = _depot()
CATALOGUE = "https://api.xynaptic.io/"
DOCS = "https://xynaptic.io/docs"
TRUST = "https://xynaptic.io/trust"
OFF_CAT = "/tmp/xynaptic-catalog.json"
OFF_DOC = "/tmp/xynaptic-docs.html"
OFF_TRUST = "/tmp/xynaptic-trust.html"

MODE_CHECK = "--check" in sys.argv
OFFLINE = "--offline" in sys.argv


def lire(url, cache):
    if OFFLINE:
        return open(cache, encoding="utf8", errors="replace").read()
    # cache-buster obligatoire : le site est servi en public, max-age=300, et sans ca
    # le generateur relit la version d'avant le deploiement (209 services au lieu de 220).
    sep = "&" if "?" in url else "?"
    url = f"{url}{sep}cb={int(time.time())}"
    req = urllib.request.Request(url, headers={"User-Agent": "xynaptic-docgen/1.1"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read().decode("utf8", "replace")


def _eps(bloc, cat):
    """[(service, prix)] d'une section, dans l'ordre de la page.

    Certaines fiches n'ont pas de <span class="ep-price"> : les gratuits (ticket-status,
    watch-status). On prend alors le prix du catalogue, a 0 s'il n'y en a pas. Une fiche
    sans prix n'est donc jamais perdue — c'est ce qui faisait dire "2 services absents".
    """
    paires = dict(re.findall(r'>([a-z0-9-]+)</a><span class="ep-price mono">\$([0-9.]+)', bloc))
    out = []
    for n in re.findall(r'class="ep-name"[^>]*>([a-z0-9-]+)</a>', bloc):
        if n in paires:
            out.append((n, paires[n]))
        else:
            s_ = cat.get(n) or {}
            p_ = s_.get("price_usd", 0)
            out.append((n, ("%g" % float(p_)) if p_ else "0"))
    return out


def taxonomie(page_docs, page_trust="", cat=None):
    """[(titre, [(service, prix)])] depuis /docs (+ la section Audit, desormais sur /docs)."""
    cat = cat or {}
    out = []
    for bloc in re.findall(r'<section id="dom-[^"]*" class="sec">(.*?)</section>', page_docs, re.S):
        m = re.search(r"<h2>(.*?)</h2>", bloc)
        if not m:
            continue
        titre = html.unescape(re.sub("<[^>]+>", "", m.group(1))).strip()
        out.append((titre, _eps(bloc, cat)))
    # Audit & Security vit sur /docs depuis le 13/11, et sur /trust sinon : on regarde
    # les deux pages, sans jamais dedoubler.
    for page in (page_docs, page_trust):
        if not page:
            continue
        for bloc in re.findall(r'<section id="trust-services".*?</section>', page, re.S):
            m = re.search(r"<h2>(.*?)</h2>", bloc)
            if not m:
                continue
            titre = html.unescape(re.sub("<[^>]+>", "", m.group(1))).strip()
            out.append((titre, _eps(bloc, cat)))
    return out


def taxonomie_depot(cat=None):
    """Repli quand /docs est une SPA (landing v18, 26/12) : la taxonomie vient des
    pages de reference du depot (docs/services/README.md + fichiers par domaine).
    L'ordre des domaines et l'appartenance des services restent ceux publies ;
    seuls les prix et descriptions sont relus dans le catalogue servi."""
    cat = cat or {}
    chemin = os.path.join(DEPOT, "docs", "services", "README.md")
    if not os.path.exists(chemin):
        return []
    txt = open(chemin, encoding="utf8").read()
    lignes = re.findall(r'^\| ([^|]+) \| \d+ \| \[`([^`]+)`\]', txt, re.M)
    out = []
    for titre, fichier in lignes:
        fp = os.path.join(DEPOT, "docs", "services", fichier)
        if not os.path.exists(fp):
            continue
        doc = open(fp, encoding="utf8").read()
        noms = re.findall(r'^## `?([a-z0-9-]+)`? \u2014 \$', doc, re.M)
        noms += re.findall(r'^\| `([a-z0-9-]+)` \| \$', doc, re.M)
        eps, vus = [], set()
        for n in noms:
            if n in vus:
                continue
            vus.add(n)
            s_ = cat.get(n) or {}
            p_ = s_.get("price_usd", 0)
            eps.append((n, ("%g" % float(p_)) if p_ else "0"))
        out.append((titre.strip(), eps))
    return out


def nom_propre(titre):
    n = re.sub(r"^[^\w]+", "", titre)                     # retire l'emoji
    n = re.sub(r"\s+—\s+[0-9]+ services?$", "", n)       # retire le compte du titre
    return n.strip()


def ancre(nom):
    return re.sub(r"[^a-z0-9]+", "-", nom.lower()).strip("-")


NOMS_RESEAUX = {"base": "Base (eip155:8453)", "polygon": "Polygon (eip155:137)",
               "arbitrum": "Arbitrum One (eip155:42161)", "solana": "Solana",
               "robinhood": "Robinhood Chain (eip155:4663)"}

# Routes dont le challenge x402 se demande en POST (les autres sont en GET).
METHODES_POST = {"ticket-buy", "ticket-status", "watch-status"}


def planchers_par_reseau(cat):
    """{reseau: minimum $} annonces par le catalogue servi (source = le 402)."""
    reseaux = ["base", "polygon", "arbitrum", "solana", "robinhood"]
    planchers = {}
    for r in reseaux:
        vals = [s.get("prices_by_network", {}).get(r) for s in cat.values()]
        vals = [v for v in vals if isinstance(v, (int, float)) and v > 0]
        planchers[r] = min(vals) if vals else None
    return planchers


def bloc_prix_reseau(cat):
    """Bloc markdown : les prix dependent du reseau depuis le 21/11 (plancher anti-gaz).
    Source de verite = le 402. Ce bloc evite qu'un agent croie a un prix unique."""
    reseaux = ["base", "polygon", "arbitrum", "solana", "robinhood"]
    planchers = planchers_par_reseau(cat)
    if not any(planchers.values()):
        return ""
    lignes = ["## Pricing by network", "",
              "Payment settles on the network the buyer chooses, and settlement gas is paid by us. "
              "Micro-priced services therefore carry a per-network floor; the exact amount is always "
              "in the 402 `accepts` array before you pay.", "",
              "| network | minimum per call |", "| - | - |"]
    noms = NOMS_RESEAUX
    for r in reseaux:
        if planchers[r]:
            lignes.append(f"| {noms[r]} | ${planchers[r]:g} |")
    lignes += ["", "Services priced above the floor are identical on every network.", ""]
    return "\n".join(lignes)


def section_llms_txt(catalogue, taxo):
    total = catalogue["services_count"]
    cat = {s["service"]: s for s in catalogue["services"]}
    lignes = [f"## Services by domain — overview ({total} total)", ""]
    vus = set()
    for titre, eps in taxo:
        if not eps:
            continue
        nom = nom_propre(titre)
        ex = ", ".join(f"{n} (${p})" for n, p in eps[:4])
        lignes += [f"### {nom} — {len(eps)} services",
                   f"Examples: {ex}",
                   f"Details: https://xynaptic.io/llms-full.txt#{ancre(nom)}",
                   ""]
        vus.update(n for n, _ in eps)
    orphelins = [s for s in cat if s not in vus]
    if orphelins:
        lignes += [f"### Newly deployed — not yet categorised — {len(orphelins)} services",
                   "Live and paid, but not yet placed in a domain on https://xynaptic.io/docs. "
                   "Discovery must never hide a working endpoint: this block existing means a "
                   "surface is behind the catalogue.", ""]
        for s in orphelins:
            lignes.append(f"- {s} (${cat[s]['price_usd']}) — {cat[s]['endpoint']}")
        lignes.append("")
    return "\n".join(lignes).rstrip() + "\n"


def fourchette_prix(catalogue):
    """(prix le moins cher, prix le plus cher) des services PAYANTS du catalogue.

    La fourchette etait ecrite en dur ("$0.001-$0.50") alors que le catalogue
    facture jusqu'a $12 (wallet-watch) : un agent qui dimensionne son budget
    sur l'entete sous-estimait le plafond x24. Source de verite = le catalogue.
    Les services gratuits (ticket-status a $0) ne fixent pas le plancher.
    """
    vals = [float(s["price_usd"]) for s in catalogue.get("services", [])
            if isinstance(s.get("price_usd"), (int, float)) and s["price_usd"] > 0]
    if not vals:
        return None
    return min(vals), max(vals)


def mention_prix(catalogue):
    """Phrase de l'entete llms-full.txt, derivee du catalogue servi."""
    fourchette = fourchette_prix(catalogue)
    if not fourchette:
        return "USDC via x402 (HTTP 402)."
    return "Prices $%g-$%g, USDC via x402 (HTTP 402)." % fourchette


def corps_llms_full(catalogue, taxo):
    total = catalogue["services_count"]
    cat = {s["service"]: s for s in catalogue["services"]}
    lignes = [f"> Complete reference for AI agents. {total} live services. "
              + mention_prix(catalogue) + " No API key. "
              "Payments settle on-chain. Verify at https://api.xynaptic.io/trust",
              "",
              "Generated from the live catalogue by scripts/xynaptic/gen-catalog-docs.py — "
              "do not edit by hand, run the generator.",
              "",
              bloc_prix_reseau(cat), "",
              "- Listings page (human): https://xynaptic.io/#listings — every directory that tested and listed us",
              "",
              "## Quick index", ""]
    vus = set()
    for titre, eps in taxo:
        if not eps:
            continue
        nom = nom_propre(titre)
        lignes.append(f"- [{nom}](#{ancre(nom)}) — {len(eps)} services")
        vus.update(n for n, _ in eps)
    orphelins = [s for s in cat if s not in vus]
    if orphelins:
        lignes.append(f"- [Newly deployed](#newly-deployed) — {len(orphelins)} services")
    lignes.append("")
    for titre, eps in taxo:
        if not eps:
            continue
        nom = nom_propre(titre)
        lignes += [f'<a id="{ancre(nom)}"></a>', f"## {nom} ({len(eps)})", ""]
        for n, p in eps:
            s = cat.get(n)
            if not s:
                lignes += [f"### {n} — ${p}", "",
                           "Live on a docs page but missing from the machine catalogue: "
                           "the two surfaces disagree, fix it before it costs a buyer.", ""]
                continue
            methode = "POST" if n in METHODES_POST else "GET"
            lignes += [f"### {n} — ${p}", "", s.get("description") or "(no description in the catalogue)", "",
                       "```", f"{methode} https://api.xynaptic.io{s['endpoint']}", "```", ""]
    if orphelins:
        lignes += ['<a id="newly-deployed"></a>', f"## Newly deployed ({len(orphelins)})", "",
                   "Live and paid, but not yet placed in a domain on the docs page.", ""]
        for s in orphelins:
            methode = "POST" if s in METHODES_POST else "GET"
            lignes += [f"### {s} — ${cat[s]['price_usd']}", "",
                       cat[s].get("description") or "(no description in the catalogue)", "",
                       "```", f"{methode} https://api.xynaptic.io{cat[s]['endpoint']}", "```", ""]
    return "\n".join(lignes).rstrip() + "\n"


def remplacer_fichier(chemin, nouveau, rapports):
    ancien = open(chemin, encoding="utf8").read() if os.path.exists(chemin) else ""
    if ancien == nouveau:
        rapports.append(("=", chemin))
        return False
    rapports.append(("~" if ancien else "+", chemin))
    if not MODE_CHECK:
        open(chemin, "w", encoding="utf8").write(nouveau)
    return True


def compter(chemin, motif, valeur, rapports):
    """Aligne un compteur porte par une phrase du depot (jamais une reecriture)."""
    chemin = os.path.join(DEPOT, chemin)
    s = open(chemin, encoding="utf8").read() if os.path.exists(chemin) else ""
    neuf, n = re.subn(motif, lambda m: m.group(1) + str(valeur) + m.group(3), s)
    if n == 0:
        rapports.append(("?", f"{chemin} — motif de compteur absent ({motif})"))
        return False
    if neuf == s:
        rapports.append(("=", f"{chemin} (compteur {valeur} deja juste)"))
        return False
    rapports.append(("~", f"{chemin} (compteur -> {valeur}, {n} endroit(s))"))
    if not MODE_CHECK:
        open(chemin, "w", encoding="utf8").write(neuf)
    return True


def compter_domaines(taxo, rapports):
    """Aligne les compteurs par domaine des deux tables (README + docs/services).
    Sans cela, llms-full regenerait 14 services Industry mais la table disait encore 11."""
    total_change = False
    for rel in ("README.md", os.path.join("docs", "services", "README.md")):
        chemin = os.path.join(DEPOT, rel)
        if not os.path.exists(chemin):
            continue
        s = open(chemin, encoding="utf8").read()
        neuf = s
        for titre, eps in taxo:
            nom = nom_propre(titre)
            motif = re.compile(r'^(\|[^\n|]*?' + re.escape(nom) + r' \| )(\d+)( \|)', re.M)
            neuf = motif.sub(lambda m, n=len(eps): m.group(1) + str(n) + m.group(3), neuf)
        if neuf != s:
            rapports.append(("~", f"{rel} (compteurs par domaine)"))
            if not MODE_CHECK:
                open(chemin, "w", encoding="utf8").write(neuf)
            total_change = True
    return total_change


def main():
    catalogue = json.loads(lire(CATALOGUE, OFF_CAT))
    cat_par_nom = {s["service"]: s for s in catalogue["services"]}
    taxo = taxonomie(lire(DOCS, OFF_DOC), lire(TRUST, OFF_TRUST), cat=cat_par_nom)
    if not taxo:
        taxo = taxonomie_depot(cat_par_nom)
    if not taxo:
        print("ERREUR : aucun domaine lu sur /docs — rien n'est ecrit.", file=sys.stderr)
        return 2
    total = catalogue["services_count"]
    couverts = sum(len(e) for _, e in taxo)
    print(f"catalogue {total} services | pages {len(taxo)} domaines, {couverts} services")
    if couverts > total:
        print(f"ERREUR : les pages listent {couverts} services pour {total} au catalogue "
              "(une page annonce un service qui n'existe pas).", file=sys.stderr)
        return 2
    if couverts < total:
        print(f"ATTENTION : {total - couverts} service(s) du catalogue absents des pages "
              "— ils iront dans la section \"Newly deployed\".")

    rapports = []
    change = False

    p = os.path.join(DEPOT, "llms.txt")
    s = open(p, encoding="utf8").read()
    bloc = section_llms_txt(catalogue, taxo)
    m = re.search(r"^## Services by domain.*?(?=^## )", s, re.S | re.M)
    if not m:
        print("ERREUR : zone '## Services by domain' introuvable dans llms.txt", file=sys.stderr)
        return 2
    # 21/11 : bloc « Pricing by network » insere UNE seule fois, après coup, dans chaque fichier.
    bloc_prix = bloc_prix_reseau({x["service"]: x for x in catalogue["services"]})
    texte_llms = s[:m.start()] + bloc + s[m.end():]
    # 21/11 : le bloc « Pricing by network » de llms.txt vit HORS de la zone regeneree
    # (section « Payments », ecrite a la main). On n'y insere rien : l'inserer dans la zone
    # remplacee produisait des doublons ou tronquait les sections de domaine.
    # 07/12 : les lignes de planchers de cette section manuelle (resume + table) sont quand
    # meme rafraichies depuis le catalogue servi. Sinon llms.txt annonce $0.01 quand le 402
    # preleve $0.02 depuis le plancher unique du 04/12 — vu en prod : zone regeneree alignee,
    # entete manuelle toujours a l'ancien plancher.
    cat_all = {x["service"]: x for x in catalogue["services"]}
    planchers = planchers_par_reseau(cat_all)
    if any(planchers.values()):
        morceaux = []
        noms_courts = {"base": "Base", "polygon": "Polygon", "arbitrum": "Arbitrum One",
                       "solana": "Solana", "robinhood": "Robinhood Chain"}
        for r in ("base", "polygon", "arbitrum", "solana", "robinhood"):
            if planchers.get(r):
                morceaux.append(noms_courts[r] + ": minimum $" + str(planchers[r]))
        sommaire = "  - " + " · ".join(morceaux)
        av = texte_llms
        texte_llms = re.sub(r"(?m)^  - Base: minimum .*$",
                            sommaire, texte_llms, count=1)
        for r in ("base", "polygon", "arbitrum", "solana", "robinhood"):
            if not planchers.get(r):
                continue
            texte_llms = re.sub(
                r"(?m)^\| " + re.escape(NOMS_RESEAUX[r]) + r" \| \$[0-9.]+ \|$",
                lambda m, r=r: "| " + NOMS_RESEAUX[r] + " | $" + str(planchers[r]) + " |",
                texte_llms, count=1)
        if texte_llms != av:
            rapports.append(("~", "llms.txt (planchers de la section Payments)"))
            change = True
    change |= remplacer_fichier(p, texte_llms, rapports)

    p = os.path.join(DEPOT, "llms-full.txt")
    texte_full = corps_llms_full(catalogue, taxo)
    # corps_llms_full() porte deja le bloc une seule fois (insere en tete de fonction).
    change |= remplacer_fichier(p, texte_full, rapports)

    change |= compter("README.md", r"(\*\*)([0-9]+)( pay-per-request data & AI APIs)", total, rapports)
    # 28/12 : la phrase "reference par domaine" du README decrit les PAGES (docs/services/),
    # pas le catalogue total -- les services "Newly deployed" n'y ont pas encore de fiche.
    # Elle doit porter couverts : ni survendre (total) ni sous-vendre (compteur oublie).
    change |= compter("README.md", r"(\[docs/services/\]\(docs/services/README\.md\)\*\* — \*\*)([0-9]+)( services, [0-9]+ domains\*\*)", couverts, rapports)
    change |= compter("docs/services/README.md", r"(\*\*)([0-9]+)( services across [0-9]+ domains\*\*)", total, rapports)
    change |= compter("package.json", r'("description": "Xynaptic MCP — )([0-9]+)( pay-per-request)', total, rapports)
    change |= compter("index.js", r"(access any of the )([0-9]+)( Xynaptic services)", total, rapports)
    change |= compter("index.js", r"(from a )([0-9]+)(-service x402/USDC catalog)", total, rapports)
    change |= compter_domaines(taxo, rapports)

    for tag, f in rapports:
        print(f"  {tag} {f}")
    if MODE_CHECK:
        if change:
            print("DIVERGENCE : le depot est en retard sur le catalogue (relancer sans --check).")
            return 1
        print("OK : depot aligne sur le catalogue live.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
