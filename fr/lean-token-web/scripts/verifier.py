#!/usr/bin/env python3
"""verifier.py : contrôle l'outil lui-même sur de minuscules projets fabriqués pour l'occasion (quelques secondes).
Il n'a besoin ni de .NET, ni de Node, ni de PHP, ni d'une base. À relancer après avoir touché à l'outil. Code 0 si tout est bon."""
import json, os, re, shutil, subprocess, sys, types

ICI = os.path.dirname(os.path.realpath(__file__)); HAUT = ICI; sys.path.insert(0, HAUT); sys.dont_write_bytecode = True
import bases, liens
bons = rates = 0


def ok(nom, vrai, vu=""):
    global bons, rates
    if vrai: bons += 1
    else: rates += 1
    print(f"{'bon ' if vrai else 'RATÉ'} {nom}" + ("" if vrai else f"\n     vu : {vu}"), flush=True)


def choisit(textes, changes, attendu, nom, **k):
    """attendu : noms de fichiers d'essais, ou « TOUT »."""
    raison, _, e = liens.choisir(textes, set(changes), **k); vu = "TOUT" if raison else {os.path.basename(x) for x in e}
    ok(nom, vu == attendu, f"{vu} ({raison}) au lieu de {attendu}")


# ---------------------------------------------------------------- C#
PROJ = '<Project Sdk="Microsoft.NET.Sdk">{}</Project>'
CS = {
    "S/S.csproj": PROJ.format(""), "S/Prix.cs": "class Prix { public int N; }", "S/Panier.cs": "class Panier { Prix p; }", "S/Seul.cs": "class Seul { }",
    "S/ICarte.cs": "interface ICarte { }", "S/Bleue.cs": "class Bleue(Seul s) : ICarte { }", "S/Ajouts.cs": "static class Ajouts { public static int Double(this int n) => 2 * n; }",
    "Autre/Autre.csproj": PROJ.format(""), "Autre/Prix.cs": "class Prix { }",
    "T/T.csproj": PROJ.format('<PackageReference Include="Microsoft.NET.Test.Sdk" /><ProjectReference Include="..\\S\\S.csproj" />'),
    "T/PanierT.cs": "class PanierT { [Fact] void A() { new Panier(); } }", "T/CarteT.cs": "class CarteT { [Fact] void A(ICarte c) { } }",
    "T/AjoutT.cs": "class AjoutT { [Fact] void A() { 3.Double(); } }", "T/VideT.cs": "class VideT { [Fact] void A() { } }", "T/SeulT.cs": "class SeulT { [Theory] void A() { new Seul(); } }",
}
def cs(**k): return {**CS, **{c.replace("__", "/") + ".cs": t for c, t in k.items()}}
choisit(CS, ["S/Prix.cs"], {"PanierT.cs"}, "C# : le lien passe par un autre fichier")
choisit(CS, ["S/Bleue.cs"], {"CarteT.cs"}, "C# : une classe derrière son interface")
choisit(CS, ["S/Ajouts.cs"], {"AjoutT.cs"}, "C# : une méthode ajoutée, sans nommer sa classe")
choisit(CS, ["Autre/Prix.cs"], "TOUT", "C# : même nom dans un projet que personne ne voit, aucun essai relié, donc tout")
choisit(cs(T__Aide="class Aide { }"), ["T/Aide.cs"], {"PanierT.cs", "CarteT.cs", "AjoutT.cs", "VideT.cs", "SeulT.cs", "Aide.cs"}, "C# : un fichier d'aide touche tout son projet d'essais")
choisit(cs(S__Usings="global using static Seul;"), ["S/Seul.cs"], {"PanierT.cs", "CarteT.cs", "AjoutT.cs", "SeulT.cs", "VideT.cs"}, "C# : « global using » atteint tous ceux qui voient le projet")
choisit(cs(S__Fouille="class Fouille { void A() { typeof(Prix).Assembly.GetTypes(); } }", T__FouilleT="class FouilleT { [Fact] void A() { new Fouille(); } }"), ["S/Seul.cs"], {"SeulT.cs", "CarteT.cs", "FouilleT.cs"}, "C# : un programme qui se fouille lui-même dépend de tout")
choisit(CS, ["S/Prix.cs"], {"PanierT.cs", "SeulT.cs", "CarteT.cs"}, "C# : un nom que le changement vient d'enlever compte encore", avant={"S/Prix.cs": "class Prix { } class Seul { }"})
choisit(CS, ["S/S.csproj"], "TOUT", "C# : projet changé, tout")
choisit({**CS, "S/divers.xyz": None}, ["S/divers.xyz"], "TOUT", "fichier inconnu, tout")
choisit(CS, [], "TOUT", "fichier supprimé, tout", supprimes={"S/Vieux.cs"})
choisit({**CS, "Perdu.cs": "class Perdu { }"}, ["Perdu.cs"], "TOUT", "C# : fichier hors de tout projet, tout")
choisit({**CS, "base.sql": "ALTER TABLE a ADD b int;"}, ["base.sql"], "TOUT", "structure de la base, tout")
choisit({**CS, "S/q.sql": "SELECT 1", "S/Q.cs": 'class Q { string s = "q.sql"; }', "T/QT.cs": "class QT { [Fact] void A() { new Q(); } }"}, ["S/q.sql"], {"QT.cs"}, "requête SQL suivie par son nom")
choisit({**CS, "S/q.sql": "SELECT 1", "S/Q.cs": 'class Q { string L(string n) => $"{n}.sql"; }', "T/QT.cs": "class QT { [Fact] void A() { new Q(); } }"}, ["S/q.sql"], {"QT.cs"}, "requête SQL au nom calculé")
choisit({**CS, "LISEZMOI.md": "bonjour"}, ["LISEZMOI.md"], set(), "un simple document ne lance rien")

