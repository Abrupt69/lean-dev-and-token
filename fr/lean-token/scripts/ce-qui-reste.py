#!/usr/bin/env python3
"""ce-qui-reste.py : parmi les lignes écrites, combien sont encore là, combien ont été écrasées (git). Le rebut de l'atelier.

  ce-qui-reste.py [DOSSIER_GIT] [--jours 30] [--ext .py,.ts] [--sans MOTIF]... [--json]

Écrites : lignes ajoutées par les enregistrements de la période (fusions à part). Restées : celles que git attribue encore à ces
enregistrements dans la version actuelle. Écrasées : la différence, réécrites ou supprimées depuis.
Limites : une ligne écrasée n'est pas toujours du gaspillage (essai qui a appris quelque chose, demande qui a changé, mise en forme).
Un travail refait avant d'être enregistré ne se voit pas : enregistrer souvent. Les lignes récentes ont eu moins de temps pour être
écrasées. Le tout premier enregistrement du dépôt (souvent une arrivée en bloc) est laissé de côté. Comparer des périodes, pas juger un chiffre seul. Lecture seule. Code 0, ou 2 s'il n'y a rien à compter."""
import argparse, collections, concurrent.futures as cf, fnmatch, json, os, subprocess, sys

EXT = ".py .js .mjs .ts .tsx .jsx .cs .java .kt .go .rs .c .h .cpp .hpp .php .rb .swift .gd .gdshader .html .css .scss .sql .sh .vue .svelte"
SANS = ["*node_modules/*", "*/dist/*", "*/vendor/*", "*.min.*", "*/Migrations/*", "*/generated/*"]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("depot", nargs="?", default="."); a.add_argument("--jours", type=int, default=30); a.add_argument("--ext"); a.add_argument("--sans", action="append", default=[]); a.add_argument("--json", action="store_true"); o = a.parse_args()
    ext = tuple((o.ext or EXT.replace(" ", ",")).split(",")); bon = lambda f: f.endswith(ext) and not any(fnmatch.fnmatch("/" + f, m) for m in SANS + o.sans)
    def git(*x):
        r = subprocess.run(["git", "-C", o.depot, "-c", "core.quotePath=false", *x], capture_output=True, text=True, errors="replace")
        if r.returncode: raise RuntimeError(r.stderr.strip()[:200])
        return r.stdout
    try: log = git("log", "--no-merges", f"--since={o.jours} days ago", "--numstat", "--no-renames", "--format=@%H %ad", "--date=format:%Y-%m-%d")
    except RuntimeError as e: print("IMPOSSIBLE :", e, file=sys.stderr); sys.exit(2)
    racines = set(git("rev-list", "--max-parents=0", "HEAD").split())
    sem = {}; ecrit = collections.Counter(); reste = collections.Counter(); parf = collections.Counter(); c = None
    # un fichier renommé compterait comme écrit deux fois : on suit les renommages à part
    ren, vers = set(), {}
    for l in git("log", "--no-merges", f"--since={o.jours} days ago", "-M", "--diff-filter=R", "--name-status", "--format=@%H").splitlines():
        if l.startswith("@"): h = l[1:]
        elif l.startswith("R"): _, x, y = l.split("\t"); ren.add((h, y)); vers.setdefault(x, y)          # du plus récent au plus ancien
    for l in log.splitlines():
        if l.startswith("@"): c, d = l[1:].split(" "); sem[c] = d
        elif "\t" in l:
            p, _, f = l.split("\t", 2)
            if p.isdigit() and bon(f) and c not in racines and (c, f) not in ren: ecrit[c] += int(p); parf[f] += int(p)
    def nom(f):                                                          # son nom d'aujourd'hui
        vu = set()
        while f in vers and f not in vu and f not in ici_tous: vu.add(f); f = vers[f]
        return f
    ici_tous = set(git("ls-tree", "-r", "--name-only", "HEAD").splitlines()); p2 = collections.Counter()
    for f, k in parf.items(): p2[nom(f)] += k
    parf = p2; tot = sum(ecrit.values())
    if not tot: print("IMPOSSIBLE : aucune ligne de code écrite sur cette période", file=sys.stderr); sys.exit(2)
    def blame(f):
        n = collections.Counter()
        try: s = git("blame", "--root", "-s", "-l", "-M", "HEAD", "--", f)
        except RuntimeError: return f, n
        for l in s.splitlines(): n[l.split(" ", 1)[0]] += 1
        return f, n
    ici = [f for f in ici_tous if bon(f) and f in parf]; rf = {}
    with cf.ThreadPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as ex:
        for f, n in ex.map(blame, ici):
            for h, k in n.items():
                if h in ecrit: reste[h] += k; rf[f] = rf.get(f, 0) + k
    J = collections.defaultdict(lambda: [0, 0])
    for h, k in ecrit.items(): J[sem[h][:7]][0] += k; J[sem[h][:7]][1] += min(k, reste[h])
    r = sum(v[1] for v in J.values()); pire = sorted(((parf[f] - rf.get(f, 0), parf[f], f) for f in parf), reverse=True)[:8]
    if o.json: print(json.dumps(dict(ecrites=tot, restees=r, part_ecrasee=round(1 - r / tot, 3), mois={k: v for k, v in sorted(J.items())}, enregistrements=len(ecrit)), ensure_ascii=False)); return
    for k, (e, s) in sorted(J.items()): print(f"{k}  écrites {e:>8}  écrasées depuis {1 - s / e:>5.0%}")
    print(f"\nTOTAL : {tot} lignes écrites en {len(ecrit)} enregistrements, {r} encore là, {tot - r} écrasées ({1 - r / tot:.0%})\n\nOù ça se réécrit le plus :")
    for d, e, f in pire:
        if d > 0: print(f"{d:>8} écrasées sur {e:<8} {f}")


if __name__ == "__main__": main()
