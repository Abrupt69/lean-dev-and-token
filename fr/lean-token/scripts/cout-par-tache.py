#!/usr/bin/env python3
"""cout-par-tache.py : combien coûte une tâche finie et restée bonne, reprises comprises (transcriptions Claude Code).

  cout-par-tache.py TACHES.jsonl DOSSIER_DE_TRANSCRIPTIONS... [--reprise "nom B=nom A"]... [--json]

TACHES.jsonl : une tâche par ligne, {"nom", "debut": "2026-12-27 03:45", "fin": "...", "abandon": "raison" si jetée,
"reprise_de": "nom A" si elle répare la tâche A}. --reprise dit la même chose sans toucher au fichier.
Coût en millions d'unités pondérées : lu sans cache 1, mis en cache 1,25 ou 2, relu 0,025 à 0,1 selon le modèle, écrit 5 (tarif public).
Coût réel = tout le coût des tâches (essais, reprises et abandons compris) ÷ tâches finies sans reprise ensuite.
Taux de rebut = coût des tâches abandonnées et des reprises ÷ coût de toutes les tâches.
Bon du premier coup = tâches ni abandonnées, ni reprises ensuite ÷ tâches demandées (une reprise n'est pas une demande).
Limites : une réponse va à la tâche ouverte à cette minute (la dernière ouverte s'il y en a deux). Un travail étranger fait en
même temps est donc compté dedans : ne donner que le dossier du projet. Une autre machine a ses propres transcriptions.
Lecture seule. Code 0, ou 2 si les données ne permettent pas de répondre."""
import argparse, glob, json, os, sys
from datetime import datetime, timedelta

