"""liens.py : qui dépend de qui dans un projet, et donc quels essais relancer.

Le principe, en trois phrases :
  1. Chaque fichier DÉCLARE des noms (types C#, fonctions PHP) et en EMPLOIE d'autres : employer un nom, c'est dépendre
     du fichier qui le déclare. S'y ajoutent les liens écrits (import, require, nom de fichier dans un texte).
  2. Depuis un fichier changé, on remonte tous ceux qui en dépendent, de proche en proche, jusqu'aux essais.
  3. Un lien en trop ne coûte que du temps ; un lien oublié cache une faute. Au moindre doute : TOUT.
"""
import fnmatch, json, os, re
from collections import defaultdict

CODE = {".cs": "cs", ".ts": "ts", ".php": "php"}
ANNEXES = {".html", ".css", ".scss", ".js", ".sql", ".md"}   # suivies par leur nom, écrit quelque part dans le code
# Du code que je ne sais pas lire, et le langage dont il emploie les noms : si un lien passe par là, on relance tout.
OPAQUES = {".razor": "cs", ".cshtml": "cs", ".vb": "cs", ".fs": "cs", ".tsx": "ts", ".jsx": "ts", ".mjs": "ts", ".cjs": "ts", ".mts": "ts", ".cts": "ts",
           ".phtml": "php", ".inc": "php", ".twig": "php", ".tpl": "php"}
# Un changement ici peut toucher n'importe quoi : on relance tout.
CONFIG = re.compile(r"(^|/)(\.env[^/]*|config[^/]*\.php|[^/]*\.config\.[^/]+|[^/]*\.d\.ts|tsconfig[^/]*|environment[^/]*\.ts)$", re.I)
SCHEMA = re.compile(r"\b(create|alter|drop|truncate|grant)\b", re.I)
MOT = re.compile(r"[^\W\d]\w*")
SCHEMA_CODE = re.compile(r"\b(create|alter|drop)\s+(or\s+replace\s+|unique\s+|temporary\s+)*(table|index|view|function|procedure|trigger|type|schema|sequence)\b", re.I)
MIGRATION = re.compile(r":\s*Migration\b|\bmigrationBuilder\b")
NOM_FICHIER = re.compile(r"[\w.-]+\.(?:php|html|css|scss|js|sql|md|cs|ts)\b")
# Lit tout un dossier, sans nommer les fichiers.
LIT_DOSSIER = re.compile(r"\bDirectory\.(?:Get|Enumerate)|\.(?:Get|Enumerate)Files\(|\bscandir\s*\(|\bglob\s*\(|\breaddir|\bopendir\s*\(|DirectoryIterator|\bimport\.meta\.glob")
LANCEUR = re.compile(r"(^|/)tests/lancer\.php$")            # il charge tout avant les essais PHP : s'il est touché, tout l'est


class Fichier:
    def __init__(self, chemin, versions):
        self.chemin, self.versions = chemin, versions      # le contenu, suivi de l'ancien si le fichier a changé
        self.texte = "\n".join(versions)
        self.genre = CODE.get(os.path.splitext(chemin)[1], "annexe")
        self.projet = None          # le .csproj du fichier (C# seulement)
        self.declare = set()        # noms que ce fichier fournit
        self.bases = set()          # ce que ses types prolongent (« class A : I »)
        self.emploie = set()        # tous les mots qu'il contient
        self.vers = set()           # fichiers dont il dépend par un lien écrit
        self.vu_par_tous = False    # tout ce qui peut le voir en dépend (sans avoir à le nommer)
        self.essai = False          # contient des essais
        self.aide_essai = False     # dans un projet d'essais, mais sans essai reconnu