# --- pièges ajoutés à la relecture : chacun faisait sauter un essai, ou aurait pu
choisit(cs(S__Prix="class Prix { } class Événement { }", T__EvT="class EvT { [Fact] void A() { new Événement(); } }"), ["S/Prix.cs"], {"PanierT.cs", "EvT.cs"}, "C# : un nom de classe qui commence par un accent")
choisit({**CS, "T/T.csproj": CS["T/T.csproj"].replace("<Pack", '<Using Include="Seul" Static="true" /><Pack')}, ["S/Seul.cs"], {"PanierT.cs", "CarteT.cs", "AjoutT.cs", "SeulT.cs", "VideT.cs"}, "C# : « using static » écrit dans le .csproj")
choisit({**CS, "T/T.csproj": PROJ.format('<ProjectReference Include="..\\S\\S.csproj" />'), "Directory.Build.props": '<Project><PackageReference Include="Microsoft.NET.Test.Sdk" /></Project>'}, ["S/Prix.cs"], {"PanierT.cs"}, "C# : xunit demandé dans Directory.Build.props, pas dans le .csproj")
choisit({**CS, "T/T.csproj": PROJ.format("<PackageReference Include='Microsoft.NET.Test.Sdk' /><ProjectReference Condition=\"'$(X)' == ''\" Include='..\\S\\S.csproj' />")}, ["S/Prix.cs"], {"PanierT.cs"}, "C# : lien entre projets écrit autrement (apostrophes, condition)")
choisit({**CS, "T/T.csproj": PROJ.format('<PackageReference Include="Microsoft.NET.Test.Sdk" />'), "Directory.Build.props": '<Project><ProjectReference Include="$(MSBuildThisFileDirectory)S/S.csproj" /></Project>'}, ["S/Prix.cs"], {"PanierT.cs"}, "C# : lien entre projets écrit dans Directory.Build.props")
choisit(cs(S__M1="class M1 : Migration { void Up() { } }", T__M1T="class M1T { [Fact] void A() { new M1(); } }"), ["S/M1.cs"], "TOUT", "C# : une migration touche toute la base, même si un seul essai la nomme")
choisit(cs(S__M2='class M2 { string s = "alter table a add b int"; }', T__M2T="class M2T { [Fact] void A() { new M2(); } }"), ["S/M2.cs"], "TOUT", "C# : structure de la base écrite dans le code")
choisit({**CS, "base/donnees.sql": "INSERT INTO a VALUES (1)", "T/DonT.cs": 'class DonT { [Fact] void A() { Lire("donnees.sql"); } }'}, ["base/donnees.sql"], "TOUT", "données de la base d'essai : tous les essais de base en dépendent", base=["base/donnees.sql"])
choisit({**CS, "S/q.sql": "SELECT 1", "S/Q.cs": "class Q { void L(string d) { foreach (var f in Directory.GetFiles(d)) Joue(f); } }", "T/QT.cs": "class QT { [Fact] void A() { new Q(); } }", "T/Q2T.cs": 'class Q2T { [Fact] void A() { Lire("q.sql"); } }'}, ["S/q.sql"], {"QT.cs", "Q2T.cs"}, "C# : un programme qui lit tout un dossier")
choisit(cs(T__VideT='class VideT { [Fact] void A() { } }\n[CollectionDefinition("x")] class Col : ICollectionFixture<Seul> { }', T__ColT='[Collection("x")] class ColT { [Fact] void A() { } }'), ["S/Seul.cs"], {"PanierT.cs", "CarteT.cs", "AjoutT.cs", "SeulT.cs", "VideT.cs", "ColT.cs"}, "C# : préparation partagée, déclarée dans un fichier d'essais")
choisit({**CS, "S/S.csproj": PROJ.format(""), "Bas/Bas.csproj": PROJ.format(""), "Bas/Cherche.cs": "class Cherche { void A() { AppDomain.CurrentDomain.GetAssemblies(); } }", "T/T.csproj": CS["T/T.csproj"].replace("</Project>", '<ProjectReference Include="../Bas/Bas.csproj" /></Project>'), "T/ChercheT.cs": "class ChercheT { [Fact] void A() { new Cherche(); } }"}, ["S/Prix.cs"], {"PanierT.cs", "ChercheT.cs"}, "C# : un programme qui fouille aussi les projets qu'il ne voit pas")
choisit({**CS, "S/Page.razor": "@code { Prix p; }", "T/PageT.cs": "class PageT { [Fact] void A() { new Page(); } }"}, ["S/Prix.cs"], "TOUT", "un lien qui passe par un fichier que je ne sais pas lire")
choisit({**CS, "S/S.csproj": PROJ.format('<EmbeddedResource Include="Aide/*.md" />'), "S/Aide/a.md": "bonjour"}, ["S/Aide/a.md"], "TOUT", "un document que le programme embarque n'est pas un simple document")