def prix(m):
    """[lu sans cache, mis en cache, relu, écrit] x tarif public, en « tokens lus » (grille Anthropic, 27/12/2026).
    Mis en cache : 1,25 pour 5 min, 2 pour 1 h. Relu : 0,025 à 0,1 selon le modèle ; modèle inconnu : 0,1. À revoir si la grille change."""
    u = m["usage"]; x = str(m.get("model") or ""); w = u.get("cache_creation_input_tokens") or 0; h = min(w, (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0)
    r = .025 if any(k in x for k in ("fable-5-1", "fable-5-2", "mythos-5-1", "mythos-5-2")) else .05 if any(k in x for k in ("opus-5-5", "opus-5-6", "sonnet-5-5", "sonnet-5-6")) else .1
    return [u.get("input_tokens") or 0, 1.25 * (w - h) + 2 * h, r * (u.get("cache_read_input_tokens") or 0), 5 * (u.get("output_tokens") or 0)]


def reponses(sources, depuis):
    """Une réponse est écrite sur plusieurs lignes au même numéro : on garde le plus grand compte de chacune."""
    vues = {}
    for s in sources:
        for f in ([s] if os.path.isfile(s) else glob.glob(os.path.join(s, "**", "*.jsonl"), recursive=True)):
            try:
                if os.path.getmtime(f) < depuis: continue
                lignes = open(f, encoding="utf-8", errors="ignore")
            except OSError: continue                     # journal effacé ou déplacé pendant la lecture
            for l in lignes:
                if '"usage"' not in l: continue
                try:
                    d = json.loads(l); m = d["message"]
                    t = datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp()
                    n = m.get("id") or d.get("uuid") or (f, t); c = prix(m)
                except (ValueError, KeyError, TypeError, AttributeError): continue
                if n in vues: t0, a = vues[n]; vues[n] = (min(t, t0), [max(x, y) for x, y in zip(a, c)])
                else: vues[n] = (t, c)
    return [(t, sum(c) / 1e6, c[3] / 1e6) for t, c in vues.values()]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("taches"); a.add_argument("sources", nargs="+"); a.add_argument("--reprise", action="append", default=[]); a.add_argument("--json", action="store_true")
    o = a.parse_args(); T = []
    def stop(m): print("IMPOSSIBLE :", m, file=sys.stderr); sys.exit(2)
    for s in o.sources:
        if not os.path.exists(s): stop(f"{s} n'existe pas")
    try:
        for l in open(o.taches, encoding="utf-8"):
            if not l.strip(): continue
            d = json.loads(l); d["d"] = datetime.fromisoformat(d["debut"]).timestamp()
            d["f"] = (datetime.fromisoformat(d["fin"]) + timedelta(minutes=1)).timestamp(); d["c"] = d["e"] = 0.; T.append(d)
    except (OSError, ValueError, KeyError) as e: stop(f"{o.taches} illisible ({type(e).__name__} : {e})")
    if not T: stop("aucune tâche finie")
    noms = {t["nom"] for t in T}
    if len(noms) < len(T): stop("deux tâches portent le même nom")
    for r in o.reprise:
        b, _, av = r.partition("=")
        if b not in noms: stop(f"--reprise : tâche inconnue « {b} »")
        next(t for t in T if t["nom"] == b)["reprise_de"] = av
    for t in T:
        if t.get("reprise_de") and (t["reprise_de"] not in noms or t["reprise_de"] == t["nom"]): stop(f"reprise d'une tâche inconnue : « {t['reprise_de']} »")
    debut, fin = min(t["d"] for t in T), max(t["f"] for t in T); hors = 0.
    for q, c, e in reponses(o.sources, debut):
        if not debut <= q < fin: continue
        ici = [t for t in T if t["d"] <= q < t["f"]]
        if ici: t = max(ici, key=lambda t: t["d"]); t["c"] += c; t["e"] += e
        else: hors += c
    total = sum(t["c"] for t in T)
    if not total: stop("aucun token trouvé pendant ces tâches (mauvais dossier, ou autre machine ?)")
    reprises = {t["reprise_de"] for t in T if t.get("reprise_de")}
    # une tâche reprise n'est pas restée bonne ; sa réparation, si elle tient, compte pour une
    bonnes = [t["nom"] for t in T if not t.get("abandon") and t["nom"] not in reprises]
    rebut = sum(t["c"] for t in T if t.get("abandon") or t.get("reprise_de")) / total; demandes = [t for t in T if not t.get("reprise_de")]
    premier = sum(1 for t in demandes if t["nom"] in bonnes) / len(demandes) if demandes else 0
    r = dict(taux_rebut=round(rebut, 3), premier_coup=round(premier, 3), total=round(total, 2), taches=len(T), restees_bonnes=len(bonnes), reprises=sum(1 for t in T if t.get("reprise_de")), abandons=sum(1 for t in T if t.get("abandon")),
             cout_reel=round(total / len(bonnes), 2) if bonnes else None, part_ecrite=round(sum(t["e"] for t in T) / total, 3), entre_les_taches=round(hors, 2))
    if o.json: print(json.dumps(r, ensure_ascii=False)); return
    for t in T: print(f"{t['c']:9.2f} M  {t['nom']}" + (f"  (abandonnée)" if t.get("abandon") else "") + (f"  (reprend « {t['reprise_de']} »)" if t.get("reprise_de") else "") + ("  (à reprendre)" if t["nom"] in reprises else ""))
    print(f"\nTâches : {r['taches']}, restées bonnes : {r['restees_bonnes']}, reprises : {r['reprises']}, abandons : {r['abandons']}")
    print(f"COÛT RÉEL : {r['cout_reel']} M par tâche restée bonne" if bonnes else "COÛT RÉEL : aucune tâche n'est restée bonne")
    print(f"TAUX DE REBUT : {rebut:.1%} du coût. Bon du premier coup : {premier:.0%} de {len(demandes)} tâche(s) demandée(s)")
    if len(T) < 10: print("Moins de dix tâches : ces taux bougent beaucoup d'une tâche à l'autre, ne rien en conclure seuls")
    print(f"Écrit : {r['part_ecrite']:.0%} du coût, le reste est du contexte chargé ou relu. Dépensé entre les tâches : {r['entre_les_taches']} M")


if __name__ == "__main__": main()
