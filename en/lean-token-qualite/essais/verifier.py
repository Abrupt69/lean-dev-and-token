#!/usr/bin/env python3
"""Compare les trois programmes à nos exemples, dont la réponse se calcule à la main, puis remet des fautes exprès dans une copie.
  verifier.py            tout
  verifier.py --essais   les exemples et les refus seulement
  verifier.py --fabriquer   réécrit les fichiers d'exemple"""
import math, os, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
ICI = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.environ.get("SCRIPTS_A_ESSAYER") or os.path.join(ICI, "..", "scripts")
sys.path.insert(0, SCRIPTS)
sys.dont_write_bytecode = True
import carte_capabilite as cc, pareto_trs as pt, rr as r_r
from lecture import Refus, lire, nombre

EX = os.path.join(ICI, "exemples")
bons = rates = 0


def verifie(nom, trouve, attendu, ecart=0.0):
    global bons, rates
    ok = trouve == attendu if ecart == 0 else abs(trouve - attendu) <= ecart
    bons += ok; rates += not ok
    if not ok:
        print(f"  RATÉ {nom} : trouvé {trouve}, attendu {attendu}")


def col(fichier, *noms):
    _, l = lire(os.path.join(EX, fichier))
    return [tuple(x[n] for n in noms) for _, x in l]


def refuse_de(nom, calcul, *args):
    try:
        calcul(*args)
        verifie(f"{nom} : refusé", False, True)
    except Refus as e:
        verifie(f"{nom} : refusé", True, True)
        return str(e)


def commande(prog, texte, *args, code, contient):
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "x.csv")
        open(f, "wb").write(texte if isinstance(texte, bytes) else texte.encode())
        s = subprocess.run([sys.executable, "-B", os.path.join(SCRIPTS, prog), *[f if a == "CSV" else a for a in args]],
                           capture_output=True, text=True, timeout=60)
    verifie(f"{prog} {args} code", s.returncode, code)
    verifie(f"{prog} {args} dit « {contient} »", contient in s.stdout, True)


def fabrique():
    """Nos exemples, inventés et construits pour que la réponse se calcule à la main. Aucune donnée d'ailleurs."""
    def csv_(tete, lignes):
        return "\n".join([tete, *(";".join(map(str, l)) for l in lignes)]) + "\n"
    f = {"pareto.csv": csv_("cause;nombre", [("bavure", 54), ("cote", 12), ("rayure", 96), ("manque", 6), ("choc", 30), ("autre", 2)]),
         "trs.csv": csv_(";".join(pt.COL_TRS), [(480, 120, 30, 576, 72), (240, 0, 60, 216, 54)]),
         # 98, 101, 100, 101, six fois : moyenne 100, écarts 3, 1, 1, 3, 1, 1...
         "carte_une_par_une.csv": csv_("mesure;valeur", enumerate([98, 101, 100, 101] * 6, 1))}
    # 25 groupes de 5, en centièmes de mm autour de 50 : moyennes 0, 1, -1, 2, -2 ; étendues 4, 6, 8, 6, 6
    lignes = []
    for g in range(25):
        m, d = (0, 1, -1, 2, -2)[g % 5], (2, 3, 4, 3, 3)[g % 5]
        lignes += [(g + 1, f"{50 + (m + x) / 100:.2f}".replace(".", ",")) for x in (1, -d, 0, d, -1)]
    f["carte_groupes.csv"] = csv_("prelevement;diametre", lignes)
    # mesure = 500 + pièce (-18 à 18) + opérateur (-4, 0, 4) + pièce x opérateur (c, -c, 0) + répétition (-1, 0, 1)
    for nom, c in (("rr_avec_interaction.csv", 3), ("rr_sans_interaction.csv", .5)):
        f[nom] = csv_("piece;operateur;mesure", [(i + 1, "ABC"[j], f"{500 + 2 * (2 * i - 9) + (-4, 0, 4)[j] + (-1) ** i * c * (1, -1, 0)[j] + e:g}")
                                                 for i in range(10) for e in (0, 1, -1) for j in range(3)])
    return f