# ---------------------------------------------------------------- PHP
PHP = {
    "lib/tout.php": "<?php\nrequire_once __DIR__ . '/prix.php';\nrequire_once __DIR__ . '/date.php';\nrequire_once __DIR__ . '/reglage.php';", "lib/prix.php": "<?php\nfunction prix(int $n): int { return $n; }",
    "lib/date.php": "<?php\n// include la date\nconst JOUR = 1;\nfunction jour() { return \"{$x}\"; }", "lib/reglage.php": "<?php\nini_set('precision', '14');\nfunction rien() {}",
    "page.php": "<?php require 'lib/tout.php'; ?>\n<p><?= PRIX(3) ?></p>", "vues/pied.php": "<p>pied</p>",
    "tests/lancer.php": "<?php\nrequire __DIR__ . '/../lib/tout.php';\nforeach ($argv as $s) { require __DIR__ . \"/cas/$s.php\"; }",
    "tests/cas/p.php": "<?php\nessai(fn () => prix(2));", "tests/cas/d.php": "<?php\nessai(fn () => JOUR);", "tests/cas/v.php": "<?php\nessai(fn () => page('page.php'));", "tests/cas/r.php": "<?php\nessai(fn () => 1);",
}
choisit(PHP, ["lib/prix.php"], {"p.php", "v.php"}, "PHP : fonction employée, même écrite en majuscules")
choisit(PHP, ["lib/date.php"], {"d.php"}, "PHP : constante employée, le reste épargné")
choisit(PHP, ["lib/reglage.php"], "TOUT", "PHP : un fichier chargé partout qui agit dès son chargement")
choisit(PHP, ["lib/tout.php"], "TOUT", "PHP : ce que charge le lanceur, tout")
choisit(PHP, ["vues/pied.php"], "TOUT", "PHP : page que personne ne nomme, tout")
choisit({**PHP, "page.php": "<?php require \"vues/$v.php\";", "vues/pied.php": "<p><?= JOUR ?></p>"}, ["lib/date.php"], {"d.php", "v.php"}, "PHP : le lien passe par une page au nom calculé")
choisit({**PHP, "page.php": "<?php $f = $_GET['f']; $f();"}, ["lib/date.php"], {"d.php", "v.php"}, "PHP : fonction choisie en route")
choisit({**PHP, "tests/cas/r.php": "<?php\n$c = curl_init('http://localhost/');"}, ["lib/date.php"], {"d.php", "r.php"}, "PHP : essai qui passe par le site")
choisit({**PHP, "config.php": None}, ["config.php"], "TOUT", "PHP : réglages, tout")
choisit({**PHP, "lib/date.php": "<?php\nconst AN = 1, JOUR = 2;"}, ["lib/date.php"], {"d.php"}, "PHP : deuxième constante d'une même ligne")
choisit({**PHP, "lib/date.php": "<?php\nconst AN = [1, 2], JOUR = 2;\nfunction an() {}", "tests/cas/a.php": "<?php\nessai(fn () => an());"}, ["lib/date.php"], {"d.php", "a.php"}, "PHP : constante après un tableau")
choisit({**PHP, "vues/pied.php": "<p><?= JOUR ?></p>", "lib/reglage.php": "<?php\nfunction vues($d) { foreach (scandir($d) as $f) { require $d . $f; } }", "tests/cas/r.php": "<?php\nessai(fn () => vues('x'));", "tests/cas/p.php": "<?php\nessai(fn () => page('vues/pied.php'));"}, ["lib/date.php"], {"d.php", "p.php", "r.php"}, "PHP : un programme qui charge tout un dossier")
choisit({**PHP, "sql/donnees.sql": "INSERT INTO a VALUES (1)", "tests/cas/r.php": "<?php\nessai(fn () => lire('donnees.sql'));"}, ["sql/donnees.sql"], "TOUT", "PHP : données de la base d'essai, tout", base=["sql/donnees.sql"])