# ---------------------------------------------------------------- C#
TYPE_CS = re.compile(r"\b(?:class|struct|interface|enum|record(?:\s+(?:class|struct))?)\s+([^\W\d]\w*)([^{;]*)")
DELEGUE_CS = re.compile(r"\bdelegate\s+[\w<>\[\],.? ]+?\s(\w+)\s*[(<]")
EXTENSION_CS = re.compile(r"\b(\w+)\s*(?:<[^<>()]*>)?\s*\(\s*(?:\[[^\]]*\]\s*)?this\s")
ESSAI_CS = re.compile(r"\[\s*(?:\w+\s*\([^\]]*\)\s*,\s*)?(Fact|Theory|Test|TestCase|TestMethod)\b")
# Le programme se fouille lui-même : les liens ne sont pas écrits.
REFLEXION_CS = re.compile(r"\.GetTypes\(|DefinedTypes|ExportedTypes|FromAssembl|GetExecutingAssembly|GetEntryAssembly|GetCallingAssembly|AppDomain"
                          r"|Activator\.|Type\.GetType|Assembly\.Load|AssemblyOf|AddApplicationPart|AddAutoMapper|AddMediatR|AddMaps|\.Scan\(|DependencyContext|\.Assembly\b(?!\s*\.\s*GetManifestResource)")
FOUILLE_PARTOUT_CS = re.compile(r"AppDomain|Assembly\.Load|GetEntryAssembly|GetCallingAssembly|Type\.GetType|DependencyContext")   # même les projets qu'il ne voit pas
DEMARRAGE_CS = re.compile(r"\b(CreateBuilder|CreateSlimBuilder|CreateDefaultBuilder|CreateApplicationBuilder|WebHost)\b")
# Méthodes appelées par le langage sans être écrites (foreach, await, « from x in … »).
INVISIBLES_CS = {"GetEnumerator", "GetAsyncEnumerator", "GetAwaiter", "Deconstruct", "Add", "Select", "SelectMany", "Where", "OrderBy", "ThenBy",
                 "GroupBy", "Join", "GroupJoin", "OrderByDescending", "ThenByDescending", "Cast"}


def lire_cs(f):
    f.emploie = set(MOT.findall(f.texte))
    if re.search(r"\[\s*(DbContext|Migration)\s*\(", f.texte): f.emploie = set()       # copie du modèle, écrite par Entity Framework : elle nomme tout sans rien faire
    if os.path.basename(f.chemin) == "Program.cs": f.declare.add("Program")      # souvent déclaré tout seul par .NET
    for nom, suite in TYPE_CS.findall(f.texte):
        f.declare.add(nom)
        while (court := re.sub(r"\([^()]*\)", "", suite)) != suite: suite = court     # enlève les paramètres
        # « class A : I » : qui emploie l'interface I peut recevoir un A sans le nommer.
        if ":" in suite: f.bases |= set(MOT.findall(suite.split(":", 1)[1]))
    f.declare |= set(DELEGUE_CS.findall(f.texte))
    ajouts = set(EXTENSION_CS.findall(f.texte)); f.declare |= ajouts
    f.essai = bool(ESSAI_CS.search(f.texte))
    f.vu_par_tous = bool(ajouts & INVISIBLES_CS or re.search(r"^\s*global\s+using|\[\s*(assembly|module)\s*:|ModuleInitializer|\[\s*(?:CollectionDefinition|SetUpFixture)\b|\bextension\s*[(<]", f.texte, re.M))


# ---------------------------------------------------------------- PHP
A_CACHER_PHP = re.compile(r"/\*.*?\*/|//.*?(?=\n|\?>|$)|\#(?!\[).*?(?=\n|\?>|$)|'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\""
                          r"|<<<\s*(['\"]?)(\w+)\1\n.*?\n\s*\2\b|\?>.*?(?:<\?php|<\?=|\Z)", re.S)
