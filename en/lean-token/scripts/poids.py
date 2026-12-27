#!/usr/bin/env python3
"""poids.py : retient ce que prend chaque essai, et dit combien peuvent partir ensemble. Linux seulement.

  poids.py mesure NOM -- COMMANDE...     lance, retient mémoire la plus haute et durée, rend le code de la commande
  poids.py combien NOM [--reserve MO] [--jeu]   nombre d'essais de ce nom qui peuvent partir maintenant
Mémoire : on se cale sur LA PLUS HAUTE des 10 dernières fois, plus 20 %, jamais sur la moyenne : un seul pic suffit à bloquer le PC.
Durée : la moyenne, pour prévoir la fin et faire partir les plus longs d'abord.
Jamais mesuré, ou --jeu (quelqu'un joue) : un seul. « PAS LA PLACE » : attendre (code 1).
Ne voit ni la carte graphique, ni la chaleur, ni un programme détaché par la commande. Baisse le risque de blocage, ne le supprime pas.
Codes : 0 on peut partir, 1 pas la place, 2 mauvais usage ou système sans /proc ; pour « mesure », celui de la commande.
  poids.py garde MO [--reserve 2000] [--minutes 30] -- COMMANDE...    lance sans saturer : refus 3, mémoire basse 4, trop long 5
"""
import json, os, signal, subprocess, sys, time
F = os.environ.get("POIDS") or os.path.expanduser("~/.local/share/lean-token/poids.json")
def lit():
    try: return json.load(open(F))
    except (OSError, ValueError): return {}
def libre():
    return next(int(l.split()[1]) // 1024 for l in open("/proc/meminfo") if l.startswith("MemAvailable"))
def arbre(session):
    """Mémoire (Mo) de tous les processus de la session lancée, la part partagée comptée une fois."""
    t = 0
    for p in filter(str.isdigit, os.listdir("/proc")):
        try:
            if int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[3]) != session: continue
            t += next(int(l.split()[1]) for l in open(f"/proc/{p}/smaps_rollup") if l.startswith("Pss:"))
        except (OSError, StopIteration, IndexError): pass
    return t / 1024
def mesure(nom, cmd):
    arret = []                          # un drapeau, pas une exception : levée au mauvais moment, Python la perd et la commande continue
    for x in (signal.SIGTERM, signal.SIGINT): signal.signal(x, lambda *_: arret.append(1))
    d = time.monotonic(); haut = 0
    try: p = subprocess.Popen(cmd, start_new_session=True)
    except OSError as e: print(f"{nom} : commande impossible à lancer, {e}", file=sys.stderr); return 127 if isinstance(e, FileNotFoundError) else 126
    while p.poll() is None and not arret: haut = max(haut, arbre(p.pid)); time.sleep(.1)
    if arret:                           # arrêté : la commande et ses enfants aussi
        for s in (signal.SIGTERM, signal.SIGKILL):
            try: os.killpg(p.pid, s); p.wait(5)
            except (ProcessLookupError, subprocess.TimeoutExpired): pass
        return 130
    s = time.monotonic() - d
    if p.returncode == 0 and haut:      # un essai raté s'arrête souvent trop tôt : son poids ne compte pas
        import fcntl
        os.makedirs(os.path.dirname(F) or ".", exist_ok=True)
        with open(F + ".verrou", "w") as v:
            fcntl.flock(v, fcntl.LOCK_EX); t = lit(); t[nom] = (t.get(nom, []) + [[round(haut), round(s, 1)]])[-10:]
            json.dump(t, open(F + ".neuf", "w")); os.replace(F + ".neuf", F)
    print(f"{nom} : {haut:.0f} Mo au plus haut, {s:.1f} s, code {p.returncode}", file=sys.stderr); return p.returncode if p.returncode >= 0 else 128 - p.returncode
def garde(besoin, reserve, minutes, cmd):
    """Lance une commande lourde sans jamais saturer la machine : refuse si la place manque (3), coupe si la réserve est entamée (4) ou si c'est trop long (5)."""
    if libre() - besoin < reserve: print(f"REFUSÉ : {libre()} Mo libres, il en faut {besoin} et {reserve} de réserve", file=sys.stderr); return 3
    arret = []; d = time.monotonic()
    for x in (signal.SIGTERM, signal.SIGINT): signal.signal(x, lambda *_: arret.append(1))
    try: p = subprocess.Popen(cmd, start_new_session=True)
    except OSError as e: print(f"commande impossible à lancer, {e}", file=sys.stderr); return 127 if isinstance(e, FileNotFoundError) else 126
    while p.poll() is None:
        m = libre(); r = (130, "arrêté") if arret else (4, f"COUPÉ : plus que {m} Mo libres") if m < reserve else (5, "COUPÉ : trop long") if time.monotonic() - d > minutes * 60 else None
        if r:
            try: os.killpg(p.pid, signal.SIGKILL)       # tout de suite : une machine saturée n'attend pas
            except ProcessLookupError: pass
            p.wait(); print(r[1], file=sys.stderr); return r[0]
        time.sleep(.3)
    return p.returncode if p.returncode >= 0 else 128 - p.returncode
def combien(nom, reserve, jeu, mo=None, coeurs=None):
    h = lit().get(nom); mo = libre() if mo is None else mo; c = max(1, (coeurs or os.cpu_count() or 2) // 2)
    if not h: return 1, "jamais mesuré : un seul, pour apprendre"
    pic = max(x[0] for x in h) * 1.2; place = int((mo - reserve) // pic) if mo > reserve else 0
    info = f"plus haut + 20 % : {pic:.0f} Mo ; durée moyenne : {sum(x[1] for x in h)/len(h):.1f} s ; libre : {mo} Mo, gardés pour toi : {reserve} Mo"
    if place < 1: return 0, "PAS LA PLACE, attendre ; " + info
    return (1, "quelqu'un joue ; " + info) if jeu else (min(c, place), info)
if __name__ == "__main__":
    a = sys.argv[1:]
    if {"-h", "--help"} & set(a[:1]): print(__doc__); sys.exit(0)
    if not os.path.exists("/proc/meminfo"): print("poids.py : Linux seulement, un essai à la fois ici", file=sys.stderr); sys.exit(2)
    if len(a) > 3 and a[0] == "mesure" and a[2] == "--": sys.exit(mesure(a[1], a[3:]))
    if len(a) > 3 and a[0] == "garde" and "--" in a[2:-1]:
        i = a.index("--"); v = {"--reserve": 2000, "--minutes": 30}
        try:
            n = int(a[1]); q = a[2:i]
            for k, x in zip(q[::2], q[1::2]): v[k] = {"--reserve": int, "--minutes": float}[k](x)
            if n < 0 or len(q) % 2: raise ValueError
        except (ValueError, KeyError): print(__doc__, file=sys.stderr); sys.exit(2)
        sys.exit(garde(n, v["--reserve"], v["--minutes"], a[i + 1:]))
    if len(a) > 1 and a[0] == "combien":
        r = int(a[a.index("--reserve") + 1]) if "--reserve" in a else 2000
        n, i = combien(a[1], r, "--jeu" in a); print(n, ":", i); sys.exit(1 if i.startswith("PAS") else 0)
    print(__doc__, file=sys.stderr); sys.exit(2)
