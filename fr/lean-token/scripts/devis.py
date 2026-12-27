#!/usr/bin/env python3
"""devis.py : le devis d'une tâche avant de la lancer, temps, tokens et qualité, d'après les tâches déjà finies.

  devis.py CARNET.jsonl --duree 40 [--tokens 2] [--genre porte] [--takt 3] [--prix 4] [--json]     avant de commencer
  devis.py CARNET.jsonl --bilan [--json]                                               les devis passés étaient-ils justes ?
  devis.py CARNET.jsonl --projet [--prix 4] [--kwh 0.2] [--json]                       ce que le projet a pris : temps, tokens, argent, énergie

CARNET.jsonl : une tâche par ligne, {"nom", "debut": "2026-12-27 05:07", "fin": "2026-12-27 06:40", "idee": 60}.
En option : "genre", "devis": [au mieux, probable, au pire] en minutes, "idee_tokens" et "tokens" en millions,
"refus" (combien de fois le contrôle l'a refusée avant livraison), "abandon": "raison", "reprise_de": "nom A" si elle répare la tâche A.
« idee » est la première estimation, AVANT correction, en minutes. Elle ne se retouche jamais après coup.
Coefficient = réel ÷ première idée. Devis probable = première idée × coefficient du milieu (la médiane, 20 dernières tâches).
Fourchette : du plus petit au plus grand coefficient ; à partir de 10 tâches, on écarte le dixième de chaque bout ; sous 3, aucune.
Confiance : faible sous 5 tâches, ou si le pire dépasse quatre fois le mieux ; moyenne sous 20 ; bonne au-delà. Moins de 5 tâches du même genre : toutes servent, et c'est dit.
Qualité : tâches bonnes du premier coup ÷ tâches dont on connaît le résultat. Bonne = zéro refus, ni abandonnée, ni reprise ensuite.
C'est une habitude passée, pas une garantie : elle ne dit rien de la tâche à venir si celle-ci est d'un autre genre.
Argent : --prix = prix officiel d'un million de tokens LUS par le modèle. Coût = millions pondérés x ce prix, car relire, mettre en
cache et écrire sont déjà comptés à leur poids. C'est le prix à l'usage : avec un abonnement, c'est un équivalent, pas la facture.
Énergie : « wh » = watts MOYENS mesurés x heures. Jamais la puissance écrite sur l'alimentation : elle dit le maximum, pas la dépense.
En ligne, le fournisseur ne la donne pas : la laisser vide. --kwh = prix d'un kilowattheure. Tokens et énergie restent deux lignes.
Limites : une pause pendant la tâche compte dans le réel. Un travail d'un genre nouveau n'a pas de passé : le devis ne vaut rien.
Projet entier : --duree = la somme des idées du chemin critique, pas de toutes les tâches si certaines se font en parallèle.
--transcriptions DOSSIER (répétable) : remplit « tokens » tout seul depuis les transcriptions de Claude Code, sans toucher au carnet.
atelier/une-tache.py écrit ce carnet tout seul : début, fin, idée, refus. « prix » sur une ligne : le modèle de cette tâche coûte autre chose.
Lecture seule. Code 0 ; 1 si le coût probable dépasse le takt ; 2 si les données ne permettent pas de répondre."""
import argparse, json, statistics as st, sys
from datetime import datetime


def stop(m): print("IMPOSSIBLE :", m, file=sys.stderr); sys.exit(2)


def positif(x):
    v = float(x)
    if not 0 < v < 1e9: raise argparse.ArgumentTypeError("un nombre plus grand que zéro")
    return v