# require __DIR__ . '/prix.php'; : le seul cas qu'on sait suivre exactement
INCLUT_SIMPLE_PHP = re.compile(r"\b(?:require|include)(?:_once)?\b\s*\(?\s*((?:__DIR__|dirname\(\s*__(?:DIR|FILE)__\s*\))\s*\.\s*)?(['\"])([^'\"$]*\.php)\2\s*\)?\s*(?=;|\?>)")
INCLUT_PHP = re.compile(r"\b(?:require|include)(?:_once)?\b\s*\(?([^;]*);")
DECLARATION_PHP = re.compile(r"\s*($|declare\b|namespace\b|use\b|const\b|define\s*\(|function\b|abstract\b|final\b|readonly\b|class\b|interface\b|trait\b|enum\b|#\[)", re.I)
DYNAMIQUE_PHP = re.compile(r"\bcall_user_func|\bnew\s+\$|\$\$|\bReflection|\beval\s*\(|::\$\w+\s*\(|\bis_callable\b")


def premier_niveau(texte):
    """Le texte sans ce qui est entre accolades."""
    sortie, niveau = [], 0
    for morceau in re.split(r"([{}])", texte):
        if morceau == "{":
            niveau += 1
            if niveau == 1: sortie.append("{};")
        elif morceau == "}": niveau = max(0, niveau - 1)
        elif niveau == 0: sortie.append(morceau)
    return "".join(sortie)


def lire_php(f):
    f.reste = INCLUT_SIMPLE_PHP.sub(" ", f.texte)
    f.emploie = {m.lower() for m in MOT.findall(f.reste)}           # PHP ne distingue pas PRIX() de prix()
    f.sage = all([version_php(f, t) for t in f.versions]) and bool(f.declare)


def version_php(f, texte):
    """Relève les noms déclarés. Rend True si le fichier est « sage » : il ne fait que déclarer,
    donc l'inclure ne change rien tant qu'on n'emploie pas un de ses noms."""
    debut, _, corps = texte.partition("<?php")
    html = bool(debut.strip())
    def cache(m):
        nonlocal html
        if m.group().startswith("?>"):
            html = html or bool(re.sub(r"^\?>|<\?(php|=)$", "", m.group()).strip()); return " ; echo "
        return " " if m.group()[0] in "/#" else "''"
    haut = premier_niveau(A_CACHER_PHP.sub(cache, corps))
    for nom, suite in re.findall(r"\b(?:class|interface|trait|enum)\s+(\w+)([^{;]*)", haut, re.I):
        f.declare.add(nom.lower()); f.bases |= {m.lower() for m in MOT.findall(suite)}
    f.declare |= {n.lower() for n in re.findall(r"\bfunction\s+&?(\w+)", haut, re.I)}
    # « const A = 1, B = 2; » : les deux
    f.declare |= {n.lower() for x in haut.split(";") if re.match(r"\s*const\b", x) for n in re.findall(r"(\w+)\s*=(?![=>])", x)} | {n.lower() for n in re.findall(r"\bdefine\s*\(\s*['\"](\w+)", texte)}
    return not html and not INCLUT_PHP.search(haut) and all(DECLARATION_PHP.match(x) for x in haut.split(";"))


def relier_php(f, fichiers):
    """Suit les require/include. Rend True si l'un d'eux est calculé en route."""
    for debut, _, nom in INCLUT_SIMPLE_PHP.findall(f.texte):
        dossier = os.path.dirname(f.chemin)
        if "dirname" in debut and "__DIR__" in debut: dossier = os.path.dirname(dossier)
        cible = os.path.normpath(os.path.join(dossier, nom.lstrip("/")))
        cibles = [cible] if cible in fichiers else [c for c in fichiers if os.path.basename(c) == os.path.basename(nom)]
        f.vers |= {c for c in cibles if not fichiers[c].sage}
    sans_commentaires = A_CACHER_PHP.sub(lambda m: " " if m.group()[0] in "/#" else m.group(), f.reste)
    return bool(INCLUT_PHP.search(sans_commentaires))


