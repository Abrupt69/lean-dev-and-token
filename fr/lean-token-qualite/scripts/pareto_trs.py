#!/usr/bin/env python3
"""Pareto et TRS sur un CSV.
  pareto_trs.py pareto defauts.csv --cause cause --quantite nombre
  pareto_trs.py trs postes.csv
Colonnes du TRS, une ligne par poste ou par jour : requis_min, arrets_min, cycle_ideal_s, pieces, rebuts."""
import argparse
from lecture import Refus, exige, lancer, lire, nombres

COL_TRS = ("requis_min", "arrets_min", "cycle_ideal_s", "pieces", "rebuts")
FOURRE_TOUT = {"autre", "autres", "divers", "inconnu", "other", "others", "misc", "unknown", "?", "-"}


def pareto(couples, seuil=80.0):
    """couples (cause, quantité) -> lignes (cause, quantité, %, % cumulé), et combien atteignent le seuil."""
    somme, nom = {}, {}
    for cause, q in couples:
        if not cause:
            raise Refus("une cause est vide : la nommer, même « inconnu »")
        if q < 0:
            raise Refus(f"quantité négative pour « {cause} »")
        cle = " ".join(cause.casefold().split())
        nom.setdefault(cle, cause)
        somme[cle] = somme.get(cle, 0) + q
    total = sum(somme.values())
    if total <= 0:
        raise Refus("le total est nul")
    cumul, lignes, tete = 0, [], None
    for cle, q in sorted(somme.items(), key=lambda x: -x[1]):
        cumul += q
        lignes.append((nom[cle], q, 100 * q / total, 100 * cumul / total))
        if tete is None and 100 * cumul / total >= seuil - 1e-9:
            tete = len(lignes)
    return lignes, tete


def net(lignes):
    """Un Pareto net : trois causes au moins, et la première pèse une fois et demie une part égale. Une règle à nous, pour attirer l'œil."""
    return len(lignes) >= 3 and lignes[0][2] >= 150 / len(lignes)


def trs(postes):
    """postes (requis_min, arrets_min, cycle_ideal_s, pieces, rebuts) -> taux et pertes en minutes, pondérés par le temps."""
    requis = marche = net = utile = 0.0
    for i, (r, a, c, p, b) in enumerate(postes, 1):
        if min(r, a, c, p, b) < 0 or r == 0 or c == 0:
            raise Refus(f"poste {i} : valeur négative, ou temps requis ou cycle idéal nul")
        if a > r:
            raise Refus(f"poste {i} : {a:g} min d'arrêt pour {r:g} min requises")
        if a == r and p > 0:
            raise Refus(f"poste {i} : {p:g} pièces alors que la machine est arrêtée tout le temps requis")
        if b > p:
            raise Refus(f"poste {i} : {b:g} rebuts pour {p:g} pièces")
        requis += r
        marche += r - a
        net += c * p / 60
        utile += c * (p - b) / 60
    if marche == 0 or net == 0:
        raise Refus("aucune marche ou aucune pièce : le TRS vaut 0, les trois taux n'ont pas de sens")
    return {"disponibilite": marche / requis, "performance": net / marche, "qualite": utile / net,
            "trs": utile / requis, "requis": requis, "perte_arrets": requis - marche,
            "perte_cadence": marche - net, "perte_rebuts": net - utile}


def principal():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="quoi", required=True)
    p = s.add_parser("pareto"); p.add_argument("csv"); p.add_argument("--cause", default="cause")
    p.add_argument("--quantite", help="colonne à additionner ; absente : une ligne = un défaut")
    t = s.add_parser("trs"); t.add_argument("csv")
    o = a.parse_args()
    colonnes, lignes = lire(o.csv)
    if o.quoi == "trs":
        exige(colonnes, *COL_TRS)
        postes = nombres(lignes, *COL_TRS)
        r = trs(postes)
        print(f"TRS sur {len(postes)} ligne(s), {r['requis']:g} min requises")
        for k, n in (("disponibilite", "Disponibilité"), ("performance", "Performance"), ("qualite", "Qualité"), ("trs", "TRS")):
            print(f"  {n:<14}{100 * r[k]:7.2f} %")
        print("Où part le temps, en minutes :")
        for k, n in (("perte_arrets", "arrêts"), ("perte_cadence", "cadence"), ("perte_rebuts", "rebuts")):
            print(f"  {n:<14}{r[k]:7.1f}")
        trop = [no for (no, _), x in zip(lignes, postes) if x[0] > x[1] and x[2] * x[3] / 60 > (x[0] - x[1]) * 1.0001]
        if trop:
            print(f"ATTENTION : performance au-dessus de 100 % (ligne {', '.join(map(str, trop))}). "
                  "Cycle idéal trop long, ou arrêts trop comptés : le TRS n'est pas sûr.")
        return
    exige(colonnes, o.cause, *([o.quantite] if o.quantite else []))
    q = [v[0] for v in nombres(lignes, o.quantite)] if o.quantite else [1] * len(lignes)
    table, tete = pareto([(l[o.cause], x) for (_, l), x in zip(lignes, q)])
    print(f"Pareto sur {len(lignes)} ligne(s), total {sum(q):g}" + (f", colonne « {o.quantite} »" if o.quantite else ", une ligne = un défaut"))
    for i, (c, n, pc, cu) in enumerate(table, 1):
        print(f"{'*' if i <= tete else ' '} {c[:32]:<32}{n:>10g}{pc:8.2f} %{cu:8.2f} %")
    print(f"80 % du total : {tete} cause(s) sur {len(table)} (marquées *).")
    if not net(table):
        print("Pas de Pareto net : " + ("moins de trois causes" if len(table) < 3 else f"la première cause pèse {table[0][2]:.0f} %, pour {100 / len(table):.0f} % à parts égales")
              + ". Détailler, regrouper ou compter autrement (coût, temps).")
    if table[0][0].casefold() in FOURRE_TOUT or any(c.casefold() in FOURRE_TOUT and pc >= 20 for c, _, pc, _ in table):
        print("ATTENTION : la case fourre-tout pèse lourd. La détailler avant de conclure.")


if __name__ == "__main__":
    lancer(principal)