def queue_exacte(f, d1, d2):
    """La même probabilité que p_fisher, par un autre chemin : somme exacte de la loi binomiale (d1 et d2 pairs)."""
    a, b, x = d2 // 2, d1 // 2, Fraction(d2) / (d2 + d1 * Fraction(f))
    n = a + b - 1
    return float(sum(math.comb(n, j) * x ** j * (1 - x) ** (n - j) for j in range(a, n + 1)))


def essais():
    for nom, texte in fabrique().items():
        verifie(f"{nom} est bien notre exemple", open(os.path.join(EX, nom), encoding="utf-8").read(), texte)
    # --- Pareto : 96, 54, 30, 12, 6, 2 sur 200
    t, tete = pt.pareto([(c, float(n)) for c, n in col("pareto.csv", "cause", "nombre")])
    verifie("pareto ordre", [x[0] for x in t], ["rayure", "bavure", "choc", "cote", "manque", "autre"])
    for x, p_, c in zip(t, (48, 27, 15, 6, 3, 1), (48, 75, 90, 96, 99, 100)):
        verifie("pareto %", x[2], p_, 1e-9); verifie("pareto cumul", x[3], c, 1e-9)
    verifie("pareto 80 %", tete, 3)
    verifie("pareto 80 % pile", pt.pareto([("a", 5), ("b", 3), ("c", 2)])[1], 2)
    verifie("pareto casse", pt.pareto([("Rayure", 1), ("rayure ", 2), ("choc", 1)])[0][0][:2], ("Rayure", 3))
    # --- TRS : poste 1 = 0,75 x 0,80 x 0,875 = 52,5 % ; les deux ensemble = (252 + 162) / 720 = 57,5 %
    postes = [tuple(nombre(v) for v in l) for l in col("trs.csv", *pt.COL_TRS)]
    for r, att in ((pt.trs(postes[:1]), (.75, .80, .875, .525, 480, 120, 72, 36)),
                   (pt.trs(postes), (600 / 720, 504 / 600, 414 / 504, .575, 720, 120, 96, 90))):
        for k, v in zip(("disponibilite", "performance", "qualite", "trs", "requis", "perte_arrets", "perte_cadence", "perte_rebuts"), att):
            verifie(f"trs {k}", r[k], v, 1e-9)
    # --- Carte une par une : étendue moyenne 45/23 ; d2 pour 2 mesures vaut 2 / racine de pi
    c = cc.carte([[nombre(v)] for v, in col("carte_une_par_une.csv", "valeur")])
    s = 45 / 23 * math.sqrt(math.pi) / 2
    for k, v in (("centre", 100), ("rbar", 45 / 23), ("sigma", s), ("haut", 100 + 3 * s), ("bas", 100 - 3 * s), ("r_bas", 0), ("r_haut", 3.267 * 45 / 23)):
        verifie(f"I-MR {k}", c[k], v, 2e-6)
    verifie("I-MR sans signal", c["signaux"], [])
    # --- Carte par groupes : centre 50, étendue moyenne 0,06 ; tolérance 49,88 à 50,10
    g = {}
    for k, v in col("carte_groupes.csv", "prelevement", "diametre"):
        g.setdefault(int(k), []).append(nombre(v))
    c = cc.carte(list(g.values()))
    s = .06 / 2.32592895
    for k, v in (("centre", 50), ("rbar", .06), ("sigma", s), ("haut", 50 + 3 * s / math.sqrt(5)), ("bas", 50 - 3 * s / math.sqrt(5)), ("r_bas", 0), ("r_haut", 2.115 * .06)):
        verifie(f"groupes {k}", c[k], v, 1e-7)
    verifie("groupes stables", c["signaux"], [])
    a, b = cc.capabilite(c["centre"], c["sigma"], 49.88, 50.10)
    verifie("Cp", a, .22 / 6 / s, 1e-6); verifie("Cpk", b, .10 / 3 / s, 1e-6)
    verifie("Cpk serré en bas", cc.capabilite(16, 2, 10, 24)[1], 1, 1e-12)
    verifie("Cpk un seul côté", cc.capabilite(16, 2, maxi=20), (None, 4 / 6))
    bas, haut = cc.marge95(1.0, 101)                      # 1,96 x racine(1/909 + 1/200) = 0,15308, à la main
    verifie("marge bas", bas, 1 - .15308, 2e-5); verifie("marge haut", haut, 1 + .15308, 2e-5)
    phi = lambda x: .5 * (1 + math.erf(x / math.sqrt(2)))
    for n, d2 in cc.D2.items():                           # d2 et d3 : leurs intégrales de définition ; D3 et D4 en découlent
        verifie(f"d2({n})", sum(1 - phi(x / 1000) ** n - (1 - phi(x / 1000)) ** n for x in range(-8000, 8001)) / 1000, d2, 1e-5)
        pas = [x / 20 for x in range(-120, 121)]
        P = [phi(x) for x in pas]
        # E(R²) = 2 x double intégrale, pour x < y, de 1 - F(y)^n - (1-F(x))^n + (F(y)-F(x))^n
        r2 = 2 * sum((1 - P[j] ** n - (1 - P[i]) ** n + (P[j] - P[i]) ** n) * (.5 if i == j else 1) for i in range(241) for j in range(i, 241)) / 400
        d3 = math.sqrt(r2 - d2 ** 2)
        verifie(f"D4({n})", 1 + 3 * d3 / d2, cc.D4[n], 3e-3); verifie(f"D3({n})", max(0, 1 - 3 * d3 / d2), cc.D3[n], 3e-3)
    # --- Les règles, une par une, sur une carte dont on fixe les limites
    fixe = lambda p, e=(): [q for _, q, _ in cc.signaux({"n": 1, "points": p, "etendues": list(e), "centre": 0, "bas": -3, "haut": 3, "r_bas": 0, "r_haut": 3})]
    verifie("règle 1", fixe([0, 3.1, 0]), ["hors limites"])
    verifie("règle étendue", fixe([0, 1], [3.5]), ["étendue hors limites"])
    verifie("règle 8", (len(fixe([1, 2] * 4)), len(fixe([1, 2] * 3 + [1]))), (1, 0))
    verifie("règle 6", (len(fixe([-2, -1, 0, 1, 2, 2.5])), len(fixe([-2, -1, 0, 1, 2, 2]))), (1, 0))
    refuse = lambda n, p, e: [x[2] for x in cc.signaux({"n": n, "points": p, "etendues": e, "centre": 0, "bas": -3, "haut": 3, "r_bas": 0, "r_haut": 3})]
    verifie("étendue de groupe refuse", refuse(5, [0, 1], [1, 3.5]), [True])
    verifie("étendue mobile à regarder", refuse(1, [0, 1], [3.5]), [False])
    verifie("tendance à regarder", refuse(5, [-2, -1, 0, 1, 2, 2.5], []), [False])
    verifie("hors limites et 8 de suite refusent", refuse(5, [3.1] + [1] * 7, []), [True, True])
    verifie("règle 6 descend", len(fixe([2.5, 2, 1, 0, -1, -2])), 1)
    # --- R&R : les carrés moyens se calculent à la main, d'après la façon dont les mesures sont construites
    def etude(f):
        return r_r.rr([(p, o, nombre(m)) for p, o, m in col(f, "piece", "operateur", "mesure")])
    x = etude("rr_avec_interaction.csv"); v = x["var"]    # carrés moyens : pièce 1320, opérateur 480, interaction 30, erreur 1
    for k, a in (("piece", 1320), ("operateur", 480), ("interaction", 30), ("erreur", 1)):
        verifie(f"rr avec, carré moyen {k}", x["ms"][k], a, 1e-8)
    for k, a in (("repetabilite", 1), ("interaction", 29 / 3), ("operateur", 15), ("reproductibilite", 74 / 3), ("rr", 77 / 3), ("piece", 430 / 3), ("total", 169)):
        verifie(f"rr avec, {k}", v[k], a, 1e-8)
    verifie("rr avec, gardé", x["garde"], True); verifie("rr avec, catégories", x["ndc"], 3)     # 1,41 x racine(430/77) = 3,33
    x = etude("rr_sans_interaction.csv"); v = x["var"]    # interaction 15/18, erreur 1 : fondues, 75/78
    e = 75 / 78
    for k, a in (("repetabilite", e), ("interaction", 0), ("operateur", (480 - e) / 30), ("piece", (1320 - e) / 9)):
        verifie(f"rr sans, {k}", v[k], a, 1e-8)
    verifie("rr sans, fondu", x["garde"], False); verifie("rr sans, p", x["p_interaction"], queue_exacte(Fraction(15, 18), 18, 60), 1e-9)
    for f_, d1, d2 in ((Fraction(1, 2), 2, 2), (Fraction(3), 4, 10), (Fraction(15, 18), 18, 60), (Fraction(5), 18, 60), (Fraction(30), 18, 60), (Fraction(9, 10), 8, 20)):
        a = queue_exacte(f_, d1, d2)
        verifie(f"p({f_}, {d1}, {d2})", r_r.p_fisher(float(f_), d1, d2), a, a * 1e-7)
    x = r_r.rr([(i, o, 10 * i + e) for i in range(5) for o in "AB" for e in (0, 1)])          # deux opérateurs identiques
    verifie("rr variance négative mise à zéro", (x["nuls"], x["var"]["operateur"]), (["opérateur"], 0))
    # --- Trous trouvés par les fautes automatiques : chiffres trop ronds, numéro du point, cas limites
    bas, haut = cc.marge95(2.0, 101)                      # 1,96 x racine(1/909 + 4/200) = 0,28470
    verifie("marge, Cpk de 2", (round(bas, 4), round(haut, 4)), (1.7153, 2.2847))
    avec = [(p, o, nombre(m)) for p, o, m in col("rr_avec_interaction.csv", "piece", "operateur", "mesure")]
    x = r_r.rr([(p, o, 2 * m) for p, o, m in avec])       # tout doublé : variances x 4, même p, mêmes catégories
    verifie("rr doublé, erreur", x["var"]["repetabilite"], 4, 1e-8); verifie("rr doublé, F", x["f_interaction"], 30, 1e-7)
    verifie("rr doublé, p", x["p_interaction"], queue_exacte(30, 18, 60), 1e-15); verifie("rr doublé, catégories", x["ndc"], 3)
    x = r_r.rr([(p, o, m + 2 * (2 * int(p) - 11)) for p, o, m in avec])                       # pièces deux fois plus écartées : 1,41 x 4,767 = 6,72
    verifie("rr pièces écartées, catégories", x["ndc"], 6)
    verifie("rr seuil", r_r.rr.__defaults__, (.05,)); verifie("seuils carte", (cc.POINTS_MINI, cc.VALEURS_MINI), (20, 50))
    verifie("p bornes", (r_r.p_fisher(0, 4, 6), r_r.p_fisher(math.inf, 4, 6)), (1, 0))
    dit = lambda n, p, e=(): cc.signaux({"n": n, "points": p, "etendues": list(e), "centre": 0, "bas": -3, "haut": 3, "r_bas": 1, "r_haut": 3})
    verifie("numéro du point", dit(1, [0, 3.1, 0]), [(2, "hors limites", True)])
    verifie("numéro, étendue mobile", dit(1, [0, 1, 0], [2, 3.5]), [(3, "étendue hors limites", False)])
    verifie("numéro, étendue de groupe", dit(5, [0, 1, 0], [2, 3.5, 2]), [(2, "étendue hors limites", True)])
    verifie("numéro, étendue trop petite", dit(5, [0, 1, 0], [2, 2, .5]), [(3, "étendue hors limites", True)])
    verifie("numéro, 8 de suite", dit(5, [0] + [1, 2] * 5), [(9, "8 points de suite du même côté", True)])
    verifie("numéro, 6 qui montent", dit(5, [0, -2, -1, 0, 1, 2, 2.5]), [(7, "6 points de suite qui montent ou descendent", False)])
    verifie("pile sur la limite", dit(5, [3, -3, 0], [1, 3, 1]), [])
    verifie("un point au centre coupe la suite", dit(5, [1, 2] * 3 + [1, 0, 1, 2] + [0] + [-1, -2] * 3 + [-1, 0, -1]), [])
    verifie("étendue de groupes de 2", dit(2, [0, 1, 0], [2, 3.5, 2]), [(2, "étendue hors limites", True)])
    verifie("tables complètes, 2 à 10", [list(t) for t in (cc.D2, cc.D3, cc.D4)], [list(range(2, 11))] * 3)
    x = r_r.rr([(p, o, 3 * o + e) for p in range(5) for o in (1, 2) for e in (0, 1)])         # pièces toutes pareilles
    verifie("rr pièces pareilles", (x["ndc"], x["nuls"], x["var"]["piece"]), (1, ["pièce"], 0))
    verifie("pareto, 79,5 % ne suffit pas", pt.pareto([("a", 795), ("b", 150), ("c", 55)])[1], 2)
    verifie("montée de 5 points, puis chute", dit(5, [0, 1, 2, 2.5, 2.8, -1]), [])
    verifie("petites variances, rien de négatif", r_r.rr([(p, o, m / 100) for p, o, m in avec])["nuls"], [])
    g7 = [[0, 1, 2, 3, 4, 5, 6], [0, 2, 4, 6, 8, 10, 14]] * 5                                  # groupes de 7 : étendues 6 et 14
    c = cc.carte(g7)
    verifie("groupes de 7, étendue basse", c["r_bas"], .76, 1e-9); verifie("groupes de 7, étendue haute", c["r_haut"], 19.24, 1e-9)
    verifie("deux points suffisent à tracer", cc.carte([[1], [2]])["rbar"], 1); refuse_de("un seul point", cc.carte, [[1]])
    petit = lambda ps, os_: [(p, o, p + 2 * o + e) for p in ps for o in os_ for e in (0, 1)]
    verifie("rr 2 pièces, 2 opérateurs", r_r.rr(petit((1, 5), (1, 2)))["ms"]["erreur"], .5, 1e-12)
    refuse_de("rr 1 pièce", r_r.rr, petit((1,), (1, 2))); refuse_de("rr 1 opérateur", r_r.rr, petit((1, 5), (1,)))
    refuse_de("rr sans variation", r_r.rr, [(p, o, p + o) for p in (1, 2, 3) for o in (1, 2) for _ in (0, 1)])
    x = r_r.rr([(p, o, p * o) for p in (1, 2, 3) for o in (1, 2) for _ in (0, 1)])            # répétitions identiques, mais interaction
    verifie("rr sans erreur", (x["p_interaction"], x["garde"], x["var"]["repetabilite"]), (0, True, 0))
    verifie("trs, un poste arrêté tout du long", pt.trs([(100, 100, 60, 0, 0), (100, 0, 60, 50, 0)])["trs"], .25, 1e-12)
    verifie("trs, tout au rebut", pt.trs([(100, 0, 60, 50, 50)])["trs"], 0)
    verifie("trs, moins d'une minute", pt.trs([(1, .5, 15, 1, 0)])["performance"], .5, 1e-12)
    for nom, l in (("requis nul", (0, 0, 1, 1, 0)), ("cycle nul", (10, 0, 0, 1, 0)), ("négatif", (10, -1, 1, 1, 0)), ("sans marche", (10, 10, 1, 1, 0)), ("sans pièce", (10, 0, 1, 0, 0))):
        refuse_de(f"trs {nom}", pt.trs, [l])
    verifie("trs, numéro du poste", (refuse_de("trs poste 2", pt.trs, [(10, 0, 1, 1, 0), (10, 11, 1, 1, 0)]) or "").startswith("poste 2"), True)
    verifie("pareto, cause à zéro", pt.pareto([("a", 5), ("b", 0)])[0][1][2:], (0, 100))
    verifie("pareto, petit total", pt.pareto([("a", .5)])[0][0][3], 100)
    refuse_de("pareto négatif", pt.pareto, [("a", 5), ("b", -1)]); refuse_de("pareto nul", pt.pareto, [("a", 0)]); refuse_de("pareto sans nom", pt.pareto, [("", 1)])
    # --- Lecture et refus
    for t, a in (("1 234,5", 1234.5), ("1234.5", 1234.5), ("-0,5", -.5), ("", None), ("n/a", None), ("1.234,5", None), ("nan", None), ("inf", None)):
        verifie(f"nombre « {t} »", nombre(t), a)
    bon = fabrique()["carte_groupes.csv"]
    derive = "".join(f"{g};50,{8 + x:02d}\n" for g in range(26, 31) for x in (1, 3, 0, 5, 2))     # cinq groupes décalés
    carte = ("carte_capabilite.py", "CSV", "--valeur", "diametre", "--groupe", "prelevement", "--mini", "49.88", "--maxi", "50.10")
    def cde(prog, texte, code, contient, *args):
        commande(prog, texte, *args, code=code, contient=contient)
    cde(carte[0], bon, 0, "1.421 / 1.292", *carte[1:])
    cde(carte[0], bon + derive, 3, "Cp/Cpk REFUSÉ", *carte[1:])
    cde(carte[0], "".join(l + "\n" for l in bon.splitlines()[:96]), 3, "19 points seulement", *carte[1:])
    cde(carte[0], "".join(l + "\n" for l in bon.splitlines()[:101]), 0, "1.421 / 1.292", *carte[1:])        # 20 groupes : assez
    cde(carte[0], bon.rsplit("\n", 2)[0] + "\n", 2, "taille différente", *carte[1:])
    cde(carte[0], bon.replace("50,02", "", 1), 2, "vide(s)", *carte[1:])
    cde(carte[0], bon + "1;50\n", 2, "revient plus loin", *carte[1:])
    cde(carte[0], "v\n" + "5\n" * 30, 2, "aucune variation", "CSV", "--valeur", "v")
    cde("pareto_trs.py", "cause\nchoc\nchoc\nrayure\n", 0, "66.67 %", "pareto", "CSV")
    cde("pareto_trs.py", "Cause;n\nchoc;\n".encode("cp1252"), 2, "colonne absente", "pareto", "CSV")
    tete_trs = ";".join(pt.COL_TRS) + "\n"
    cde("pareto_trs.py", tete_trs + "420;430;1;10;0\n", 2, "d'arrêt", "trs", "CSV")
    cde("pareto_trs.py", tete_trs + "420;0;1;10;11\n", 2, "rebuts pour", "trs", "CSV")
    cde("pareto_trs.py", tete_trs + "10;0;60;20;0\n", 0, "au-dessus de 100 %", "trs", "CSV")
    sans = fabrique()["rr_sans_interaction.csv"]
    cde("rr.py", sans, 0, f"{600 * math.sqrt(e + (480 - e) / 30) / 100:.2f}", "CSV", "--tolerance", "100")
    cde("rr.py", sans.rsplit("\n", 2)[0] + "\n", 2, "étude incomplète", "CSV")
    cde("rr.py", "\n".join([l for l in sans.splitlines() if ";B;" not in l and ";C;" not in l]), 2, "opérateur(s)", "CSV")
    cde("pareto_trs.py", 'cause,n\nchoc,"1,234"\n', 2, "deux façons", "pareto", "CSV", "--quantite", "n")
    cde("rr.py", "piece,operateur,mesure\n1,A,1,5\n", 2, "4 case(s) au lieu de 3", "CSV")

    # --- Trouvé en jouant l'utilisateur : fichiers sortis d'Excel, virgule dans la commande, conclusions fausses
    cde("rr.py", sans, 0, f"{600 * math.sqrt(e + (480 - e) / 30) / 99.5:.2f}", "CSV", "--tolerance", "99,5")
    cde(carte[0], bon, 0, "1.421 / 1.292", *[x.replace("49.88", "49,88").replace("50.10", "50,10") for x in carte[1:]])
    trois = "cause;nombre\nrayure;70\nbavure;20\nchoc;10\n"
    n_ = ("pareto", "CSV", "--quantite", "nombre")
    cde("pareto_trs.py", trois.replace("\n", ";;\n"), 0, "2 cause(s) sur 3", *n_)               # colonnes vides à droite
    cde("pareto_trs.py", trois.replace("\n", ";;\n").replace("20;;", "20;;note"), 2, "tous différents", *n_)      # pas vides : on ne jette rien
    cde("pareto_trs.py", "sep=;\n" + trois, 0, "2 cause(s) sur 3", *n_)
    cde("pareto_trs.py", "sep=;\n" + trois.replace("20", ""), 2, "ligne 4, nombre", *n_)          # le bon numéro de ligne
    cde("pareto_trs.py", trois.replace(";", "\t").encode("utf-16"), 0, "2 cause(s) sur 3", *n_)   # « Texte Unicode » d'Excel
    cde("pareto_trs.py", "cause,nombre,\nchoc,1,5\nrayure,2,5\n", 2, "n'a pas de nom", *n_)        # lu « 1 » et « 2 » avant
    for x, v in (("98 101", 98101.0), ("12 34", None), ("9,98 10,01", None), ("1_000", None), ("1 234 567,5", 1234567.5), ("1\u202f234", 1234.0), ("-3,2", -3.2), ("1e-3", .001), ("nan", None), ("", None)):
        verifie(f"nombre lu {x!r}", nombre(x), v)
    cde("pareto_trs.py", "cause;nombre\n\"" + "x" * 140000 + "\";3\n", 2, "REFUSÉ", *n_)
    verifie("rr, répétitions identiques", "identiques" in (refuse_de("rr identique", r_r.rr, [(p, o, p * .1 + .1 * (o == "B")) for p in range(1, 6) for o in "AB" for _ in range(3)]) or ""), True)
    for q, net in (((70, 20, 10), True), ((50, 30, 20), True), ((36, 33, 31), False), ((50, 20, 15, 10, 5), True), ((22, 21, 20, 19, 18), False)):
        verifie(f"pareto net {q}", pt.net(pt.pareto([(str(i), x) for i, x in enumerate(q)])[0]), net)
    cde("pareto_trs.py", "cause;nombre\na;36\nb;33\nc;31\n", 0, "Pas de Pareto net", *n_)
    verifie("trs, pièces sur une machine arrêtée", "arrêtée" in (refuse_de("trs arrêté avec pièces", pt.trs, [(480, 60, 30, 700, 10), (480, 480, 30, 100, 0)]) or ""), True)