def controle(d, n):
    """Une ligne fausse arrête tout, avec son numéro : un devis bâti sur une donnée abîmée serait pire que pas de devis."""
    def nombre(x, zero=False): return isinstance(x, (int, float)) and not isinstance(x, bool) and (0 <= x if zero else 0 < x) and x < 1e9
    if not isinstance(d, dict) or not d.get("nom"): stop(f"ligne {n} : il faut au moins un « nom »")
    for k in ("idee", "idee_tokens", "prix"):
        if d.get(k) is not None and not nombre(d[k]): stop(f"ligne {n} : « {k} » doit être un nombre plus grand que zéro")
    for k in ("tokens", "wh", "refus"):
        if d.get(k) is not None and not nombre(d[k], True): stop(f"ligne {n} : « {k} » doit être un nombre, zéro ou plus")
    v = d.get("devis")
    if v is not None and not (isinstance(v, list) and len(v) == 3 and all(nombre(x) for x in v) and v[0] <= v[1] <= v[2]): stop(f"ligne {n} : « devis » = [au mieux, probable, au pire], dans cet ordre")
    if d.get("fin"):
        if not d.get("debut"): stop(f"ligne {n} : une fin sans « debut »")
        d["d"], d["f"] = (datetime.fromisoformat(d[k]).astimezone().timestamp() / 60 for k in ("debut", "fin"))
        if d["f"] < d["d"]: stop(f"ligne {n} : la fin est avant le début")
    return d


def reunion(I):
    """Minutes couvertes par des intervalles, sans compter deux fois ce qui se recouvre."""
    t, bout = 0, float("-inf")
    for a, b in sorted(I): t += max(0, b - max(a, bout)); bout = max(bout, b)
    return t


def carnet(f):
    """Rend les tâches finies, puis toutes les lignes (la qualité compte aussi les abandons)."""
    tout = []
    try:
        for n, l in enumerate(open(f, encoding="utf-8"), 1):
            if l.strip(): tout.append(controle(json.loads(l), n))
    except (OSError, ValueError, TypeError, OverflowError) as e: stop(f"{f} illisible ({type(e).__name__} : {e})")
    noms = [d["nom"] for d in tout]
    if len(set(noms)) < len(noms): stop("deux tâches portent le même nom : " + str(next(x for x in noms if noms.count(x) > 1)))
    F = [d for d in tout if d.get("fin")]
    for i, d in enumerate(F):   # une urgence ouverte pendant une tâche prend son temps à elle : la tâche en pause ne le paie pas
        d["reel"] = d["f"] - d["d"] - reunion([(max(d["d"], x["d"]), min(d["f"], x["f"])) for j, x in enumerate(F) if j != i and (x["d"], -x["f"], j) > (d["d"], -d["f"], i) and x["d"] < d["f"]])
    return sorted((d for d in F if not d.get("abandon")), key=lambda d: d["f"]), tout


