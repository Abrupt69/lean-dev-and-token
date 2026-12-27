#!/usr/bin/env python3
"""Carte de contrôle, puis Cp/Cpk seulement si le processus est stable.
  carte_capabilite.py mesures.csv --valeur diametre [--groupe prelevement] [--mini 9.9] [--maxi 10.1]
Lignes dans l'ordre du temps. Sans --groupe : valeurs une par une (I-MR). Avec : moyennes et étendues, 2 à 10 mesures par groupe."""
import argparse, math, statistics as st
from lecture import Refus, decimal, exige, lancer, lire, nombres

# d2, puis D3 et D4 : NIST/SEMATECH e-Handbook, 6.3.2.1 (d2 revérifié par intégration dans essais/verifier.py)
D2 = {2: 1.128379, 3: 1.692569, 4: 2.058751, 5: 2.325929, 6: 2.534413, 7: 2.704357, 8: 2.847201, 9: 2.970026, 10: 3.077505}
D3 = {2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: .076, 8: .136, 9: .184, 10: .223}
D4 = {2: 3.267, 3: 2.575, 4: 2.282, 5: 2.115, 6: 2.004, 7: 1.924, 8: 1.864, 9: 1.816, 10: 1.777}
POINTS_MINI, VALEURS_MINI = 20, 50


def carte(groupes):
    """groupes : liste de listes ; des listes d'une seule valeur donnent une carte I-MR."""
    n = len(groupes[0])
    if len(groupes) < 2:
        raise Refus("il faut au moins deux points")
    if n == 1:
        points = [g[0] for g in groupes]
        etendues = [abs(b - a) for a, b in zip(points, points[1:])]
        k = 2
    else:
        points, etendues, k = [st.fmean(g) for g in groupes], [max(g) - min(g) for g in groupes], n
    centre, rbar = st.fmean(points), st.fmean(etendues)
    if rbar == 0:
        raise Refus("aucune variation entre les mesures : l'instrument n'est pas assez fin, ou les valeurs sont recopiées")
    sigma = rbar / D2[k]
    demi = 3 * sigma / math.sqrt(n)
    c = {"n": n, "points": points, "etendues": etendues, "centre": centre, "rbar": rbar, "sigma": sigma,
         "bas": centre - demi, "haut": centre + demi, "r_bas": D3[k] * rbar, "r_haut": D4[k] * rbar}
    c["signaux"] = signaux(c)
    return c


def signaux(c):
    """Règles du NIST, 6.3.2. Rend (point, quoi, refuse) : le dernier dit si le signal suffit à refuser la capabilité.
    Refusent : point hors limites, 8 de suite du même côté, étendue d'un groupe hors limites.
    À regarder seulement, car elles se trompent trop souvent : 6 de suite qui montent ou descendent, étendue mobile hors limites."""
    s, p, decal = [], c["points"], 2 if c["n"] == 1 else 1
    s += [(i, "hors limites", True) for i, x in enumerate(p, 1) if not c["bas"] <= x <= c["haut"]]
    s += [(i, "étendue hors limites", c["n"] > 1) for i, r in enumerate(c["etendues"], decal) if not c["r_bas"] <= r <= c["r_haut"]]
    cote = suite = sens = pente = 0
    for i, x in enumerate(p, 1):
        d = (x > c["centre"]) - (x < c["centre"])
        suite = suite + 1 if d and d == cote else abs(d)
        cote = d
        if suite == 8:
            s.append((i, "8 points de suite du même côté", True))
        if i > 1:
            d = (x > p[i - 2]) - (x < p[i - 2])
            pente = pente + 1 if d and d == sens else 2 * abs(d)
            sens = d
            if pente == 6:
                s.append((i, "6 points de suite qui montent ou descendent", False))
    return sorted(s)


def capabilite(moyenne, sigma, mini=None, maxi=None):
    cpl = None if mini is None else (moyenne - mini) / (3 * sigma)
    cpu = None if maxi is None else (maxi - moyenne) / (3 * sigma)
    cp = None if None in (cpl, cpu) else (maxi - mini) / (6 * sigma)
    return cp, min(x for x in (cpl, cpu) if x is not None)


def marge95(cpk, n):
    """Intervalle à 95 % du Cpk (Bissell, NIST 6.1.6)."""
    e = 1.959964 * math.sqrt(1 / (9 * n) + cpk ** 2 / (2 * (n - 1)))
    return cpk - e, cpk + e