FAUTES = [  # (programme, juste, faux, ce qu'elle imite)
    ("pareto_trs.py", "key=lambda x: -x[1]", "key=lambda x: x[1]", "Pareto trié à l'envers"),
    ("pareto_trs.py", '"trs": utile / requis', '"trs": utile / marche', "TRS sur le temps de marche"),
    ("pareto_trs.py", "utile += c * (p - b) / 60", "utile += c * p / 60", "rebuts oubliés"),
    ("carte_capabilite.py", "2: 1.128379", "2: 1.693", "mauvais d2"),
    ("carte_capabilite.py", "sigma = rbar / D2[k]", "sigma = st.stdev([x for g in groupes for x in g])", "écart type global au lieu du court terme"),
    ("carte_capabilite.py", "min(x for x in (cpl, cpu)", "max(x for x in (cpl, cpu)", "Cpk du bon côté seulement"),
    ("carte_capabilite.py", "    if not stable:\n", "    if False:\n", "Cpk donné sur un processus instable"),
    ("carte_capabilite.py", "if suite == 8:", "if suite == 80:", "règle des 8 points coupée"),
    ("rr.py", "inter = max(0.0, (ref - e) / n)", "inter = 0.0", "interaction oubliée"),
    ("rr.py", "(so / do - ref) / (a * n)", "(so / do - ref) / (b * n)", "pièces et opérateurs échangés"),
    ("rr.py", "e = ref = (se + si) / (de + di)", "e = ref = se / de", "interaction non fondue"),
    ("rr.py", "garde = p_inter < alpha", "garde = p_inter > alpha", "test à l'envers"),
    ("lecture.py", "    if faux:\n", "    if False:\n", "case vide acceptée"),
    ("pareto_trs.py", "if a == r and p > 0:", "if False:", "pièces sur une machine arrêtée acceptées"),
    ("pareto_trs.py", ">= 150 / len(lignes)", ">= 300 / len(lignes)", "Pareto net jamais reconnu"),
    ("lecture.py", "    if not colonnes[-1]:", "    if False:", "décimales perdues dans une colonne sans nom"),
    ("lecture.py", "(lect.line_num + saut, r)", "(lect.line_num, r)", "numéro de ligne décalé"),
]


