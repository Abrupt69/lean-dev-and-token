#!/usr/bin/env python3
"""R&R d'un moyen de mesure (étude croisée, analyse de la variance).
  rr.py etude.csv [--tolerance 0.5]
Colonnes : piece, operateur, mesure. Chaque opérateur mesure chaque pièce, le même nombre de fois (2 au moins)."""
import argparse, math
from lecture import Refus, decimal, exige, lancer, lire, nombres


def _beta(a, b, x):
    """Bêta incomplète régularisée, par fraction continue (Lentz)."""
    if x <= 0 or x >= 1:
        return float(x >= 1)
    if x > (a + 1) / (a + b + 2):
        return 1 - _beta(b, a, 1 - x)
    f = c = 1.0
    d = 0.0
    for i in range(400):
        m = i // 2
        if i == 0:
            t = 1.0
        elif i % 2 == 0:
            t = m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m))
        else:
            t = -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))
        d = 1 / ((1 + t * d) or 1e-300)
        c = (1 + t / c) or 1e-300
        f *= c * d
        if abs(1 - c * d) < 1e-14:
            break
    return math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)) * (f - 1) / a


def p_fisher(f, d1, d2):
    """Probabilité d'un F au moins aussi grand par hasard."""
    return _beta(d2 / 2, d1 / 2, d2 / (d2 + d1 * f))


def rr(mesures, alpha=0.05):
    """mesures : (piece, operateur, valeur). Rend les variances et ce qui a servi à les trouver."""
    cases = {}
    for p, o, v in mesures:
        cases.setdefault((p, o), []).append(v)
    pieces = list(dict.fromkeys(p for p, _, _ in mesures))
    ops = list(dict.fromkeys(o for _, o, _ in mesures))
    a, b = len(pieces), len(ops)
    if a < 2 or b < 2:
        raise Refus(f"{a} pièce(s) et {b} opérateur(s) : il en faut au moins deux de chaque")
    n = max(map(len, cases.values()))
    trous = [f"pièce {p} / {o} : {len(cases.get((p, o), []))} sur {n}" for p in pieces for o in ops if len(cases.get((p, o), [])) != n]
    if trous:
        raise Refus(f"étude incomplète, {len(trous)} case(s) : {' ; '.join(trous[:8])}. Refaire ces mesures, ne pas les inventer")
    if n < 2:
        raise Refus("une seule mesure par pièce et par opérateur : la répétabilité ne se calcule pas")
    N = a * b * n
    moy = sum(v for _, _, v in mesures) / N
    mp = {p: sum(sum(cases[p, o]) for o in ops) / (b * n) for p in pieces}
    mo = {o: sum(sum(cases[p, o]) for p in pieces) / (a * n) for o in ops}
    mc = {k: sum(v) / n for k, v in cases.items()}
    sp = b * n * sum((x - moy) ** 2 for x in mp.values())
    so = a * n * sum((x - moy) ** 2 for x in mo.values())
    si = n * sum((mc[p, o] - mp[p] - mo[o] + moy) ** 2 for p in pieces for o in ops)
    se = sum((x - mc[k]) ** 2 for k, v in cases.items() for x in v)
    dp, do, di, de = a - 1, b - 1, (a - 1) * (b - 1), a * b * (n - 1)
    if se + si <= 1e-28 * N * max(abs(v) for _, _, v in mesures) ** 2:      # nul, aux arrondis de l'ordinateur près
        raise Refus("toutes les répétitions sont identiques : instrument trop peu fin, ou valeurs recopiées")
    f = (si / di) / (se / de) if se else math.inf
    p_inter = p_fisher(f, di, de) if se else 0.0
    garde = p_inter < alpha
    if garde:
        e, ref = se / de, si / di
        inter = max(0.0, (ref - e) / n)
    else:                                   # interaction non prouvée : fondue dans la répétabilité
        e = ref = (se + si) / (de + di)
        inter = 0.0
    op, pc = (so / do - ref) / (a * n), (sp / dp - ref) / (b * n)
    nuls = [nom for nom, x in (("opérateur", op), ("pièce", pc)) if x < 0]
    op, pc = max(0.0, op), max(0.0, pc)
    v = {"repetabilite": e, "operateur": op, "interaction": inter, "reproductibilite": op + inter,
         "rr": e + op + inter, "piece": pc, "total": e + op + inter + pc}
    ndc = int(1.41 * math.sqrt(pc / v["rr"])) if v["rr"] else 0
    return {"var": v, "p_interaction": p_inter, "f_interaction": f, "garde": garde, "ndc": max(1, ndc), "nuls": nuls,
            "a": a, "b": b, "n": n, "ms": {"piece": sp / dp, "operateur": so / do, "interaction": si / di, "erreur": se / de}}


