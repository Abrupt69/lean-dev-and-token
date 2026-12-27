#!/usr/bin/env python3
"""ou-partent-les-tokens.py : où partent les tokens d'un projet (transcriptions Claude Code). Le « M » du DMAIC.

  ou-partent-les-tokens.py DOSSIER_DE_TRANSCRIPTIONS... [--jours 7] [--json]

Donne : relu ou écrit, agents ou session principale, et l'évolution par jour. D'habitude, un projet = un dossier sous ~/.claude/projects/.
Coût en millions d'unités pondérées : lu sans cache 1, mis en cache 1,25 ou 2, relu 0,025 à 0,1 selon le modèle, écrit 5 (tarif public, pas une facture).
Un agent est compté le jour de sa naissance, sa dépense le jour où elle a lieu : un agent né le soir fausse un peu les deux jours.
Il dit où ça part, pas si c'était utile. Lecture seule. Code 0, ou 2 s'il n'y a rien à compter."""
import argparse, collections, glob, json, os, sys, time
from datetime import datetime

def prix(m):
    """[lu sans cache, mis en cache, relu, écrit] x tarif public, en « tokens lus » (grille Anthropic, 27/12/2026).
    Mis en cache : 1,25 pour 5 min, 2 pour 1 h. Relu : 0,025 à 0,1 selon le modèle ; modèle inconnu : 0,1. À revoir si la grille change."""
    u = m["usage"]; x = str(m.get("model") or ""); w = u.get("cache_creation_input_tokens") or 0; h = min(w, (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0)
    r = .025 if any(k in x for k in ("fable-5-1", "fable-5-2", "mythos-5-1", "mythos-5-2")) else .05 if any(k in x for k in ("opus-5-5", "opus-5-6", "sonnet-5-5", "sonnet-5-6")) else .1
    return [u.get("input_tokens") or 0, 1.25 * (w - h) + 2 * h, r * (u.get("cache_read_input_tokens") or 0), 5 * (u.get("output_tokens") or 0)]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("sources", nargs="+"); a.add_argument("--jours", type=float, default=7); a.add_argument("--json", action="store_true"); o = a.parse_args()
    lim = time.time() - o.jours * 86400; vues = {}; nes = collections.Counter()
    quand = lambda d: datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp()
    for s in o.sources:
        if not os.path.exists(s): print("IMPOSSIBLE :", s, "n'existe pas", file=sys.stderr); sys.exit(2)
        for f in ([s] if os.path.isfile(s) else glob.glob(os.path.join(s, "**", "*.jsonl"), recursive=True)):
            if not os.path.exists(f) or os.path.getmtime(f) < lim: continue
            agent = os.path.basename(f).startswith("agent-"); ne = None
            for l in open(f, encoding="utf-8", errors="ignore"):
                if ne is not None and '"usage"' not in l: continue
                try: d = json.loads(l); t = quand(d)
                except (ValueError, KeyError, TypeError, AttributeError): continue
                if ne is None:
                    ne = t
                    if agent and t >= lim: nes[datetime.fromtimestamp(t).strftime("%Y-%m-%d")] += 1
                m = d.get("message"); u = m.get("usage") if isinstance(m, dict) else None
                if not isinstance(u, dict) or t < lim: continue
                c = [v / 1e6 for v in prix(m)]; n = m.get("id") or d.get("uuid") or (f, t)
                # une réponse est écrite sur plusieurs lignes au même numéro : on garde le plus grand compte
                vues[n] = (vues[n][0], vues[n][1], [max(x, y) for x, y in zip(vues[n][2], c)]) if n in vues else (t, agent, c)
    J = collections.defaultdict(lambda: [0., 0., 0.])                       # total, écrit, agents
    for t, agent, c in vues.values(): j = J[datetime.fromtimestamp(t).strftime("%Y-%m-%d")]; s = sum(c); j[0] += s; j[1] += c[3]; j[2] += s * agent
    tot, ecrit, ag = (sum(j[i] for j in J.values()) for i in range(3)); n = sum(nes.values())
    if not tot: print("IMPOSSIBLE : aucun token sur cette période", file=sys.stderr); sys.exit(2)
    r = dict(total=round(tot, 2), part_relue=round(1 - ecrit / tot, 3), part_agents=round(ag / tot, 3), agents=n, cout_moyen_agent=round(ag / n, 2) if n else None,
             jours={k: dict(total=round(v[0], 2), part_relue=round(1 - v[1] / v[0], 3) if v[0] else None, agents=nes[k], cout_agents=round(v[2], 2)) for k, v in sorted(J.items())})
    if o.json: print(json.dumps(r, ensure_ascii=False)); return
    print(f"{'jour':<12}{'coût (M)':>10}{'relu':>8}{'agents':>8}{'M par agent':>13}")
    for k, v in r["jours"].items(): print(f"{k:<12}{v['total']:>10.1f}{(v['part_relue'] or 0):>8.0%}{v['agents']:>8}{(v['cout_agents'] / v['agents'] if v['agents'] else 0):>13.1f}")
    print(f"\nTOTAL sur {o.jours:g} jours, {tot:.1f} M (millions d'unités pondérées) : {1 - ecrit / tot:.0%} de contexte chargé ou relu, {ecrit / tot:.0%} d'écriture ; {ag / tot:.0%} dépensé par {n} agent(s)")


if __name__ == "__main__": main()