def une_faute(faute):
    prog, juste, faux, nom = faute
    with tempfile.TemporaryDirectory() as d:
        for f in os.listdir(SCRIPTS):
            if f.endswith(".py"):
                shutil.copy(os.path.join(SCRIPTS, f), d)
        t = open(os.path.join(d, prog), encoding="utf-8").read()
        assert t.count(juste) == 1, f"faute « {nom} » : le texte à changer n'est plus là une seule fois"
        open(os.path.join(d, prog), "w", encoding="utf-8").write(t.replace(juste, faux))
        s = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--essais"], capture_output=True, text=True,
                           env={**os.environ, "SCRIPTS_A_ESSAYER": d}, timeout=300)
    return s.returncode == 1 and "RATÉ" in s.stdout


def fautes():
    with ThreadPoolExecutor(4) as quatre:       # chaque faute a son dossier : elles ne se gênent pas
        resultats = list(quatre.map(une_faute, FAUTES))
    for (prog, _, _, nom), vue in zip(FAUTES, resultats):
        print(f"  {'vue    ' if vue else 'PAS VUE'} {prog:<22}{nom}")
    return sum(resultats)


def refus_simules(centre, essais=4000):
    """Part des processus refusés sur 25 points tirés au hasard, si la moyenne se décale de « centre » écarts types à mi-chemin."""
    h = random.Random(1)
    return [100 * sum(any(x[2] for x in cc.carte([[h.gauss(centre * (i > 12), 1) for _ in range(n)] for i in range(25)])["signaux"]) for _ in range(essais)) / essais for n in (1, 5)]


if __name__ == "__main__":
    if "--fabriquer" in sys.argv:
        for nom, texte in fabrique().items():
            open(os.path.join(EX, nom), "w", encoding="utf-8").write(texte)
        sys.exit()
    essais()
    print(f"Exemples et refus : {bons} bons, {rates} ratés")
    if "--essais" in sys.argv or rates:
        sys.exit(rates > 0)
    v = fautes()
    print(f"Fautes remises exprès : {v} vues sur {len(FAUTES)}")
    for centre, nom in ((0, "stable, refusé à tort"), (1, "décalé de 1 écart type, refusé avec raison"), (2, "décalé de 2 écarts types, refusé avec raison")):
        a, b = refus_simules(centre)
        print(f"Processus {nom} (25 points) : {a:.0f} % valeurs une par une, {b:.0f} % groupes de 5")
    sys.exit(v < len(FAUTES))