def principal():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("csv"); a.add_argument("--valeur", default="valeur"); a.add_argument("--groupe")
    a.add_argument("--mini", type=decimal); a.add_argument("--maxi", type=decimal)
    o = a.parse_args()
    if o.mini is not None and o.maxi is not None and o.mini >= o.maxi:
        raise Refus("la tolérance mini doit être plus petite que la maxi")
    colonnes, lignes = lire(o.csv)
    exige(colonnes, o.valeur, *([o.groupe] if o.groupe else []))
    v = [x[0] for x in nombres(lignes, o.valeur)]
    noms, groupes = [], []
    for (no, l), x in zip(lignes, v):
        g = l[o.groupe] if o.groupe else str(no)
        if o.groupe and not g:
            raise Refus(f"ligne {no} : groupe vide")
        if noms and g == noms[-1]:
            groupes[-1].append(x)
        elif g in noms:
            raise Refus(f"ligne {no} : le groupe « {g} » revient plus loin. Un nom par prélèvement, lignes dans l'ordre du temps")
        else:
            noms.append(g); groupes.append([x])
    if o.groupe:
        tailles = [len(g) for g in groupes]
        usuel = st.mode(tailles)
        if not 2 <= usuel <= 10:
            raise Refus(f"{usuel} mesure(s) par groupe : il en faut 2 à 10")
        rates = [f"{n} ({t})" for n, t in zip(noms, tailles) if t != usuel]
        if rates:
            raise Refus(f"groupes de taille différente de {usuel} : {', '.join(rates[:8])}. Mesures manquantes à retrouver, ou groupes à retirer en le disant")
    c = carte(groupes)
    lieu = (lambda i: f"groupe {noms[i - 1]}") if o.groupe else (lambda i: f"point {i}, ligne {noms[i - 1]}")
    print(f"Carte {'moyennes et étendues' if c['n'] > 1 else 'I-MR, valeurs une par une'} : {len(groupes)} points, {len(v)} mesures")
    print(f"  {'moyennes' if c['n'] > 1 else 'valeurs':<10} centre {c['centre']:.6g}   limites {c['bas']:.6g} à {c['haut']:.6g}")
    print(f"  {'étendues':<10} centre {c['rbar']:.6g}   limites {c['r_bas']:.6g} à {c['r_haut']:.6g}")
    print(f"  sigma court terme {c['sigma']:.6g}   sigma global {st.stdev(v):.6g}")
    for i, quoi, refuse in c["signaux"]:
        print(f"  {'SIGNAL' if refuse else 'à regarder,'} {lieu(i)} : {quoi}")
    forts = sum(x[2] for x in c["signaux"])
    stable = not forts and len(groupes) >= POINTS_MINI
    if forts:
        print(f"PAS STABLE : {forts} signal(aux). Chercher la cause de chacun avant tout autre calcul.")
    elif not stable:
        print(f"AUCUN SIGNAL, mais {len(groupes)} points seulement : il en faut {POINTS_MINI} pour dire « stable ».")
    else:
        print("STABLE : aucun signal qui refuse.")
    if o.mini is None and o.maxi is None:
        return
    hors = sum((o.mini is not None and x < o.mini) or (o.maxi is not None and x > o.maxi) for x in v)
    print(f"Mesures hors tolérance : {hors} sur {len(v)}")
    if not stable:
        print("Cp/Cpk REFUSÉ : sans processus stable, ce chiffre ne prédit rien.")
        return 3
    for nom, s in (("Cp/Cpk (court terme)", c["sigma"]), ("Pp/Ppk (global)", st.stdev(v))):
        cp, cpk = capabilite(st.fmean(v), s, o.mini, o.maxi)
        print(f"  {nom:<22}{'  --  (une seule tolérance)' if cp is None else f'{cp:6.3f}'} / {cpk:.3f}")
        if s == c["sigma"]:
            bas, haut = marge95(cpk, len(v))
            print(f"  {'':<22}Cpk entre {bas:.2f} et {haut:.2f}, à 95 %")
    if len(v) < VALEURS_MINI:
        print(f"FRAGILE : {len(v)} mesures. Le NIST conseille environ {VALEURS_MINI} au moins.")
    print("À vérifier à la main : ces indices supposent une répartition en cloche. Le programme ne le contrôle pas.")


if __name__ == "__main__":
    lancer(principal)