def mesure_tokens(tout, sources):
    """Remplit « tokens » là où il manque, d'après les transcriptions ; même calcul et même partage que cout-par-tache.py."""
    import importlib.util, os
    s = importlib.util.spec_from_file_location("cpt", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cout-par-tache.py")); c = importlib.util.module_from_spec(s); s.loader.exec_module(c)
    for x in sources:
        if not os.path.exists(x): stop(f"{x} n'existe pas")
    F = [d for d in tout if d.get("fin")]; vides = [d for d in F if d.get("tokens") is None]
    if not vides: return
    for t, total, _ in c.reponses(sources, min(d["d"] for d in F) * 60):
        ici = [d for d in F if d["d"] <= t / 60 < d["f"] + 1]
        if ici:
            x = max(ici, key=lambda d: d["d"])
            if any(x is v for v in vides): x["tokens"] = x.get("tokens") or 0; x["tokens"] += total


def qualite(tout, genre):
    """[bonnes du premier coup, tâches au résultat connu] sur les 20 dernières ; None si rien n'est noté."""
    reprises = {d["reprise_de"] for d in tout if d.get("reprise_de")}
    def juge(L): return [d.get("refus") == 0 and not d.get("abandon") and d.get("nom") not in reprises for d in L if not d.get("reprise_de") and (d.get("refus") is not None or d.get("abandon") or d.get("nom") in reprises)][-20:]
    J = juge([d for d in tout if d.get("genre") == genre]) if genre else []
    if len(J) < 5: J = juge(tout)
    return [sum(J), len(J)] if J else None


def coefficients(T, idee, reel, genre):
    """Les 20 derniers réel ÷ idée ; dit si le genre demandé a suffi."""
    def k(L): return [d[reel] / d[idee] for d in L if (d.get(idee) or 0) > 0 and (d.get(reel) or 0) > 0][-20:]
    du_genre = k([d for d in T if d.get("genre") == genre]) if genre else []
    return (du_genre, True) if len(du_genre) >= 5 else (k(T), not genre)


def devis(idee, K):
    bas, haut = min(K), max(K)
    if len(K) >= 10: q = st.quantiles(K, n=10, method="inclusive"); bas, haut = q[0], q[-1]
    return [round(idee * x, 2) for x in (bas, st.median(K), haut)]


def duree(m):
    m = round(m); return f"{m} min" if m < 60 else f"{m // 60} h {m % 60:02d}"


def large(b, h): return b <= 0 or h / b > 4        # seuil choisi, pas mesuré : du simple au quadruple, un devis n'aide plus à décider


def bilan(T):
    """Part des tâches finies dans la fourchette, et écart au devis probable : première moitié contre seconde."""
    D = [d for d in T if d.get("devis")]
    if not D: stop("aucune tâche finie n'a de « devis »")
    E = [abs(d["reel"] - d["devis"][1]) / d["devis"][1] for d in D]; n = len(D); m = n // 2
    r = {"taches": n, "dans_la_fourchette": sum(d["devis"][0] <= d["reel"] <= d["devis"][2] for d in D), "ecart_median": round(st.median(E), 3), "trop_larges": sum(large(d["devis"][0], d["devis"][2]) for d in D)}
    if n >= 10: r["avant"], r["apres"] = round(st.median(E[:m]), 3), round(st.median(E[-m:]), 3)
    return r


def projet(tout, prix, kwh):
    """Total des tâches finies ou abandonnées. Une donnée absente n'est jamais comptée comme zéro : on dit sur combien de tâches elle porte."""
    D = [d for d in tout if d.get("fin")]
    if not D: stop("aucune tâche finie")
    def somme(k): V = [d[k] for d in D if d.get(k) is not None]; return [round(sum(V), 3), len(V)] if V else None
    r = {"taches": len(D), "abandons": sum(bool(d.get("abandon")) for d in D), "premier_coup": qualite(tout, None), "tokens": somme("tokens"), "wh": somme("wh"),
         "minutes": round(reunion([(d["d"], d["f"]) for d in D]))}
    A = [d["tokens"] * (d.get("prix") or prix) for d in D if d.get("tokens") is not None and (d.get("prix") or prix)]
    if A: r["argent"], r["argent_taches"] = round(sum(A), 2), len(A)
    if kwh and r["wh"]: r["electricite"] = round(r["wh"][0] / 1000 * kwh, 4)
    return r


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("carnet"); a.add_argument("--duree", type=positif); a.add_argument("--tokens", type=positif); a.add_argument("--takt", type=positif); a.add_argument("--prix", type=positif)
    a.add_argument("--genre"); a.add_argument("--transcriptions", action="append", default=[]); a.add_argument("--bilan", action="store_true"); a.add_argument("--projet", action="store_true"); a.add_argument("--kwh", type=positif); a.add_argument("--json", action="store_true"); o = a.parse_args()
    if o.bilan + o.projet + bool(o.duree) != 1: stop("donner --duree (avant une tâche), --bilan ou --projet (après)")
    if o.takt and not o.tokens: stop("--takt se compare à un coût : donner aussi --tokens")
    if o.prix and not o.tokens and not o.projet: stop("--prix transforme des tokens en argent : donner aussi --tokens")
    T, tout = carnet(o.carnet)
    if o.transcriptions: mesure_tokens(tout, o.transcriptions)
    if o.projet:
        r = projet(tout, o.prix, o.kwh); n = r["taches"]
        if o.json: print(json.dumps(r)); return 0
        def sur(x): return "" if x[1] == n else f" (connu pour {x[1]} tâches sur {n})"
        print(f"Tâches : {n}" + (f", dont {r['abandons']} abandonnée(s)" if r["abandons"] else "")); print(f"Temps : {duree(r['minutes'])}")
        print(f"Tokens : {r['tokens'][0]:.2f} M pondérés{sur(r['tokens'])}" if r["tokens"] else "Tokens : pas mesurés")
        if "argent" in r: print(f"Argent : {r['argent']:.2f}, équivalent au prix à l'usage{sur([0, r['argent_taches']])}")
        print(f"Énergie : {r['wh'][0]:g} Wh{sur(r['wh'])}" + (f", soit {r['electricite']:.2f} d'électricité" if "electricite" in r else "") if r["wh"] else "Énergie : pas mesurée")
        q = r["premier_coup"]; print(f"Qualité : {q[0]} sur {q[1]} du premier coup" if q else "Qualité : pas notée"); return 0
    if o.bilan:
        r = bilan(T)
        if o.json: print(json.dumps(r)); return 0
        if r["trop_larges"]: print(f"ATTENTION : {r['trop_larges']} fourchette(s) trop large(s) pour aider à décider, y tomber ne prouve rien")
        print(f"{r['dans_la_fourchette']} tâches sur {r['taches']} finies dans la fourchette annoncée ; écart habituel {r['ecart_median']:.0%}")
        print(f"Première moitié {r['avant']:.0%}, seconde moitié {r['apres']:.0%}" if "avant" in r else "Moins de 10 devis : trop tôt pour dire si la prévision s'améliore")
        return 0
    K, bon_genre = coefficients(T, "idee", "reel", o.genre)
    if not K: stop("aucune tâche finie avec sa première « idee » : pas de passé, pas de devis. Noter l'idée, faire la tâche, recommencer")
    n = len(K); b, _, h = devis(1, K); disperse = n >= 3 and large(b, h); r = {"taches": n, "coefficient": round(st.median(K), 2), "minutes": devis(o.duree, K), "confiance": "faible" if n < 5 or disperse else "moyenne" if n < 20 else "bonne", "genre_suffisant": bon_genre, "premier_coup": qualite(tout, o.genre)}
    if o.tokens:
        C = coefficients(T, "idee_tokens", "tokens", o.genre)[0]
        if not C: stop("aucune tâche finie avec « idee_tokens » et « tokens »")
        r["tokens"] = devis(o.tokens, C); r["taches_tokens"] = len(C)
        if o.prix: r["argent"] = [round(x * o.prix, 2) for x in r["tokens"]]
        if o.takt: r["sous_le_takt"] = r["tokens"][1] <= o.takt
    if disperse: r["disperse"] = True
    trop = r.get("sous_le_takt") is False
    if o.json: print(json.dumps(r)); return int(trop)
    b, p, h = r["minutes"]
    print(f"Temps : environ {duree(p)}" + (f", entre {duree(b)} et {duree(h)}" if n >= 3 else " ; moins de 3 tâches, donc pas de fourchette"))
    if o.tokens: print("Coût : environ {1:.2f} M de tokens, entre {0:.2f} et {2:.2f}".format(*r["tokens"]) + ("" if not o.takt else f" ; {'AU-DESSUS' if trop else 'sous'} le takt de {o.takt:g} M"))
    if o.prix: print("Argent : environ {1:.2f}, entre {0:.2f} et {2:.2f}, dans la monnaie du prix donné (équivalent au prix à l'usage)".format(*r["argent"]))
    q = r["premier_coup"]; print(f"Qualité : {q[0]} tâche{'s' * (q[0] > 1)} sur {q[1]} bonne{'s' * (q[0] > 1)} du premier coup ({q[0] / q[1]:.0%})" if q else "Qualité : inconnue, aucun « refus » noté dans le carnet")
    print(f"D'après {n} tâche{'s' * (n > 1)} finie{'s' * (n > 1)}, coefficient {r['coefficient']:.2f} ; confiance {r['confiance']}" + ("" if bon_genre else f" ; moins de 5 tâches du genre « {o.genre} », toutes ont servi"))
    if disperse: print("Ces tâches se ressemblent trop peu : découper plus petit, ou donner un --genre")
    return int(trop)


if __name__ == "__main__": sys.exit(main())