# ---------------------------------------------------------------- TypeScript
IMPORT_TS = re.compile(r"(?:\bfrom|\bimport|\brequire\s*\(|\bimport\s*\()\s*(['\"`])([^'\"`]+)\1")
IMPORT_CALCULE_TS = re.compile(r"\bimport\s*\(\s*(?!\s*['\"])|import\.meta\.glob|\brequire\s*\(\s*(?!['\"])")


def relier_ts(f, fichiers, paquets):
    """Suit les import. Rend True si l'un d'eux reste introuvable."""
    doute = bool(IMPORT_CALCULE_TS.search(f.texte))
    for _, nom in IMPORT_TS.findall(f.texte):
        if nom.startswith("."):
            base = os.path.normpath(os.path.join(os.path.dirname(f.chemin), nom)); sans = re.sub(r"\.js$", "", base)
            cible = next((c for c in (base, base + ".ts", sans + ".ts", base + "/index.ts") if c in fichiers), None)
            if cible: f.vers.add(cible)
            else: doute = True
        elif not nom.startswith("node:") and not any(nom == p or nom.startswith(p + "/") for p in paquets): doute = True   # raccourci de tsconfig ?
    return doute


# ---------------------------------------------------------------- l'ensemble
class Projet:
    def __init__(self, textes, avant=None):
        """textes : chemin → contenu (None si on ne lit pas ce fichier). avant : ancien contenu des fichiers changés.
        L'ancien texte est ajouté au nouveau : un lien qui vient de disparaître compte encore."""
        avant = avant or {}
        self.fichiers = {c: Fichier(c, [t or ""] + ([avant[c]] if avant.get(c) else [])) for c, t in textes.items()
                         if os.path.splitext(c)[1] in CODE or os.path.splitext(c)[1] in ANNEXES}
        self.csproj = {c: textes[c] or "" for c in textes if c.endswith(".csproj")}
        self.communs = {c: textes[c] or "" for c in textes if c.endswith((".props", ".targets"))}      # réglages partagés entre projets C#
        self.opaques = {c: textes[c] or "" for c in textes if os.path.splitext(c)[1] in OPAQUES}
        self.prepare = self.preparation(textes)
        self.paquets = set(re.findall(r'"((?:@[\w.-]+/)?[\w.-]+)"\s*:', "".join(t or "" for c, t in textes.items() if os.path.basename(c) == "package.json")))
        self.essais_perdus = set()             # [Fact] écrits dans un projet que « dotnet test » ne lance pas
        self.cs(); self.php(); self.ts(); self.noms_ecrits(); self.par_le_reseau(); self.renverse()

    def cs(self):
        liens_ecrits = lambda t: {x.strip() for r in re.findall(r"<ProjectReference\b[^>]*?\bInclude\s*=\s*[\"']([^\"']+)", t) for x in r.split(";")}
        refs = {c: {os.path.normpath(os.path.join(os.path.dirname(c), r.replace("\\", "/"))) for r in liens_ecrits(t)} for c, t in self.csproj.items()}
        def voit(c, vus):
            if c not in vus: vus.add(c); [voit(r, vus) for r in refs.get(c, ())]
            return vus
        self.voit = {c: voit(c, set()) for c in self.csproj}                # projets visibles, de proche en proche
        # Le paquet qui fait un projet d'essais peut être demandé dans un Directory.Build.props posé au-dessus.
        marque = re.compile(r"PackageReference[^>]*Microsoft\.NET\.Test\.Sdk|<IsTestProject>\s*true|MSTest\.Sdk|PackageReference[^>]*(xunit\.v3|TUnit)\b", re.I)
        au_dessus = lambda c: "".join(t for p, t in self.communs.items() if not os.path.basename(p).startswith("Directory.") or c.startswith(os.path.dirname(p) + "/" * bool(os.path.dirname(p))))
        # Fichiers pris ailleurs, analyseurs branchés à la compilation, lien que je ne sais pas suivre : les limites entre projets ne tiennent plus.
        partout = "".join([*self.csproj.values(), *self.communs.values()])
        self.sans_murs = bool(re.search(r"<Compile\s+Include=|OutputItemType|<HintPath>|\.projitems", partout)) or any(liens_ecrits(t) for t in self.communs.values()) or any(r not in self.csproj for v in refs.values() for r in v)
        # <Using Include="A.B" Static="true" /> : tout le monde emploie B sans l'écrire.
        sans_nommer = {m for u in re.findall(r"<Using\b[^>]*(?:Static|Alias)[^>]*>", partout) for m in MOT.findall(u)}
        for f in self.genre("cs"):
            d = os.path.dirname(f.chemin)
            while f.projet is None:
                f.projet = next((c for c in self.csproj if os.path.dirname(c) == d), None)
                if not d: break
                d = os.path.dirname(d)
            lire_cs(f); f.vu_par_tous |= bool(f.declare & sans_nommer)
        avec_essais = {f.projet for f in self.genre("cs") if f.essai}
        self.projets_essais = {c for c, t in self.csproj.items() if (marque.search(t) or c in avec_essais and marque.search(au_dessus(c))) and not re.search(r"<IsTestProject>\s*false", t, re.I)}
        for f in self.genre("cs"):
            if f.essai and f.projet not in self.projets_essais: self.essais_perdus.add(f.chemin)
            f.essai = f.essai and f.projet in self.projets_essais; f.aide_essai = f.projet in self.projets_essais and not f.essai
        for f in self.genre("cs"):
            if REFLEXION_CS.search(f.texte): f.vers |= {g.chemin for g in self.genre("cs") if FOUILLE_PARTOUT_CS.search(f.texte) or self.visible(g, f)}
            elif DEMARRAGE_CS.search(f.texte): f.vers |= {g.chemin for g in self.genre("cs") if g.projet == f.projet}   # points d'entrée trouvés par le serveur
            if re.search(r"\bWebApplicationFactory\b|\bTestServer\b", f.texte): f.vers |= {g.chemin for g in self.genre("cs") if DEMARRAGE_CS.search(g.texte) and self.visible(g, f)}
            if f.essai: f.vers |= {g.chemin for g in self.genre("cs") if g.aide_essai and g.projet == f.projet}

    def php(self):
        tous = {f.chemin: f for f in self.genre("php")}
        for f in tous.values():
            f.essai = "tests/cas/" in "/" + f.chemin or f.chemin.endswith("Test.php"); lire_php(f)
        ecrits = set().union(*(NOM_FICHIER.findall(f.texte) for f in tous.values())) if tous else set()
        # Pages du site qu'aucun texte ne nomme : seul un nom calculé peut les atteindre.
        self.anonymes = anonymes = {c for c, f in tous.items() if not f.essai and os.path.basename(c) not in ecrits}
        site = {c for c, f in tous.items() if not f.essai}
        for f in tous.values():
            calcule = relier_php(f, tous)
            if LANCEUR.search(f.chemin):                     # il choisit les essais par leur nom : c'est son métier
                motifs = [m.lstrip("./") for m in re.findall(r"glob\s*\([^)]*?['\"]([^'\"]*\*[^'\"]*)", f.texte) if "cas/" not in m]     # mais il peut charger tout « lib/*.php »
                f.vers |= {c for c in site if not tous[c].sage and any(fnmatch.fnmatch(c, "*" + m) for m in motifs)}; continue
            if calcule: f.vers |= anonymes
            if "spl_autoload_register" not in f.texte and self.nom_calcule(f, "php"): f.vers |= site
            appels = set(re.findall(r"(?<![\w>$:])\$(\w+)\s*\(", f.texte))
            connus = set(re.findall(r"\$(\w+)\s*=\s*(?:static\s+)?(?:function|fn)\b", f.texte)) | set(re.findall(r"(?:callable|Closure)\s+\$(\w+)", f.texte))
            if DYNAMIQUE_PHP.search(f.texte) or appels - connus: f.vers |= site                # fonction choisie en route

    def ts(self):
        tous = {f.chemin: f for f in self.genre("ts")}
        for f in tous.values():
            f.essai = bool(re.search(r"\.(spec|test)\.ts$", f.chemin))
            if relier_ts(f, tous, self.paquets): f.vers |= {c for c, g in self.fichiers.items() if g.genre in ("ts", "annexe")}

    @staticmethod
    def preparation(textes):
        """Les fichiers TypeScript chargés avant chaque essai d'écran (setupFiles…) : aucun essai ne les nomme."""
        def noms(x, dans=False):
            if isinstance(x, dict): return set().union(*(noms(v, dans or k == "test") for k, v in x.items()))
            if isinstance(x, list): return set().union(*(noms(v, dans) for v in x))
            return {x} if dans and isinstance(x, str) else set()
        trouves = set()
        for c, t in textes.items():
            if not t or not re.search(r"(^|/)(angular\.json|(vitest|jest)[^/]*\.config\.[^/]+)$", c): continue
            try: n = noms(json.loads(t))
            except ValueError: n = set(re.findall(r"['\"`]([^'\"`*]+\.[mc]?[jt]s)['\"`]", t))
            n = {re.sub(r"^<rootDir>/", "", x) for x in n if re.search(r"\.[mc]?[jt]s$", x) and "*" not in x}
            trouves |= {f for f in textes for x in n if f == os.path.normpath(os.path.join(os.path.dirname(c), x)) or os.path.basename(f) == os.path.basename(x)}
        return trouves

    def noms_ecrits(self):
        """Pages, styles, requêtes, documents : celui qui écrit leur nom complet en dépend."""
        ecrit = defaultdict(set)
        for f in self.fichiers.values():
            for nom in set(NOM_FICHIER.findall(f.reste if f.genre == "php" else f.texte)): ecrit[nom].add(f)
        for a in self.fichiers.values():
            for f in ecrit[os.path.basename(a.chemin)]:
                if f is not a: f.vers.add(a.chemin)
        for f in self.fichiers.values():
            if f.genre != "annexe" and LIT_DOSSIER.search(f.texte) and not LANCEUR.search(f.chemin):
                f.vers |= {c for c, a in self.fichiers.items() if a.genre == "annexe" or not a.essai and (f.essai or f.aide_essai or a.genre == f.genre == "php")}
        for ext in ("html", "css", "scss", "js", "sql", "md", "cs", "ts"):                                # « $nom.sql » : on ne sait pas lequel
            for f in self.fichiers.values():
                if f.genre != "annexe" and self.nom_calcule(f, ext): f.vers |= {a for a in self.fichiers if a.endswith("." + ext)}

    def par_le_reseau(self):
        """Un essai qui parle à une adresse locale, ou lance un programme, passe par tout le code sans le nommer."""
        for f in self.fichiers.values():
            if (f.essai or f.aide_essai or re.search(r"(^|/)tests?/", f.chemin)) and re.search(r"localhost|127\.0\.0\.1|\bProcess\.Start\b|\bcurl_init\b|\bfsockopen\b|\bproc_open\b|\bshell_exec\b", f.texte):
                f.vers |= {g.chemin for g in self.fichiers.values() if not g.essai}

    @staticmethod
    def nom_calcule(f, ext): return bool(re.search(r"(?:[\"'`}*]|\$\w+)\." + ext + r"\b", f.texte))

    def genre(self, g): return [f for f in self.fichiers.values() if f.genre == g]

    def visible(self, declare, emploie):
        """Le second fichier peut-il voir les noms du premier ?"""
        if declare.genre != emploie.genre: return False
        return declare.genre != "cs" or self.sans_murs or emploie.projet is None or declare.projet in self.voit.get(emploie.projet, ())

    def renverse(self):
        self.employeurs = defaultdict(set); self.dependants = defaultdict(set)
        for f in self.fichiers.values():
            for mot in f.emploie: self.employeurs[mot].add(f)
            for c in f.vers: self.dependants[c].add(f.chemin)
        connus = set().union(*(f.declare for f in self.fichiers.values()))
        for f in self.fichiers.values(): f.declare |= f.bases & connus

    def opaque(self, touches):
        """Le premier fichier de code illisible pour moi qui emploie un des fichiers touchés, ou None."""
        for c, t in self.opaques.items():
            mots = {m.lower() for m in MOT.findall(t)}; genre = OPAQUES[os.path.splitext(c)[1]]
            for x in touches:
                f = self.fichiers[x]; nom = os.path.basename(x)
                if f.genre == genre and {n.lower() for n in f.declare} & mots or nom in t or genre == "ts" == f.genre and re.search(r"/" + re.escape(nom[:-3]) + r"\b", t): return c

    def touches(self, changes):
        """Tous les fichiers qui dépendent, de près ou de loin, des fichiers changés (eux compris)."""
        vus, reste = set(), [c for c in changes if c in self.fichiers]
        while reste:
            c = reste.pop()
            if c in vus: continue
            vus.add(c); f = self.fichiers[c]
            suite = set(self.dependants[c])
            if f.vu_par_tous: suite |= {g.chemin for g in self.genre(f.genre) if self.visible(f, g)}
            for nom in f.declare: suite |= {g.chemin for g in self.employeurs[nom] if self.visible(f, g)}
            reste += suite - vus
        return vus