# ---------------------------------------------------------------- TypeScript
TS = {"e/package.json": '{"dependencies": {"@angular/core": "1"}}', "e/a.ts": "export const a = 1;", "e/b.ts": "import { Component } from '@angular/core';\nimport { a } from './a';\n@Component({ templateUrl: './b.html' })", "e/b.html": "<p></p>",
      "e/a.spec.ts": "import { a } from './a';", "e/b.spec.ts": "import { b } from './b';", "e/c.spec.ts": "it('c')"}
choisit(TS, ["e/a.ts"], {"a.spec.ts", "b.spec.ts"}, "TypeScript : import, de proche en proche")
choisit(TS, ["e/b.html"], {"b.spec.ts"}, "TypeScript : page d'un écran")
choisit({**TS, "e/c.spec.ts": "import x from '@app/a';"}, ["e/a.ts"], {"a.spec.ts", "b.spec.ts", "c.spec.ts"}, "TypeScript : import que je ne sais pas suivre, dans le doute on lance")
choisit({**TS, "e/tsconfig.json": None}, ["e/tsconfig.json"], "TOUT", "TypeScript : réglages, tout")
ANG = '{"projects": {"e": {"architect": {"build": {"options": {"browser": "src/main.ts"}}, "test": {"options": {"setupFiles": ["prepare.ts"]}}}}}}'
choisit({**TS, "e/angular.json": ANG, "e/prepare.ts": "import { a } from './a';"}, ["e/a.ts"], "TOUT", "TypeScript : ce que charge la préparation des essais (angular.json), tout")
choisit({**TS, "e/angular.json": ANG, "e/prepare.ts": "", "e/a.spec.ts": "import './prepare';"}, ["e/prepare.ts"], "TOUT", "TypeScript : la préparation des essais elle-même, tout")
choisit({**TS, "e/vieux.js": "export const v = 1;", "e/c.spec.ts": "import { v } from './vieux';", "e/a.spec.ts": "// remplace vieux.js"}, ["e/vieux.js"], {"a.spec.ts", "c.spec.ts"}, "TypeScript : import d'un fichier .js sans son extension")