def principal():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("csv"); a.add_argument("--piece", default="piece"); a.add_argument("--operateur", default="operateur")
    a.add_argument("--mesure", default="mesure"); a.add_argument("--tolerance", type=decimal, help="largeur : maxi moins mini")
    o = a.parse_args()
    if o.tolerance is not None and o.tolerance <= 0:
        raise Refus("--tolerance est une largeur, plus grande que zéro")
    colonnes, lignes = lire(o.csv)
    exige(colonnes, o.piece, o.operateur, o.mesure)
    vides = [str(no) for no, l in lignes if not l[o.piece] or not l[o.operateur]]
    if vides:
        raise Refus(f"pièce ou opérateur vide, ligne {', '.join(vides[:8])}")
    r = rr([(l[o.piece], l[o.operateur], x[0]) for (_, l), x in zip(lignes, nombres(lignes, o.mesure))])
    v, tot = r["var"], r["var"]["total"]
    print(f"R&R : {r['a']} pièces, {r['b']} opérateurs, {r['n']} mesures chacun")
    print(f"  {'':<26}{'variance':>12}{'% variance':>12}{'% étude':>10}" + (f"{'% tolérance':>13}" if o.tolerance else ""))
    for k, nom in (("rr", "R&R total"), ("repetabilite", "  répétabilité (appareil)"), ("reproductibilite", "  reproductibilité (gens)"),
                   ("operateur", "    opérateur"), ("interaction", "    opérateur x pièce"), ("piece", "Entre pièces"), ("total", "Total")):
        print(f"  {nom:<26}{v[k]:>12.6g}{100 * v[k] / tot:>12.2f}{100 * math.sqrt(v[k] / tot):>10.2f}"
              + (f"{600 * math.sqrt(v[k]) / o.tolerance:>13.2f}" if o.tolerance else ""))
    print(f"  catégories distinctes : {r['ndc']} (5 au moins)")
    print(f"  opérateur x pièce : p = {r['p_interaction']:.3g}, " + ("gardé" if r["garde"] else "non prouvé, fondu dans la répétabilité"))
    if r["nuls"]:
        print(f"  variance trouvée négative, mise à zéro : {', '.join(r['nuls'])}")
    pire = 100 * math.sqrt(v["rr"] / tot)
    if o.tolerance:
        pire = max(pire, 600 * math.sqrt(v["rr"]) / o.tolerance)
    avis = "BON (moins de 10 %)" if pire < 10 else "À DISCUTER (10 à 30 %) selon l'usage et le coût" if pire <= 30 else "MAUVAIS (plus de 30 %) : corriger la mesure avant d'étudier le processus"
    print(f"Moyen de mesure : {avis}" + (" ; moins de 5 catégories, il distingue mal les pièces" if r["ndc"] < 5 else ""))
    if r["a"] < 10 or r["b"] < 3:
        print("FRAGILE : l'usage est 10 pièces et 3 opérateurs. Les pièces doivent couvrir toute la variation normale.")


if __name__ == "__main__":
    lancer(principal)