def choisir(textes, changes, avant=None, nouveaux=(), supprimes=(), base=()):
    """base : les fichiers SQL joués pour fabriquer la base d'essai. Rend (raison de tout lancer ou None, projet, ensemble des fichiers d'essais à lancer)."""
    p = Projet(textes, avant)
    if supprimes: return f"fichier supprimé ou renommé : {sorted(supprimes)[0]}", p, set()
    if ".gitmodules" in textes: return "le dépôt contient d'autres dépôts (.gitmodules)", p, set()
    essais = set()
    for c in sorted(set(changes) | set(nouveaux)):
        ext = os.path.splitext(c)[1]
        if CONFIG.search(c): return f"configuration changée : {c}", p, set()
        if ext not in CODE and ext not in ANNEXES: return f"fichier que je ne sais pas suivre : {c}", p, set()
        if c in base: return f"la base d'essai est faite avec {c}", p, set()
        if (SCHEMA if ext == ".sql" else SCHEMA_CODE).search(p.fichiers[c].texte) and ext in (".sql", ".cs", ".php"): return f"structure de la base changée : {c}", p, set()
        if ext == ".cs" and p.fichiers[c].projet is None: return f"fichier C# hors de tout projet : {c}", p, set()
        if c in p.anonymes: return f"aucun texte ne nomme {c}, je ne sais pas qui s'en sert", p, set()
        touches = p.touches([c])
        if ext == ".md" and touches == {c} and not any(".md" in t for t in [*p.csproj.values(), *p.communs.values()]): continue     # simple document
        if any(LANCEUR.search(t) for t in touches): return f"{c} sert au lanceur des essais", p, set()
        if touches & p.prepare: return f"{c} sert à la préparation de tous les essais d'écrans", p, set()
        if any(MIGRATION.search(p.fichiers[t].texte) for t in touches if t.endswith(".cs")): return f"une migration de la base dépend de {c}", p, set()
        if o := p.opaque(touches): return f"{c} sert à {o}, que je ne sais pas lire", p, set()
        trouves = {t for t in touches if p.fichiers[t].essai or p.fichiers[t].aide_essai}
        if not trouves: return f"aucun essai relié à {c}", p, set()
        essais |= trouves
    return None, p, essais