# ---------------------------------------------------------------- la commande, sur un vrai dépôt git
import atexit, tempfile; travail = os.path.realpath(tempfile.mkdtemp(prefix="lean-web-")); atexit.register(shutil.rmtree, travail, True)
p = f"{travail}/site"; env = dict(os.environ, DEVRAPIDE_ETAT=f"{travail}/memoire"); env.pop("DEVRAPIDE_DEDANS", None)
def ecrit(c, t): os.makedirs(os.path.dirname(f"{p}/{c}"), exist_ok=True); open(f"{p}/{c}", "w", encoding="utf-8").write(t)
def o(*a, **e): r = subprocess.run([sys.executable, f"{HAUT}/devrapide", "-p", p, *a], env={**env, **e}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60); return r.returncode, r.stdout
def git(*a): subprocess.check_call(["git", "-C", p, "-c", "user.name=essai", "-c", "user.email=essai@exemple.invalid", *a], stdout=subprocess.DEVNULL)
try:
    for c, t in PHP.items(): ecrit(c, t)
    c, s = o("essais", "--liste"); ok("commande : sans git, tout", "TOUT" in s and "git absent" in s, s)
    git("init", "-q"); ecrit(".gitignore", "config.php\n*.log\n"); git("add", "-A"); git("commit", "-qm", "un")
    c, s = o("essais", "--liste"); ok("commande : aucun passage bon en mémoire, tout", "aucun passage tout bon" in s, s)
    c, s = o("essais", "--liste", "--depuis", "HEAD"); ok("commande : --depuis, rien n'a changé", "rien à lancer" in s, s)
    ecrit("lib/prix.php", PHP["lib/prix.php"] + "\n// x"); c, s = o("essais", "--liste", "--depuis", "HEAD"); ok("commande : --depuis, le bon choix", "2 fichier(s) d'essais sur 4" in s and "cas/p.php" in s, s)
    # Un faux « php » qui ne fait que réussir ou rater : il sert à essayer la commande, pas le langage.
    faux = f"{travail}/faux-php"; open(faux, "w").write('#!/bin/sh\necho "$@" >> "' + travail + '/appels"\n[ ! -e "' + travail + '/panne" ]\n'); os.chmod(faux, 0o755)
    f = subprocess.run(["find", f"{travail}/memoire", "-name", "reglages.json"], stdout=subprocess.PIPE, text=True).stdout.strip(); r = json.load(open(f)); r["php"] = "absent-de-partout"; json.dump(r, open(f, "w"))
    c, s = o("essais", "--tout"); ok("commande : outil absent, code 3 et rien n'est dit « bon »", c == 3 and "RIEN N'A ÉTÉ LANCÉ" in s and "TOUT EST BON" not in s, s)
    r["php"] = faux; json.dump(r, open(f, "w"))
    c, s = o("essais", "--tout"); ok("commande : la série complète passe et se retient", c == 0, s); c, s = o("essais"); ok("commande : ensuite, rien à lancer", "rien à lancer" in s and c == 0, s)
    git("commit", "-qam", "deux"); ecrit("lib/date.php", PHP["lib/date.php"] + "\n// x"); git("commit", "-qam", "trois"); open(f"{travail}/appels", "w").close(); open(f"{travail}/panne", "w").close()
    c, s = o("essais"); a = open(f"{travail}/appels").read(); ok("commande : un changement déjà enregistré dans git est vu, et seul son sujet part", c == 1 and a.strip() == "tests/lancer.php d", (s, a))
    os.remove(f"{travail}/panne"); c, s = o("essais"); ok("commande : un essai raté est relancé, même sans rien changer", c == 0 and "cas/d.php" in s, s)
    ecrit("config.php", "<?php return ['mot' => 'secret-invente'];"); c, s = o("essais", "--liste"); ok("commande : config.php ignoré par git est suivi, tout", "TOUT" in s and "config.php" in s, s)
    o("essais"); ok("commande : le contenu de config.php n'est jamais copié", "secret-invente" not in open(os.path.join(os.path.dirname(f), "repere.json")).read())
    ecrit("erreurs.log", "x"); c, s = o("essais", "--liste"); ok("commande : un journal ignoré par git ne compte pas", "rien à lancer" in s, s)
    git("mv", "lib/prix.php", "lib/prix2.php"); c, s = o("essais", "--liste"); ok("commande : fichier renommé, tout", "supprimé ou renommé" in s, s)
    vus = subprocess.run(["git", "-C", p, "status", "--short"], stdout=subprocess.PIPE, text=True).stdout; ok("commande : rien n'est ajouté dans le projet", vus.split("\n")[0].startswith("R") and vus.count("\n") == 1, vus)
    os.makedirs(f"{p}/prive"); ecrit(".gitignore", "config.php\n*.log\n/prive/\n/cache/\n"); o("essais"); ecrit("prive/acces.json", "{}"); c, s = o("essais", "--liste"); ok("commande : un dossier de réglages ignoré par git est suivi", "prive/acces.json" in s, s)
    o("essais"); ecrit("cache/page.json", "{}"); c, s = o("essais", "--liste"); ok("commande : un dossier fabriqué (cache) ne compte pas", "rien à lancer" in s, s)
    c, s = o("essais", "--liste", ASPNETCORE_ENVIRONMENT="Essai"); ok("commande : une variable lue par .NET sans être écrite dans le code, tout", "TOUT" in s, s)
    r["php"] = "/bin/true"; json.dump(r, open(f, "w")); c, s = o("essais", "--liste"); ok("commande : réglage de l'outil changé, tout", "TOUT" in s, s)

    # Des projets C# posés de travers. Rien n'est compilé : on regarde ce que l'outil compilerait.
    p = f"{travail}/Été à part"
    for c, t in CS.items(): ecrit(c, t)
    os.environ["DEVRAPIDE_ETAT"] = env["DEVRAPIDE_ETAT"]; d = types.ModuleType("devrapide"); d.__file__ = f"{HAUT}/devrapide"; exec(compile(open(d.__file__).read(), d.__file__, "exec"), d.__dict__); x = d.Outil(p)
    ok("commande : dossier qui commence par un accent, avec des espaces", re.fullmatch(r"ete-a-part-[0-9a-f]{8}", x.id), x.id)
    ok("C# sans solution : les projets d'essais sont compilés aussi", set(d.cibles(x)) == {"T/T.csproj", "Autre/Autre.csproj"}, d.cibles(x))
    ecrit("Tout.slnx", '<Solution><Project Path="S/S.csproj" /></Solution>'); x = d.Outil(p); ok("C# : un projet d'essais oublié par la solution est compilé quand même", d.cibles(x)[0] == "Tout.slnx" and "T/T.csproj" in d.cibles(x), d.cibles(x))
    ecrit("T/bin/Debug/net10.0/T.dll", ""); ecrit("T/bin/Debug/net10.0/S.dll", ""); ok("C# : programme à jour, on peut l'essayer", d.perime(x, "T/T.csproj") is None, d.perime(x, "T/T.csproj"))
    os.utime(f"{p}/T/bin/Debug/net10.0/S.dll", (1e9, 1e9)); ok("C# : programme plus vieux que son code, refusé", (d.perime(x, "T/T.csproj") or "").startswith("S/"), d.perime(x, "T/T.csproj"))
    ecrit("U/T.csproj", CS["T/T.csproj"]); ecrit("U/UT.cs", CS["T/VideT.cs"].replace("VideT", "UT")); x = d.Outil(p); x.touches = set(x.fichiers); noms = [g["nom"] for g in d.groupes(x, d.choix_total(x), True, False)[1]]
    ok("C# : deux projets d'essais du même nom ne se confondent pas", len(noms) == 2 == len(set(noms)), noms)
    long = [d.nom_base({"nom": "Entreprise.Produit.Module.Très.Long.Nom.De.Projet.Avec.Des.Essais." + n}) for n in "AB"]; ok("base : deux longs noms donnent deux bases, sous 63 signes", long[0] != long[1] and all(re.fullmatch(r"[a-z0-9_]{1,63}", n) for n in long), long)
    shutil.rmtree(f"{p}/T"); shutil.rmtree(f"{p}/U"); c, s = o("essais", "--tout"); ok("commande : aucun essai dans le projet, jamais « bon »", c == 3 and "aucun essai trouvé" in s, s)
finally: shutil.rmtree(travail, ignore_errors=True)
print(f"\n{bons} bons, {rates} ratés"); sys.exit(1 if rates else 0)
