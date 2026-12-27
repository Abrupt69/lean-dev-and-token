"""Lecture stricte d'un CSV, partagée par les trois programmes. Rien n'est deviné ni complété."""
import argparse, csv, io, math, re, sys


class Refus(Exception):
    """Les données ne permettent pas le calcul : on le dit, on ne calcule pas."""


def lire(chemin):
    """Rend (colonnes, lignes) ; une ligne = (numéro dans le fichier, dictionnaire)."""
    try:
        brut = open(chemin, "rb").read()
    except OSError as e:
        raise Refus(f"fichier illisible : {e}")
    try:
        texte = brut.decode("utf-16" if brut[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")      # utf-16 : « Texte Unicode » d'Excel
    except UnicodeDecodeError:
        texte = brut.decode("cp1252", "replace")      # Excel en français
    dit, saut = re.match(r"sep=([;,\t])\r?\n", texte, re.I), 0      # Excel l'écrit parfois en première ligne
    if dit:
        texte, saut = texte[dit.end():], 1
    tete = texte.split("\n", 1)[0]
    sep = dit[1] if dit else max(";\t,", key=tete.count)
    lect = csv.reader(io.StringIO(texte, newline=""), delimiter=sep)
    try:
        colonnes = [c.strip() for c in next(lect, [])]
        rangs = [(lect.line_num + saut, r) for r in lect if any(c.strip() for c in r)]
    except csv.Error as e:
        raise Refus(f"ligne {lect.line_num + saut} : ce n'est pas un CSV lisible ({e})")
    while colonnes and not colonnes[-1] and all(len(r) != len(colonnes) or not r[-1].strip() for _, r in rangs):      # colonnes vides à droite
        rangs = [(no, r[:-1] if len(r) == len(colonnes) else r) for no, r in rangs]
        colonnes.pop()
    if len(set(colonnes)) != len(colonnes) or not any(colonnes):
        raise Refus(f"première ligne : il faut des noms de colonnes, tous différents ; lu {colonnes}")
    if not colonnes[-1]:
        raise Refus("la dernière colonne est remplie mais n'a pas de nom : la nommer, ou la vider. "
                    "Si ce sont des décimales, le fichier est mal séparé (virgule décimale et virgule entre les cases)")
    lignes = []
    for no, r in rangs:
        if len(r) != len(colonnes):
            raise Refus(f"ligne {no} : {len(r)} case(s) au lieu de {len(colonnes)} "
                        "(virgule décimale dans un fichier séparé par des virgules ?)")
        flou = [c for c in r if sep == "," and re.fullmatch(r"\s*-?\d{1,3}(,\d{3})+\s*", c)]
        if flou:
            raise Refus(f"ligne {no} : « {flou[0]} » peut se lire de deux façons (milliers ou décimales). Retirer la virgule")
        lignes.append((no, dict(zip(colonnes, (c.strip() for c in r)))))
    if not lignes:
        raise Refus("aucune ligne de données")
    return colonnes, lignes


def exige(colonnes, *noms):
    manque = [n for n in noms if n not in colonnes]
    if manque:
        raise Refus(f"colonne absente : {', '.join(manque)}. Colonnes du fichier : {', '.join(colonnes)}")


def nombre(texte):
    """« 1 234,5 » et « 1234.5 » sont lus ; tout le reste rend None."""
    t = texte.replace("\u00a0", " ").replace("\u202f", " ").strip()
    if not re.fullmatch(r"[+-]?(\d{1,3}( \d{3})+|\d+)?([.,]\d*)?([eE][+-]?\d+)?", t, re.A):      # « 12 34 » : deux mesures dans une case ?
        return None
    try:
        v = float(t.replace(" ", "").replace(",", "."))
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def decimal(texte):
    """Un nombre tapé dans la commande : « 9,9 » comme « 9.9 »."""
    v = nombre(texte)
    if v is None:
        raise argparse.ArgumentTypeError(f"« {texte} » n'est pas un nombre")
    return v


def nombres(lignes, *noms):
    """Rend les nombres demandés, ou refuse en donnant les lignes fautives."""
    faux, sortie = [], []
    for no, l in lignes:
        vals = [nombre(l[n]) for n in noms]
        faux += [f"ligne {no}, {n} : « {l[n]} »" for n, v in zip(noms, vals) if v is None]
        sortie.append(vals)
    if faux:
        raise Refus(f"{len(faux)} case(s) vide(s) ou illisible(s) : " + " ; ".join(faux[:8])
                    + (" ; …" if len(faux) > 8 else "")
                    + ". À corriger à la source, ou à retirer en le disant.")
    return sortie


def lancer(principal):
    """0 : calculé. 2 : données refusées. 3 : capabilité refusée."""
    try:
        sys.exit(principal() or 0)
    except Refus as e:
        print(f"REFUSÉ : {e}")
        sys.exit(2)
