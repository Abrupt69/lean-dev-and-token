#!/usr/bin/env python3
"""verifie.py : contrôle les autres outils sur de petits projets fabriqués pour l'occasion (une minute environ).

  verifie.py                      tout ; code 0 si tout est bon
  verifie.py deja-bon plusieurs   seulement ces outils (deja-bon, file-places, plusieurs, avant-apres, ou-passe-le-temps, cout-par-tache,
                                  ou-partent-les-tokens, ce-qui-reste, vieilles-sorties,
                                  memoire-perdue, antiseche, poids, devis, une-tache)

À lancer après avoir touché un outil, ou sur une nouvelle machine. Chaque ligne est un défaut déjà vu ou redouté.
Tout se passe dans un dossier temporaire, effacé à la fin. Les durées très courtes peuvent échouer sur une machine surchargée.
« pas essayé » : il manque git, ou on est administrateur (aucun dossier ne lui est interdit).
"""
import json, os, re, shutil, signal, subprocess, sys, tempfile, time

ICI = os.path.dirname(os.path.abspath(__file__)); bons = rates = sautes = 0; T = ENV = ""
OUTILS = ("deja-bon", "file-places", "plusieurs", "avant-apres", "ou-passe-le-temps", "cout-par-tache", "ou-partent-les-tokens", "ce-qui-reste", "vieilles-sorties", "memoire-perdue", "antiseche", "poids", "devis", "une-tache"); ADMIN = os.geteuid() == 0
UNIQUE = os.getpid() % 100000                                 # « sleep 30.12345 » : reconnaître NOS programmes, pas ceux du voisin


# --- de quoi écrire les essais ---

def ok(nom, vrai, vu=""):
    global bons, rates
    if vrai: bons += 1
    else: rates += 1
    print(f"{'bon ' if vrai else 'RATÉ'} {nom}" + ("" if vrai else f"\n     vu : {str(vu)[-700:]}"), flush=True)


def saute(nom, pourquoi):
    global sautes
    sautes += 1; print(f"---- {nom} : pas essayé, {pourquoi}", flush=True)


def fond(outil, *a, cwd=None, **e):
    return subprocess.Popen([sys.executable, f"{ICI}/{outil}.py", *map(str, a)], cwd=cwd or T, env=dict(ENV, **e), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)


def fin(p, delai=60):
    """Attend un programme de fond ; rend (code, texte affiché). Trop long : (None, …)."""
    try: s = p.communicate(timeout=delai)[0]; return p.returncode, s.decode("utf-8", "replace")
    except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); return None, "bloqué : " + p.communicate()[0].decode("utf-8", "replace")


def o(outil, *a, **k): return fin(fond(outil, *a, **k))


def plein(outil, *a):
    """Comme o(), mais aucun octet ne peut être écrit sur le disque."""
    return fin(subprocess.Popen(["bash", "-c", 'ulimit -f 0; exec "$@"', "plein", sys.executable, f"{ICI}/{outil}.py", *a], cwd=T, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True))


def ecrit(f, t="", date=None):
    f = os.path.join(T, f); os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "wb") as d: d.write(t if isinstance(t, bytes) else t.encode())
    if date: os.utime(f, (date, date))
    return f


def lu(f):
    try:
        with open(os.path.join(T, f), encoding="utf-8") as d: return d.read()
    except OSError: return ""


def attend(vrai, delai=8):
    """Attend que ce soit vrai, au plus quelques secondes. Rend si ça l'est devenu."""
    bout = time.time() + delai
    while not vrai() and time.time() < bout: time.sleep(.05)
    return bool(vrai())


def vit(n): return subprocess.call(["pgrep", "-fx", f"sleep {n}.{UNIQUE}"], stdout=subprocess.DEVNULL) == 0
def dort(n): return f"sleep {n}.{UNIQUE}"
def arrete(n): subprocess.call(["pkill", "-fx", dort(n)])


# --- deja-bon ---

def essaie_deja_bon():
    # une mini-application
    ecrit("app/prix.sh", "ttc() { echo $(( $1 * 120 / 100 )); }\n"); ecrit("app/essai.sh", '. ./prix.sh; echo passe >> ../compte; [ "$(ttc 100)" = 120 ] && echo FINI\n')
    app = f"{T}/app"; n = lambda: lu("compte").count("passe"); db = lambda *a, **k: o("deja-bon", "prix", *a, "--", "bash", "essai.sh", cwd=app, **k)
    c, s = db("--dep", "."); ok("deja-bon : premier passage joué", c == 0 and n() == 1, s)
    c, s = db("--dep", "."); ok("deja-bon : rien n'a changé, sauté", c == 0 and n() == 1 and "déjà bon" in s, s)
    c, s = db("--dep", ".", "--tout"); ok("deja-bon : --tout rejoue", n() == 2, s)
    ecrit("app/prix.sh", "ttc() { echo $1; }\n"); c, s = db("--dep", "."); ok("deja-bon : faute remise exprès, vue", c == 1 and n() == 3 and "prix.sh" in s, s)
    c, s = db("--dep", "."); ok("deja-bon : un essai raté est rejoué", c == 1 and n() == 4, s)
    ecrit("app/prix.sh", "ttc() { echo $(( $1 * 120 / 100 )); }\n"); db("--dep", "."); ecrit("app/neuf.sh"); c, s = db("--dep", "."); ok("deja-bon : fichier ajouté, rejoué", n() == 6 and "neuf.sh" in s, s)
    os.remove(f"{app}/neuf.sh"); c, s = db("--dep", "."); ok("deja-bon : fichier retiré, rejoué", n() == 7, s)
    db("--dep", ".", "--env", "LANGUE", LANGUE="fr"); k = n(); db("--dep", ".", "--env", "LANGUE", LANGUE="fr"); m = n(); db("--dep", ".", "--env", "LANGUE", LANGUE="en"); ok("deja-bon : variable d'environnement suivie", (m, n()) == (k, k + 1))
    c, s = o("deja-bon", "x", "--dep", ".", "--attendu", "FINI", "--", "bash", "-c", "echo rien", cwd=app); ok("deja-bon : code 0 sans avoir tourné, refusé", c == 1 and "RATÉ" in s, s)
    c, s = o("deja-bon", "x", "--dep", ".", "--interdit", "ERREUR", "--", "bash", "-c", "echo ERREUR moteur; echo FINI", cwd=app); ok("deja-bon : code 0 avec une erreur affichée, refusé", c == 1, s)
    t = time.time(); c, s = o("deja-bon", "y", "--dep", ".", "--attendu", "FINI", "--", "bash", "-c", f"{dort(31)} > /dev/null & echo FINI", cwd=app); ok("deja-bon : un programme laissé en fond ne bloque pas", c == 0 and time.time() - t < 10, s); arrete(31)
    c, s = o("deja-bon", "z", "--dep", ".", "--", "bash", "-c", "echo 1 >> trace.txt", cwd=app); ok("deja-bon : fichier changé pendant l'essai, pas retenu", c == 0 and "pas retenu" in s and "trace.txt" in s, s)
    c, s = o("deja-bon", "z", "--dep", "nulle-part", "--", "true", cwd=app); ok("deja-bon : dépendance introuvable, code 2", c == 2, s)
    c, s = o("deja-bon", "z", "--dep", ".", "--attendu", "", "--", "true", cwd=app); ok("deja-bon : texte attendu vide, refusé", c == 2, s)

    # ce qui change sans se voir : retient d'abord un succès, change une chose, l'essai doit être rejoué
    def vu(nom, avant, change, *a, cmd=("true",)):
        os.makedirs(f"{T}/v", exist_ok=True); avant(); d = lambda: o("deja-bon", nom, *(a or ("--dep", "v")), "--", *cmd)[1]
        d(); x = d(); change(); y = d(); ok(f"deja-bon : {nom}, vu", "déjà bon" in x and "rejoué" in y, (x, y)); shutil.rmtree(f"{T}/v")
    vu("fichier changé, même taille et même date", lambda: ecrit("v/a", "1", 1e9), lambda: ecrit("v/a", "2", 1e9))
    vu("gros fichier changé, même taille et même date", lambda: ecrit("v/a", b"1" * (21 << 20), 1e9), lambda: ecrit("v/a", b"2" * (21 << 20), 1e9))
    vu("fichier renommé", lambda: ecrit("v/a", "1"), lambda: os.rename(f"{T}/v/a", f"{T}/v/b"))
    vu("lien vers un autre fichier", lambda: (ecrit("v/a", "1"), ecrit("w", "2"), os.symlink("a", f"{T}/v/l")), lambda: (os.remove(f"{T}/v/l"), os.symlink("../w", f"{T}/v/l")))
    vu("fichier derrière un lien changé", lambda: (ecrit("w/a", "1"), ecrit("v/b"), os.symlink("../w", f"{T}/v/l")) if not os.path.isfile(f"{T}/w") else (os.remove(f"{T}/w"), ecrit("w/a", "1"), ecrit("v/b"), os.symlink("../w", f"{T}/v/l")), lambda: ecrit("w/a", "2"))
    for x in "az": vu(f"lien en double retiré ({x})", lambda: (ecrit("v/m/f", "1"), os.symlink("m", f"{T}/v/a"), os.symlink("m", f"{T}/v/z")), lambda: os.remove(f"{T}/v/{x}"))
    vu("dossier vide retiré", lambda: (ecrit("v/a", "1"), os.mkdir(f"{T}/v/vide")), lambda: os.rmdir(f"{T}/v/vide"))
    vu("nom avec espace, accent, apostrophe, retour à la ligne", lambda: ecrit("v/l'été à\nRome", "1"), lambda: ecrit("v/l'été à\nRome", "2"))
    ecrit("fixe")
    def script(f, t): os.chmod(ecrit(f, t, 1e9), 0o755)
    vu("script lancé, même taille et même date", lambda: script("v/e.sh", "#!/bin/sh\nexit 0\n"), lambda: script("v/e.sh", "#!/bin/sh\nexit 1\n"), "--dep", "fixe", cmd=("v/e.sh",))
    vu("script cité dans bash -c", lambda: ecrit("v/e.sh", "exit 0"), lambda: ecrit("v/e.sh", "exit 1"), "--dep", "fixe", cmd=("bash", "-c", "bash v/e.sh > sortie"))
    if ADMIN: saute("deja-bon : fichier illisible changé", "administrateur")
    else: vu("fichier illisible changé", lambda: (ecrit("v/b"), os.chmod(ecrit("v/a", "1"), 0)), lambda: (os.chmod(f"{T}/v/a", 0o600), os.chmod(ecrit("v/a", "22"), 0)))
    ecrit("tube/a"); os.mkfifo(f"{T}/tube/t"); c, s = fin(fond("deja-bon", "t", "--dep", "tube", "--", "true"), 10); ok("deja-bon : un tube nommé ne bloque pas", c == 0, s)
    ecrit("tests/a"); c, s = o("deja-bon", "t", "--dep", "fixe", "--", "ls", "tests"); ok("deja-bon : dossier de la commande pas suivi, dit", "--dep tests" in s, s)
    ecrit("sorties/a"); d = lambda: o("deja-bon", "t", "--dep", "sorties", "--exclut", "*/bin/*", "--", "bash", "-c", "mkdir -p sorties/bin; date +%N > sorties/bin/x"); d(); c, s = d(); ok("deja-bon : --exclut écarte aussi le dossier lui-même", "déjà bon" in s, s)

    # codes d'erreur
    dep = ("--dep", "fixe", "--"); d = lambda *a: o("deja-bon", "c", *dep, *a)
    d("bash", "-c", "false | cat"); c, s = d("bash", "-c", "false | cat"); ok("deja-bon : erreur cachée par un tube, pas retenue", "déjà bon" not in s and "tube" in s, s)
    c, s = d("bash", "-c", "kill -9 $$"); ok("deja-bon : essai tué, code 137", c == 137, (c, s))
    c, s = d("commande-inconnue"); ok("deja-bon : commande introuvable, code 127", c == 127, s)
    ecrit("pas-x", "true"); c, s = d("./pas-x"); ok("deja-bon : commande non exécutable, code 126", c == 126 and "Traceback" not in s, s)
    c, s = fin(subprocess.Popen(["bash", "-c", f"'{sys.executable}' '{ICI}/deja-bon.py' tete --dep fixe --attendu FINI -- bash -c 'seq 200000; echo FINI' | head -1; exit ${{PIPESTATUS[0]}}"], cwd=T, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True))
    ok("deja-bon : « | head » ne casse pas l'essai", c == 0 and "Traceback" not in s, (c, s))

    # coupures et lancements ensemble
    ecrit("k/a", "1"); long = ("bash", "-c", f"[ $(cat k/a) = 1 ] || {dort(32)}"); k = lambda: fond("deja-bon", "k", "--dep", "k", "--", *long); fin(k()); ecrit("k/a", "2"); p = k(); attend(lambda: vit(32)); os.kill(p.pid, signal.SIGKILL); p.wait(); arrete(32); p.stdout.close()
    ecrit("k/a", "1"); c, s = fin(k()); ok("deja-bon : coupé net (kill -9), rejoué ensuite", c == 0 and "déjà bon" not in s, s)
    p = fond("deja-bon", "k", *dep, *dort(33).split()); attend(lambda: vit(33)); time.sleep(.2); os.kill(p.pid, signal.SIGTERM); v = attend(lambda: p.poll() is not None and not vit(33)); arrete(33); c, s = fin(p); ok("deja-bon : arrêté, l'essai aussi", v and c == 143, (v, c, s))
    p = fond("deja-bon", "k", *dep, "bash", "-c", "trap 'exit 0' TERM; touch pret; while :; do sleep .1; done"); attend(lambda: os.path.exists(f"{T}/pret")); os.kill(p.pid, signal.SIGTERM); c, s = fin(p, 10); ok("deja-bon : arrêté, jamais un succès même si l'essai finit bien", c == 143, (c, s))
    ecrit("rate", "0"); double = ("bash", "-c", '[ "$(cat rat?)" = 1 ] && exit 1; echo x > parti; sleep 1.2'); p = fond("deja-bon", "double", *dep, *double); attend(lambda: lu("parti")); ecrit("rate", "1"); q = o("deja-bon", "double", *dep, *double); c, s = fin(p); ecrit("rate", "0"); d = o("deja-bon", "double", *dep, *double)
    ok("deja-bon : deux ensemble, un raté : le succès de l'autre n'est pas retenu", c == 0 and q[0] == 1 and "déjà bon" not in d[1], (s, q, d))
    ecrit("k/a", "1"); e = ("deja-bon", "e", "--dep", "k", "--", "sleep", "1"); o(*e); ecrit("k/a", "3"); lire, bout = os.pipe(); os.set_blocking(bout, False)
    try:
        while True: os.write(bout, b" " * 1024)                 # un tuyau plein : le premier s'arrête pile avant d'oublier l'ancien succès
    except BlockingIOError: os.set_blocking(bout, True)
    p = subprocess.Popen([sys.executable, f"{ICI}/deja-bon.py", *e[1:]], cwd=T, env=ENV, stdout=bout, stderr=bout); os.close(bout); time.sleep(.6); q = fond(*e); time.sleep(.5)
    with open(lire, "rb") as f: s = f.read().decode("utf-8", "replace").strip()
    c = p.wait(); q = fin(q); ok("deja-bon : deux départs ensemble, aucun ne plante", c == 0 and q[0] == 0 and "Traceback" not in s, (c, s, q))

    # mémoire
    if ADMIN: saute("deja-bon : mémoire non inscriptible", "administrateur")
    else: os.makedirs(f"{T}/ferme", exist_ok=True); os.chmod(f"{T}/ferme", 0o555); c, s = o("deja-bon", "m", *dep, "echo", "joué", DEJA_BON=f"{T}/ferme/memo"); ok("deja-bon : mémoire non inscriptible, joué quand même et dit", c == 0 and "joué" in s.split("\n") and "rien n'est retenu" in s, s)
    c, s = plein("deja-bon", "m", *dep, "true"); d = plein("deja-bon", "m", "--attendu", "FINI", *dep, "echo", "FINI"); ok("deja-bon : disque plein, dit clairement", c == 0 and "pas retenu" in s and d[0] == 126 and "Traceback" not in d[1], (s, d))
    o("deja-bon", "abime", *dep, "true"); f = next(x for x in os.listdir(f"{T}/memo") if x.startswith("abime")); r = []
    for x in ("[]", '{"etat": {}}', '{"eta', ""): ecrit(f"memo/{f}", x); r.append(o("deja-bon", "abime", *dep, "true"))
    ok("deja-bon : mémoire abîmée, rejoué", all(c == 0 and not s for c, s in r), r)
    m = json.loads(lu(f"memo/{f}")); m["date"] += 1e8; ecrit(f"memo/{f}", json.dumps(m)); c, s = o("deja-bon", "abime", "--perime", 1, *dep, "true"); ok("deja-bon : horloge reculée, --perime rejoue", "périmé" in s, s)

    # dépôt git
    c, s = o("deja-bon", "a", "--", "true", cwd=app); ok("deja-bon : ni --dep ni git, refuse", c == 2, s)
    if not shutil.which("git"): return saute("deja-bon : suivi du dépôt git", "git absent")
    jeu = f"{T}/jeu"; os.makedirs(jeu); subprocess.call(["git", "init", "-q"], cwd=jeu, env=ENV); ecrit("jeu/.gitignore", "*.log\n"); ecrit("jeu/arme.txt", "degats 10\n")
    j = lambda: o("deja-bon", "arme", "--", "grep", "-q", "degats 10", "arme.txt", cwd=jeu); j(); ecrit("jeu/sortie.log", "x"); a = j(); ecrit("jeu/l'été\n2.txt", "x"); b = j(); d = j()
    ok("deja-bon : sans --dep, suit le dépôt git, neufs compris, ignorés exclus", "déjà bon" in a[1] and "2.txt" in b[1] and "déjà bon" in d[1], (a, b, d))
    ecrit("jeu/.git/index", "cassé"); c, s = j(); ok("deja-bon : git en panne, refuse au lieu de suivre à moitié", c == 2, s)


# --- file-places ---

def essaie_file_places():
    fp = lambda *a: ("file-places", "--ecart", "0", "--libre", "0", *a); parti = lambda n: attend(lambda: vit(n))
    c, s = o(*fp("--", "bash", "-c", "exit 7")); ok("file : rend le code de la commande", c == 7, s)
    r = [o(*fp("--", *x))[0] for x in (["commande-inconnue"], [ecrit("pas-x", "true")], ["bash", "-c", "kill -9 $$"])]; ok("file : introuvable 127, non exécutable 126, tuée 137", r == [127, 126, 137], r)
    def ensemble(n, *a, autres=()):
        ecrit("suivi"); g = "echo + >> suivi; sleep .5; echo - >> suivi"; ps = [fond(*fp(*a, *(autres[i:i+1] and ("--groupe", autres[i])), "--", "bash", "-c", g)) for i in range(n)]; cs = [fin(p)[0] for p in ps]
        v = haut = 0; t = lu("suivi").split()
        for x in t: v += 1 if x == "+" else -1; haut = max(haut, v)
        return haut, t.count("+"), cs == [0] * n
    r = ensemble(6, "--places", 2); ok("file : jamais plus de 2 sur 2 places, les 6 passent", r == (2, 6, True), r)
    r = ensemble(3, "--places", 4, "--ressource", "ecran"); ok("file : une ressource exclusive, un seul à la fois", r == (1, 3, True), r)
    r = ensemble(3, "--ressource", "ecran", autres=("a", "l'été à\nRome", "..")); ok("file : une ressource exclusive même entre groupes, noms bizarres compris", r == (1, 3, True) and not os.path.exists(f"{T}/entree"), r)
    p = fond(*fp("--", *dort(34).split())); parti(34); c, s = o("file-places", "--ecart", 0, "--libre", 10**9, "--patience", .5, "--", "true"); ok("file : mémoire trop juste, attend puis code 75", c == 75 and "mémoire" in s and "JAMAIS" in s, s)
    c, s = o("file-places", "--etat"); ok("file : --etat dit qui occupe", c == 0 and "place-1" in s and dort(34) in s, s); arrete(34); fin(p)
    c, s = o("file-places", "--libre", 10**9, "--", "true"); ok("file : le premier part même sans mémoire", c == 0 and "attention" in s, s)

    # l'ordre : A occupe, les autres arrivent l'un après l'autre
    def ordre(*demandes, places=1, tient=()):
        """demandes : (nom, options). Rend l'ordre des départs."""
        ecrit("ordre"); ps = [fond(*fp("--places", places, *tient, "--", *dort(35).split()))]; parti(35); billets = lambda: sum(x.startswith("billet-") for x in os.listdir(f"{T}/file/commun"))
        for nom, options in demandes:
            n = billets(); ps.append(fond(*fp("--places", places, *options, "--", "bash", "-c", f"echo {nom} >> ordre; sleep .3"))); attend(lambda: billets() > n or nom in lu("ordre"), 3); time.sleep(.2)
        avant = lu("ordre").split(); arrete(35); [fin(p) for p in ps]; return avant, lu("ordre").split()
    r = ordre(("a", ()), ("b", ()), ("c", ()), ("d", ())); ok("file : premier arrivé, premier parti", r == ([], list("abcd")), r)
    e = ("--ressource", "ecran"); r = ordre(("a", e), ("b", e), ("libre", ()), ("c", e), places=9, tient=e); ok("file : ordre gardé pour une ressource, qui n'en veut pas passe", r == (["libre"], ["libre", "a", "b", "c"]), r)
    r = ordre(("a", e + ("--ressource", "gpu")), ("b", ("--ressource", "gpu")), places=9, tient=e); ok("file : qui veut deux ressources n'est pas doublé sans fin", r == ([], ["a", "b"]), r)
    r = ordre(("seul", ("--seul",)), ("suivant", ()), places=3); ok("file : « seul » n'est pas doublé par les suivants", r == ([], ["seul", "suivant"]), r)
    t = time.time(); ps = [fond("file-places", "--ecart", 1, "--libre", 0, "--", "bash", "-c", "date +%s.%N >> departs; sleep 3") for _ in range(3)]; [fin(p) for p in ps]; v = sorted(map(float, lu("departs").split())); ok("file : --ecart sépare les départs", len(v) == 3 and min(v[1] - v[0], v[2] - v[1]) > .9, v)

    # durées, arrêts, coupures
    t = time.time(); c, s = o(*fp("--duree", .5, "--", "bash", "-c", f"{dort(36)}; true")); ok("file : --duree arrête tout, code 124", c == 124 and time.time() - t < 8 and not vit(36), s)
    p = fond(*fp("--places", 1, "--", "sleep", "1.5")); time.sleep(.5); c, s = o(*fp("--places", 1, "--duree", 1, "--", "bash", "-c", "sleep .3; echo FINI")); fin(p); ok("file : l'attente ne compte pas dans --duree", c == 0 and "FINI" in s, s)
    p = fond(*fp("--", "bash", "-c", f'trap "exit 0" TERM; {dort(37)} & wait')); parti(37); time.sleep(.2); os.kill(p.pid, signal.SIGTERM); c, s = fin(p); ok("file : arrêtée de l'extérieur, code 143 même si la commande finit bien", c == 143 and not vit(37), (c, s))
    p = subprocess.Popen(["nohup", sys.executable, f"{ICI}/file-places.py", "--ecart", "0", "--", *dort(2).split()], cwd=T, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL); parti(2); time.sleep(.2); os.kill(p.pid, signal.SIGHUP); c = p.wait(); ok("file : sous nohup, survit à la fermeture du terminal", c == 0, c)
    ecrit("fin"); p = fond(*fp("--places", 1, "--", "bash", "-c", f'trap "sleep .7; echo mort >> fin; exit" TERM; {dort(39)} & wait')); parti(39); time.sleep(.2); os.kill(p.pid, signal.SIGKILL); p.wait(); p.stdout.close()
    c, s = o(*fp("--places", 1, "--patience", 9, "--", "bash", "-c", "echo suivant >> fin")); ok("file : tuée net (kill -9), commande et enfants arrêtés, puis place rendue", c == 0 and lu("fin").split() == ["mort", "suivant"] and not vit(39), (s, lu("fin"))); arrete(39)
    c, s = o(*fp("--", "bash", "-c", f"{dort(40)} > /dev/null 2>&1 &")); ok("file : programme laissé en marche, dit", c == 0 and "en marche" in s, s); arrete(40)

    # appelée depuis elle-même
    moi = (sys.executable, f"{ICI}/file-places.py", "--patience", 2)
    c, s = o(*fp("--places", 1, "--", *moi, "--places", 1, "--", "echo", "dedans")); ok("file : appelée depuis elle-même, ne se bloque pas", c == 0 and "dedans" in s, s)
    c, s = o(*fp("--", *moi, "--ressource", "ecran", "--", "echo", "dedans")); ok("file : ressource demandée trop tard, refusée", c == 2 and "dedans" not in s.split(), s)
    c, s = o(*fp("--ressource", "ecran", "--", *moi, "--groupe", "autre", "--ressource", "ecran", "--", "echo", "dedans")); ok("file : ressource déjà tenue par l'appel du dehors, ne se bloque pas", c == 0 and "dedans" in s, s)
    c, s = plein("file-places", "--ecart", "0", "--", "echo", "parti"); ok("file : disque plein, part quand même", c == 0 and "parti" in s.split("\n"), s)
    if ADMIN: saute("file : dossier non inscriptible", "administrateur")
    else: os.makedirs(f"{T}/ferme", exist_ok=True); os.chmod(f"{T}/ferme", 0o555); c, s = o(*fp("--dossier", f"{T}/ferme/f", "--", "echo", "parti")); ok("file : dossier non inscriptible, code 75", c == 75 and "JAMAIS" in s, s)


# --- plusieurs ---

def essaie_plusieurs():
    pl = lambda *a, **k: o("plusieurs", "--libre", 0, *a, **k)
    c, s = pl("-j", 3, "--", "sleep .6; echo a", "sleep .6; echo b", "sleep .6; echo c"); e = float(re.search(r"([\d.]+) s écoulées", s).group(1)); ok("plusieurs : ensemble, code 0", c == 0 and e < 1.5 and s.count("bon ") >= 3, s)
    c, s = pl("--", "echo bien", "(echo panne; exit 3) | tail -1"); ok("plusieurs : erreur cachée par un tube, vue", c == 1 and "code 3" in s and "panne" in s, s)
    c, s = pl("--", "true", "kill -9 $$", "commande-inconnue"); ok("plusieurs : tuée 137, introuvable 127", c == 1 and "code 137" in s and "code 127" in s, s)
    c, s = pl("--attendu", "FINI", "--interdit", "ERREUR", "--", "echo FINI", "true", "echo ERREUR FINI"); ok("plusieurs : essai qui n'a pas tourné ou qui affiche une erreur, raté", c == 1 and "absent" in s and "présent" in s and "1 bon(s)" in s, s)
    c, s = pl("-j", 1, "--stop", "--", "false", "echo jamais"); ok("plusieurs : --stop, la suite est dite « pas lancé », code 1", c == 1 and "pas lancé" in s, s)
    c, s = pl("--duree", .5, "--", f"{dort(41)}; true"); ok("plusieurs : trop long, raté, enfants arrêtés", c == 1 and "plus de 0.5 s" in s and not vit(41), s)
    c, s = pl("--", f"{dort(42)} & echo a"); d, z = pl("--nettoie", "--", f"{dort(43)} & echo a"); ok("plusieurs : programme laissé en marche signalé, arrêté avec --nettoie", c == d == 0 and "en marche" in s and vit(42) and attend(lambda: not vit(43), 2), s + z); arrete(42)
    ecrit("vide.txt", "# rien\n"); c, s = pl("vide.txt"); d = pl("--", "true", ""); e = pl("--attendu", "", "--", "true"); ok("plusieurs : liste, commande ou texte vide, refusés", c == d[0] == e[0] == 2, (s, d, e))
    ecrit("l.txt", "court :: true\nlong :: sleep .7\nmoyen :: sleep .3\n"); pl("-j", 1, "l.txt"); c, s = pl("-j", 1, "l.txt"); v = re.findall(r"^bon  (\w+)", s, re.M); ok("plusieurs : la plus longue connue part d'abord", v == ["long", "moyen", "court"], s)
    c, s = pl("-j", 2, "--", "echo $ESSAI_PLACE $(ls -A $ESSAI_DOSSIER | wc -l) $ESSAI_DOSSIER; sleep .3", "echo $ESSAI_PLACE; sleep .3"); ok("plusieurs : place et dossier propres à chacun", c == 0 and re.search(r"s  1 0 /", s) and re.search(r"s  2$", s, re.M), s)

    ecrit("noms.txt", "\ufeffl'été à Rome :: echo un\r\nétape-2 :: echo deux\r\n".encode() + b"trois :: printf 'h\xe9las'\n"); c, s = pl("noms.txt", PYTHONIOENCODING="ascii"); ok("plusieurs : noms avec espace, accent, apostrophe ; liste Windows ; sortie mal codée", c == 0 and "3 bon(s)" in s, s)
    ecrit("noms.txt", "a b :: true\na_b :: true\n"); c, s = pl("noms.txt"); ok("plusieurs : deux noms trop proches, refusés", c == 2 and "double" in s, s)
    c, s = pl("--", "echo un\nfalse"); ok("plusieurs : commande sur plusieurs lignes", c == 1 and "1 raté" in s, s)
    p = fond("plusieurs", "--libre", 0, "--journaux", "j", "--", "sleep 3; echo tard"); attend(lambda: os.path.isdir(f"{T}/j")); time.sleep(.3); [fin(q) for q in [fond("plusieurs", "--journaux", "j", "--", "true") for _ in range(12)]]; pl("--journaux", "j", "--", "true"); c, s = fin(p)
    ok("plusieurs : douze autres passages n'effacent pas celui en cours", c == 0 and "tard" in s, s); v = sum(x.startswith("passage-") for x in os.listdir(f"{T}/j")); ok("plusieurs : les vieux passages sont effacés", v <= 12, v)
    ecrit("j/durees.json", "[]"); c, s = pl("--journaux", "j", "--", "true"); ok("plusieurs : durées abîmées, sans effet", c == 0, s)
    p = fond("plusieurs", "--libre", 0, "--", f"{dort(44)}; true"); attend(lambda: vit(44)); time.sleep(.2); os.kill(p.pid, signal.SIGKILL); p.wait(); p.stdout.close(); ok("plusieurs : tué net (kill -9), commandes et enfants arrêtés", attend(lambda: not vit(44))); arrete(44)
    p = fond("plusieurs", "--libre", 0, "-j", 1, "--", f"{dort(45)}; true", "echo jamais"); attend(lambda: vit(45)); time.sleep(.2); os.kill(p.pid, signal.SIGTERM); c, s = fin(p); ok("plusieurs : arrêté, code 143, la suite pas lancée", c == 143 and "pas lancé" in s and not vit(45), (c, s))
    ecrit("trop.txt", "x" * 200000 + "\ntrue\n"); c, s = pl("trop.txt"); ok("plusieurs : commande impossible à lancer, les autres continuent", c == 1 and "1 bon(s)" in s, s[-300:])
    c, s = plein("plusieurs", "--", "true", "true"); ok("plusieurs : disque plein, le résultat reste juste", c == 0 and "2 bon(s)" in s, s)
    if ADMIN: saute("plusieurs : journaux non inscriptibles", "administrateur")
    else: os.makedirs(f"{T}/ferme", exist_ok=True); os.chmod(f"{T}/ferme", 0o555); c, s = pl("--journaux", f"{T}/ferme/j", "--", "true"); ok("plusieurs : journaux non inscriptibles, code 2", c == 2, s)


# --- avant-apres ---

def essaie_avant_apres():
    aa = lambda *a: o("avant-apres", "--passages", 3, *a)
    c, s = aa("--avant", "sleep .3; echo 42", "--apres", "sleep .05; echo 42", "--sortie-identique", "--lancements", 1000, "--minutes", 1); ok("avant-apres : vrai gain, même résultat", c == 0 and "PLUS RAPIDE" in s and "identique : oui" in s and " rentable" in s, s)
    c, s = aa("--avant", "sleep .3; echo 42", "--apres", "sleep .05; echo 41", "--sortie-identique"); ok("avant-apres : plus rapide mais faux, refusé", c == 3 and "refusé" in s, s)
    c, s = aa("--avant", "sleep .05", "--apres", "sleep .3"); ok("avant-apres : plus lent, dit", c == 1 and "PLUS LENT" in s, s)
    bruit = "for i in 1 2 3 4 5 6 7 8 9; do :; done; true"; r = [o("avant-apres", "--avant", bruit, "--apres", bruit)[0] for _ in range(20)]; ok("avant-apres : 20 fois deux commandes identiques, presque aucun faux gain (1 toléré)", r.count(0) <= 1 and set(r) <= {0, 1}, r)
    ecrit("a", "10\n12\n11\n"); ecrit("b", "10,5\n9.8\n11.5\n"); d = lambda: o("avant-apres", "--durees-avant", "a", "--durees-apres", "b"); c, s = d(); ok("avant-apres : gain noyé dans le bruit", c == 1 and "PAS PROUVÉ" in s, s)
    ecrit("a", "10\n10.5\n11\n"); ecrit("b", "8.5\n9\n9.5\n"); c, s = d(); ecrit("a", "10\n10\n10.5\n11\n11\n"); ecrit("b", "8.5\n8.5\n9\n9.5\n9.5\n"); e = d(); ok("avant-apres : même écart, pas prouvé avec 3 passages, prouvé avec 5", c == 1 and "PAS PROUVÉ" in s and e[0] == 0, (s, e))
    ecrit("b", "5\n"); c, s = d(); ok("avant-apres : moins de 3 passages refusé", c == 2, s)
    r = []
    for x in ("nan\nnan\nnan\n", "0\n0\n0\n", "abc\n1\n1\n1\n"): ecrit("b", x); r.append(d())
    ok("avant-apres : durées qui n'en sont pas, code 2", all(c == 2 and "RAPIDE" not in s for c, s in r), r)
    pp = ("--produit-avant", "p", "--produit-apres"); c, s = aa("--avant", "sleep .2; echo 1 > p", "--apres", "true", *pp, "p"); ok("avant-apres : vieux produit resté là, pas pris pour une preuve", c == 3 and "PAS PROUVÉ" in s, s)
    c, s = aa("--avant", "mkdir -p r; echo 1 > r/a; echo 2 > r/b; sleep .2", "--apres", "echo 1 > r/a", "--produit-avant", "r", "--produit-apres", "r"); ok("avant-apres : un fichier oublié parmi d'autres, vu", c == 3 and "r/b" in s, s)
    c, s = aa("--avant", "sleep .2; echo 1 > p", "--apres", "echo 1 > q", *pp, "q"); ok("avant-apres : deux produits identiques", c == 0, s)
    m = "mkdir -p {0}; echo 1 > {0}/a; ln -sfn /{1} {0}/l"; c, s = aa("--avant", "sleep .2;" + m.format("l1", "usr"), "--apres", m.format("l2", "etc"), "--produit-avant", "l1", "--produit-apres", "l2"); d = aa("--avant", "sleep .2;" + m.format("m1", "rien"), "--apres", m.format("m2", "rien"), "--produit-avant", "m1", "--produit-apres", "m2")
    ok("avant-apres : liens comparés, même morts", c == 3 and "NON" in s and d[0] == 0, (s, d))
    c, s = aa("--avant", "date +%N", "--apres", "date +%N", "--sortie-identique"); ok("avant-apres : résultat qui change tout seul, dit", c == 3 and "IMPOSSIBLE" in s, s)
    c, s = aa("--avant", "sleep .3", "--apres", "sleep .3 &"); ok("avant-apres : travail continué en fond, pas un gain", c == 3 and "PAS COMPARABLES" in s, s)
    r = [aa("--avant", "true", "--apres", x)[0] for x in ("exit 9", "false | cat", "commande-inconnue", "kill -9 $$")]; ok("avant-apres : commande ratée, code 4", r == [4] * 4, r)
    c, s = aa("--avant", "true", "--apres", "true", "--journal", "pas-la/j"); ok("avant-apres : journal impossible, code 2", c == 2, s)
    p = fond("avant-apres", "--avant", f"{dort(46)}; true", "--apres", "true"); attend(lambda: vit(46)); time.sleep(.2); os.kill(p.pid, signal.SIGTERM); c, s = fin(p); ok("avant-apres : arrêté, ne laisse rien tourner", c == 143 and not vit(46), (c, s)); arrete(46)


# --- ou-passe-le-temps ---

def essaie_ou_passe_le_temps():
    h = lambda x: f"2026-01-01T10:{x//60:02d}:{x%60:02d}.000Z"; L = []; temps = lambda *a: o("ou-passe-le-temps", *a)
    def u(t, i, cmd, outil="Bash"): L.append({"type": "assistant", "timestamp": h(t), "message": {"content": [{"type": "tool_use", "id": i, "name": outil, "input": {"command": cmd} if outil == "Bash" else {"file_path": "x"}}]}})
    def r(t, i, txt="ok"): L.append({"type": "user", "timestamp": h(t), "message": {"content": [{"type": "tool_result", "tool_use_id": i, "content": txt}]}})
    L.append({"type": "user", "timestamp": "2026-01-01T02:00:00.000Z", "message": {"content": "vas-y"}}); L.append({"type": "assistant", "timestamp": h(0), "message": {"content": [{"type": "text", "text": "ok"}]}})
    u(10, "a", "pytest tests"); r(110, "a", "file : parti après 25.0 s d'attente (place-1)\nfile : abandon après 15 s, la commande n'est JAMAIS partie"); u(120, "b", "pytest tests"); r(180, "b"); u(190, "c", "x", "Edit"); r(191, "c"); u(200, "d", "pytest tests"); u(200, "e", "sleep 30"); r(230, "e"); r(260, "d")
    u(270, "f", "cat > t.py <<'F'\nimport pytest\npytest tests\nF"); r(271, "f"); L.append({"type": "assistant", "timestamp": h(280), "message": {"content": [{"type": "text", "text": "fini"}]}}); L.append({"type": "user", "timestamp": h(880), "message": {"content": "merci"}})
    ecrit("tr/agent-1.jsonl", "\n".join(map(json.dumps, L)) + "\nligne cassée\n"); os.symlink("nulle-part", f"{T}/tr/mort.jsonl"); c, s = temps("tr"); z = " ".join(s.split())
    ok("temps : essais 180 s sur 280, file 40 s, la personne à part, vieille date ignorée", c == 0 and "4.7 min cumulées, plus 10.0 min à attendre une personne" in z and "64 % 3.0 min 3 essais" in z and "14 % 40.0 s attendre son tour" in z, s)
    ok("temps : deux outils ensemble ne comptent pas double", "attendre sans rien faire" not in s.split("plus longues")[0], s)
    ok("temps : essais relancés, dont un sans rien écrire", "même commande : 2, dont 1 sans fichier" in s, s)
    c, s = temps("--note", "n.tsv", "--", "bash", "-c", "sleep .2; exit 5"); temps("--note", "n.tsv", "--", "true", "a\r\nb\tc", b"\xe9".decode("utf-8", "surrogateescape")); d = temps("n.tsv", "--regle", "mien=sleep"); ok("temps : --note rend le code, la liste se relit, noms bizarres compris", c == 5 and d[0] == 0 and "mien" in d[1] and "true a b c" in d[1], (c, d))
    c, s = temps("--note", "pas-la/n.tsv", "--", "bash", "-c", "exit 5"); ok("temps : note impossible à écrire, le code de la commande est gardé", c == 5 and "pas notée" in s, s)
    r2 = [temps("--note", "n.tsv", "--", x)[0] for x in ("commande-inconnue", ecrit("pas-x", "true"))]; ok("temps : introuvable 127, non exécutable 126", r2 == [127, 126], r2)
    p = fond("ou-passe-le-temps", "--note", "coupe.tsv", "--", *dort(47).split()); attend(lambda: vit(47)); time.sleep(.2); os.kill(p.pid, signal.SIGTERM); c, s = fin(p); ok("temps : commande coupée, arrêtée et notée", c == 143 and "sleep 47" in lu("coupe.tsv") and not vit(47), (c, lu("coupe.tsv"))); arrete(47)
    L.clear(); u(0, "a", "pytest \ud83d"); r(60, "a"); ecrit("tr2/a.jsonl", "\n".join(map(json.dumps, L))); c, s = temps("tr2"); ok("temps : commande à moitié codée, lue quand même", c == 0 and "pytest" in s, s)
    ecrit("main.tsv", "30\tnpm test\n12,5\tdotnet build\n"); c, s = temps("main.tsv"); ok("temps : liste faite à la main", c == 0 and "essais et contrôles" in s and "fabrication" in s, s)
    # le même programme, sain puis avec un sommeil remis exprès ; lancé par bash : c'est le calcul de l'ENFANT qui compte
    ecrit("sain.py", "import time\nwhile time.process_time() < 5.5: pass\n"); ecrit("endormi.py", "import time\ntime.sleep(5.5)\n"); note = lambda x: fond("ou-passe-le-temps", "--note", f"{x}.tsv", "--", "bash", "-c", f"python3 {x}.py; exit 3")
    r3 = [fin(p)[0] for p in [note("sain"), note("endormi")]]; c, s = temps("endormi.tsv"); ok("temps : sommeil remis exprès, signalé ; code gardé", r3 == [3, 3] and c == 0 and "dort ou attend (" in s and "bash -c python3 endormi.py" in s.split("dort ou attend (")[-1], (r3, lu("endormi.tsv"), s))
    c, s = temps("sain.tsv"); ok("temps : long calcul fait par un enfant, pas d'alerte", c == 0 and "sain.py" in s and "dort ou attend" not in s, lu("sain.tsv") + s)
    n = lambda *l: ecrit("d.tsv", "".join(f"{100*i}\t{x}\n" for i, x in enumerate(l))); n("60.00\t0\tcalcul=0.10\tpython3 file-places.py -- npm test", "60.00\t143\tcalcul=0.10\tnpm test", "60.00\t124\tcalcul=0.10\ttimeout 60 npm test", "4.90\t0\tcalcul=0.00\tcourt", "60.00\t0\tcalcul=15.00\tquart", "60.00\t0\tcalcul=300.00\tdix coeurs")
    c, s = temps("d.tsv"); ok("temps : file, commande coupée, courte, ou qui calcule : pas d'alerte, et c'est dit", c == 0 and "dort ou attend" not in s and "pas jugées : 3 " in s, s)
    n("60.00\t0\tnpm test", "60.00\t0\tcalcul=14.90\tpresque rien"); c, s = temps("d.tsv"); ok("temps : ancienne note lue sans alerte, à côté d'une nouvelle signalée", c == 0 and "2.0 min cumulées" in s and "dort ou attend, 1 commande(s), 60.0 s" in s and "] npm test" in s and "calcul=" not in s, s)
    essaie_ou_passe_le_temps_pauses()


def essaie_ou_passe_le_temps_pauses():
    b = time.time() - 7200; h = lambda x: time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(b + x)); L = []; temps = lambda *a: o("ou-passe-le-temps", *a)
    def a(t, *c): L.append({"type": "assistant", "timestamp": h(t), "message": {"content": list(c) or [{"type": "text", "text": "ok"}]}})
    def u(t, i, outil, cmd=""): a(t, {"type": "tool_use", "id": i, "name": outil, "input": {"command": cmd}})
    def r(t, i): L.append({"type": "user", "timestamp": h(t), "message": {"content": [{"type": "tool_result", "tool_use_id": i, "content": "ok"}]}})
    def pose(): ecrit("pa/s.jsonl", "\n".join(map(json.dumps, L)) + "\n"); return temps("pa")
    a(0); u(0, "a", "Edit"); r(1200, "a"); u(1200, "b", "Edit"); r(1260, "b"); a(1320); a(2520); u(2520, "c", "Bash", "pytest tests"); r(3120, "c"); c, s = pose()
    ok("temps : 20 min pour un Edit et 20 min de vide, mis à part ; un long essai et une courte réflexion, gardés", c == 0 and "12.0 min cumulées, plus 40.0 min de pause probable" in s and "10.0 min      1  essais" in s and "60.0 s         réfléchir" in s, s)
    L.clear(); a(0); u(0, "q", "AskUserQuestion"); r(1200, "q"); u(1200, "w", "Bash", "pytest tests"); u(1200, "x", "Edit"); r(1201, "x"); r(2400, "w"); c, s = pose()
    ok("temps : question à la personne comptée comme telle, essai de 20 min lancé avec un autre outil pas pris pour une pause", c == 0 and "20.0 min cumulées, plus 20.0 min à attendre une personne" in s and "pause probable" not in s, s)
    c, s = temps("pa", "--depuis", "1.68"); ok("temps : --depuis coupe dans une même conversation", c == 0 and "20.0 min cumulées" in s and "personne" not in s, s)
    ok("temps : --jours et --depuis ensemble, refusés", temps("pa", "--jours", 1, "--depuis", 2)[0] == 2)


def essaie_cout_par_tache():
    from datetime import datetime
    L = []; cout = lambda *a: o("cout-par-tache", "t.jsonl", *a); iso = lambda x: datetime.fromtimestamp(datetime.fromisoformat("2026-01-01 " + x).timestamp()).astimezone().isoformat()
    def rep(x, n, m): L.append({"type": "assistant", "timestamp": iso(x), "message": {"id": n, "usage": {"input_tokens": m * 10**6, "output_tokens": 0}}})
    def taches(*l): ecrit("t.jsonl", "".join(json.dumps(dict(zip(("nom", "debut", "fin"), (n, "2026-01-01 " + d, "2026-01-01 " + f)), **k)) + "\n" for n, d, f, k in l))
    rep("10:05:00", "a", 4); rep("10:05:01", "a", 4); rep("10:25:00", "b", 2); rep("10:35:00", "u", 1); rep("10:50:00", "h", 9); rep("11:05:00", "c", 3); rep("08:00:00", "vieux", 50)
    ecrit("cpt/s.jsonl", "\n".join(map(json.dumps, L)) + "\n\"usage\" cassée\n"); j = lambda *a: json.loads(cout("cpt", "--json", *a)[1])
    A, B, U, C = ("A", "10:00", "10:10", {}), ("B", "10:20", "10:40", {}), ("U", "10:30", "10:36", {}), ("C", "11:00", "11:10", {}); taches(A, B, U, C); d = j()
    ok("coût : réponse en double comptée une fois, hors tâche à part, vieille ignorée", (d["total"], d["entre_les_taches"], d["cout_reel"]) == (10, 9, 2.5), d)
    c, s = cout("cpt"); ok("coût : l'urgence n'est pas comptée à la tâche en pause", "2.00 M  B" in s and "1.00 M  U" in s, s)
    d = j("--reprise", "C=A"); ok("coût : une tâche reprise ne compte plus comme bonne, son coût reste", (d["total"], d["restees_bonnes"], d["cout_reel"]) == (10, 3, 3.33), d)
    taches(A, ("B", "10:20", "10:40", {"abandon": "raté"}), C); d = j(); ok("coût : un abandon coûte et ne compte pas", (d["total"], d["restees_bonnes"], d["cout_reel"]) == (10, 2, 5), d)
    d = j("--reprise", "C=A"); ok("coût : taux de rebut, abandon et reprise comptés ; bon du premier coup", (d["taux_rebut"], d["premier_coup"]) == (.6, 0), d)
    r = [cout("cpt", "--reprise", "C=Z")[0], cout("absent")[0]]; taches(("X", "12:00", "12:10", {})); r.append(cout("cpt")[0]); taches(A, A); r.append(cout("cpt")[0]); ok("coût : reprise inconnue, dossier absent, aucun token, nom en double : code 2", r == [2, 2, 2, 2], r)


def essaie_ou_partent_les_tokens():
    from datetime import datetime, timedelta
    midi = datetime.now().astimezone().replace(hour=12, minute=0, second=0, microsecond=0) - timedelta(days=1); L = {"s.jsonl": [], "agent-1.jsonl": []}
    def rep(f, n, lu, dit, jours=0): L[f].append(json.dumps({"timestamp": (midi - timedelta(days=jours)).isoformat(), "message": {"id": n, "usage": {"cache_read_input_tokens": lu * 10**7, "output_tokens": dit * 10**6}}}))
    rep("s.jsonl", "a", 5, 0); rep("s.jsonl", "a", 5, 1); rep("s.jsonl", "vieux", 90, 0, 30); rep("agent-1.jsonl", "b", 25, 1); rep("agent-1.jsonl", "c", 5, 0, 1); L["s.jsonl"] += ["\"usage\" cassée", '{"message": "x", "usage": 1}']
    for f, l in L.items(): ecrit(f"opt/{f}", "\n".join(l) + "\n")
    c, s = o("ou-partent-les-tokens", "opt", "--json"); d = json.loads(s) if c == 0 else {}; ok("tokens : total, relu, part et prix de l'agent ; réponse coupée en deux comptée une fois, vieille ignorée", [d.get(k) for k in ("total", "part_relue", "part_agents", "agents", "cout_moyen_agent")] == [45, .778, .778, 1, 35], s)
    ecrit("pr/s.jsonl", "".join(json.dumps({"timestamp": midi.isoformat(), "message": {"id": n, "model": m, "usage": u}}) + "\n" for n, m, u in (("a", "claude-opus-5-6", {"cache_read_input_tokens": 10**8}), ("b", "claude-fable-5-2", {"cache_read_input_tokens": 10**8}), ("c", "claude-opus-5", {"cache_read_input_tokens": 10**8}))))
    ecrit("ph/s.jsonl", json.dumps({"timestamp": midi.isoformat(), "message": {"id": "a", "model": "claude-opus-5-6", "usage": {"cache_creation_input_tokens": 3 * 10**6, "cache_creation": {"ephemeral_1h_input_tokens": 10**6, "ephemeral_5m_input_tokens": 2 * 10**6}}}}) + "\n")
    ok("tokens : la relecture suit le tarif du modèle", json.loads(o("ou-partent-les-tokens", "pr", "--json")[1])["total"] == 17.5); ok("tokens : garder une heure coûte 2, cinq minutes 1,25", json.loads(o("ou-partent-les-tokens", "ph", "--json")[1])["total"] == 4.5)
    ok("tokens : chaque jour à part", [x["total"] for x in d.get("jours", {}).values()] == [5, 40], s)
    ecrit("vide/x.jsonl", "{}\n"); r = [o("ou-partent-les-tokens", x)[0] for x in ("vide", "absent")]; ok("tokens : rien à compter ou dossier absent : code 2", r == [2, 2], r)


def essaie_ce_qui_reste():
    import shutil
    if not shutil.which("git"): ok("ce-qui-reste : pas de git ici, contrôle non fait", True); return
    def g(*x): subprocess.run(["git", "-C", os.path.join(T, "gr"), "-c", "user.name=x", "-c", "user.email=x@x", "-c", "commit.gpgsign=false", *x], check=True, capture_output=True)
    def pose(n, t): ecrit("gr/" + n, t); g("add", "-A"); g("commit", "-qm", n)
    L = lambda m, n: "".join(f"{m} {i}\n" for i in range(n))
    os.makedirs(os.path.join(T, "gr"), exist_ok=True); g("init", "-q"); pose("vieux.py", L("bloc", 50))
    pose("a.py", L("a", 10)); pose("a.py", L("neuf", 4) + "".join(f"a {i}\n" for i in range(4, 10))); pose("note.txt", L("n", 30))
    c, s = o("ce-qui-reste", "gr", "--json"); d = json.loads(s) if c == 0 else {}
    ok("reste : 14 lignes écrites, 10 encore là ; arrivée en bloc et texte laissés de côté", [d.get("ecrites"), d.get("restees")] == [14, 10], s)
    g("mv", "a.py", "b.py"); g("commit", "-qm", "renomme"); s = o("ce-qui-reste", "gr", "--json")[1]; ok("reste : un fichier renommé n'est pas du rebut", json.loads(s)["restees"] == 10, s)
    ok("reste : pas un dépôt git : code 2", o("ce-qui-reste", "/")[0] == 2)


def essaie_vieilles_sorties():
    from datetime import datetime, timedelta
    h = datetime.now().astimezone() - timedelta(hours=1); L = []
    def l(m): L.append(json.dumps({"timestamp": (h + timedelta(seconds=len(L))).isoformat(), "message": m}))
    def rep(n, lu, i=None): l({"id": n, "usage": {"cache_read_input_tokens": lu}, "content": [{"type": "tool_use", "id": i, "name": "Bash", "input": {"command": "ls"}}] if i else []})
    def sort(i, rate=False): l({"content": [{"type": "tool_result", "tool_use_id": i, "content": "z" * 35000, "is_error": rate}]})
    rep("a", 100000, "u1"); sort("u1"); rep("b", 100000, "u2"); sort("u2", True); rep("c", 100000); rep("d", 40000); ecrit("vs/s.jsonl", "\n".join(L) + "\n")
    c, s = o("vieilles-sorties", "vs", "--json"); d = json.loads(s) if c == 0 else {}
    ok("sorties : relues à chaque réponse, oubliées après un résumé", [d.get("part_vieilles_sorties"), d.get("relu_par_jeton_entre")] == [.088, 1.5], s)
    ok("sorties : appel répété et appel en erreur comptés", [d.get("appels"), d.get("repetes"), d.get("en_erreur")] == [2, .5, .5], s)
    ok("sorties : rien à compter : code 2", o("vieilles-sorties", "absent")[0] == 2)


def essaie_memoire_perdue():
    from datetime import datetime, timedelta
    h = datetime.now().astimezone() - timedelta(hours=5); L = []
    def rep(n, sec, ecrit_, relu, mod=""): L.append(json.dumps({"timestamp": (h + timedelta(seconds=sec)).isoformat(), "message": {"id": n, "model": mod, "usage": {"cache_creation_input_tokens": ecrit_, "cache_read_input_tokens": relu}}}))
    rep("a", 0, 100000, 0); rep("b", 30, 0, 100000); rep("c", 630, 100000, 0); rep("d", 660, 0, 100000); ecrit("mp/agent-1.jsonl", "\n".join(L) + "\n")
    c, s = o("memoire-perdue", "mp", "--json"); d = json.loads(s).get("agents", {}) if c == 0 else {}
    ok("mémoire : contexte repayé après 10 min d'attente, vu une fois", [d.get("sans_cache"), d.get("apres_une_attente", {}).get("5 à 60 min")] == [1, 1], s)
    ok("mémoire : surcoût de 1,15 fois le contexte", d.get("part") == round(115000 / 270000, 3), s)
    L.clear(); rep("e", 0, 100000, 0, "claude-opus-5-6"); rep("f", 600, 100000, 0, "claude-opus-5-6"); ecrit("mo/agent-2.jsonl", "\n".join(L) + "\n"); s = o("memoire-perdue", "mo", "--json")[1]; ok("mémoire : surcoût de 1,20 fois le contexte sur Opus 5.6", json.loads(s)["agents"]["part"] == .48, s)
    L.clear(); v = -40 * 86400; rep("g", v, 100000, 0); rep("i", v + 600, 100000, 0); rep("j", 0, 100000, 0); rep("k", 600, 100000, 0); ecrit("mj/agent-3.jsonl", "\n".join(L) + "\n")
    m, p = [json.loads(o(x, "mj", "--jours", 30, "--json")[1]) for x in ("memoire-perdue", "ou-partent-les-tokens")]; t = json.loads(o("memoire-perdue", "mj", "--json")[1])
    ok("mémoire : --jours ne compte que la période, et le même total que ou-partent-les-tokens", [m["agents"]["cout_millions"], p["total"], t["agents"]["cout_millions"]] == [.25, .25, .5] and m["agents"]["sans_cache"] == 2 and m["du"] != t["du"], (m, p, t))
    r = [o("memoire-perdue", "mj", "--jours", *x)[0] for x in ([], ["x"], [0], ["nan"])]; ok("mémoire : --jours illisible, refusé", r == [2] * 4, r)
    ok("mémoire : rien à compter : code 2", o("memoire-perdue", "absent")[0] == 2)


def essaie_antiseche():
    from datetime import date, timedelta
    j = date.today(); c = "# Pompe\n\nLa pompe **s'arrête** à 0,05 bar.\n\n## Filtre\n\nLe filtre se change toutes les 1 200 heures.\n"
    def fiche(n, perime, tete=True): ecrit(f"as/{n}.md", (f"---\nsource: essai\nversion: 1\ndate: {j}\nperime: {perime}\n---\n" if tete else "") + c)
    fiche("pompe", j + timedelta(9)); fiche("vieille", j - timedelta(1)); fiche("nue", j, False)
    def v(texte): ecrit("rep.md", texte); return o("antiseche", "verifie", "rep.md", "--fiches", "as")
    P = "La pompe s'arrête à 0,05 bar."
    for nom, texte, code in (("preuve juste", f'Arrêt à 0,05 bar [pompe: "{P}"]', 0), ("apostrophe et point décimal", "Arrêt à 0.05 bar [pompe: « La pompe s’arrête à 0,05 bar »]", 0),
        ("grand nombre", 'Tous les 1200 h [pompe: "se change toutes les 1 200 heures"]', 0), ("passage inventé", 'Arrêt [pompe: "La pompe explose à 0,05 bar."]', 1),
        ("fiche inconnue", f'Vrai [turbine: "{P}"]', 1), ("chiffre changé", f'Arrêt à 0,5 bar [pompe: "{P}"]', 1), ("chiffre sans preuve", "Arrêt à 0,05 bar.", 1),
        ("citation trop courte", 'Vrai [pompe: "La"]', 1), ("fiche périmée", f'Arrêt [vieille: "{P}"]', 1), ("fiche sans source", f'Arrêt [nue: "{P}"]', 1),
        ("une bonne, une fausse", f'Arrêt [pompe: "{P}"] [pompe: "Le filtre est éternel"]', 1), ("aucune preuve citée", "Tout va bien.", 3)):
        r = v(texte); ok("antisèche : " + nom, r[0] == code, r)
    c1, s = o("antiseche", "cherche", "quand changer le filtre ?", "--fiches", "as"); ok("antisèche : le bon passage d'abord", c1 == 0 and "1 200" in s.split("===")[1], s)
    ecrit("opt/x.md", "# x\n\n--max-un\nvaut 1\n\n--max-deux\nvaut 2\n"); s = o("antiseche", "cherche", "que vaut --max-deux", "--fiches", "opt", "-n", "1")[1]; ok("antisèche : options voisines pas confondues", "vaut 2" in s and "vaut 1" not in s, s)
    ok("antisèche : hors sujet, rien d'inventé", o("antiseche", "cherche", "recette de la tarte", "--fiches", "as")[0] == 1)
    a, b = [o("antiseche", "nouvelle", "neuve", "--fiches", "as")[0] for _ in "12"]; ok("antisèche : une fiche n'est jamais écrasée", a == 0 and b != 0)
    ok("antisèche : nom hors du dossier refusé", o("antiseche", "nouvelle", "../dehors", "--fiches", "as")[0] != 0 and not os.path.exists(f"{T}/dehors.md"))


def essaie_poids():
    m = os.path.join(T, "poids.json"); py = shutil.which("python3") or sys.executable; k = {"POIDS": m}
    def pese(n, mo, code=0): return o("poids", "mesure", n, "--", py, "-c", f"import time,sys;x=b'1'*({mo}<<20);time.sleep(.6);sys.exit({code})", **k)[0]
    def dit(n, *a): return o("poids", "combien", n, *a, **k)
    c, s = dit("neuf"); ok("poids : jamais mesuré, un seul", c == 0 and s.startswith("1 : jamais"), s)
    for mo in (60, 200, 60): pese("a", mo)
    h = [x[0] for x in json.loads(lu(m))["a"]]; ok("poids : trois mesures justes", len(h) == 3 and 190 <= max(h) <= 240 and min(h) < 100, h)
    s = dit("a", "--reserve", "0")[1]; ok("poids : calé sur le plus haut, pas sur la moyenne", f"{max(h) * 1.2:.0f} Mo ;" in s, s)
    c, s = dit("a", "--reserve", "99999999"); ok("poids : la réserve de la personne est gardée, code 1", c == 1 and s.startswith("0 : PAS LA PLACE"), s)
    n = int(dit("a", "--reserve", "0")[1].split()[0]); ok("poids : jamais plus que la moitié des cœurs", 0 <= n <= max(1, (os.cpu_count() or 2) // 2), n)
    s = dit("a", "--reserve", "0", "--jeu")[1]; ok("poids : quelqu'un joue, un seul au plus", int(s.split()[0]) <= 1, s)
    ok("poids : un essai raté rend son code et n'est pas retenu", pese("b", 20, 3) == 3 and "b" not in json.loads(lu(m)))
    q = [fond("poids", "mesure", "d", "--", "sleep", "0.5", **k) for _ in range(6)]; [fin(x) for x in q]; ok("poids : six mesures en même temps, aucune perdue", len(json.loads(lu(m))["d"]) == 6)
    ok("poids : commande introuvable, code 127", o("poids", "mesure", "e", "--", "commande-absente", **k)[0] == 127)
    p = fond("poids", "mesure", "f", "--", *dort(48).split(), **k); attend(lambda: vit(48)); os.kill(p.pid, signal.SIGTERM); v = attend(lambda: p.poll() is not None and not vit(48)); arrete(48); c, s = fin(p); ok("poids : arrêté, la commande aussi", v and c == 130 and "f" not in json.loads(lu(m)), (c, s))
    # L'arrêt tombe pendant le ménage de Python (__del__) : une exception y serait perdue, et la commande continuerait
    ecrit("piege.py", f"""import importlib.util as u, os, signal, sys
s = u.spec_from_file_location('p', {ICI + '/poids.py'!r}); p = u.module_from_spec(s); s.loader.exec_module(p)
class M:
    def __del__(self): os.kill(os.getpid(), signal.SIGTERM); sum(range(1000))
fait = []
def arbre(n):
    if not fait: fait.append(1); M()
    return 1
p.arbre = arbre; sys.exit(p.mesure('g', {dort(4).split()!r}))
"""); c, s = fin(subprocess.Popen([sys.executable, f"{T}/piege.py"], cwd=T, env=dict(ENV, **k), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)); ok("poids : arrêté pendant le ménage de Python, l'arrêt n'est pas perdu", c == 130 and not vit(4), (c, s))
    L = int(re.search(r"MemAvailable:\s+(\d+)", open("/proc/meminfo").read())[1]) // 1024; gros = "import time\nb=[]\nfor i in range(12): b.append(bytearray(b'x' * 10**8)); time.sleep(.1)\ntime.sleep(30)"
    r = [o("poids", "garde", *x, **k)[0] for x in ((10**8, "--", "true"), (1, "--", "bash", "-c", "exit 7"), (1, "--minutes", ".01", "--", *dort(47).split()), (1, "--", "commande-absente"), ("x", "--", "true"), (1, "--reserve", "--", "true"))]; ok("poids : garde, refus 3, code gardé, trop long 5, introuvable 127, mauvais usage 2", r == [3, 7, 5, 127, 2, 2] and not vit(47), r)
    if L < 4000: saute("poids : garde, mémoire basse", "moins de 4 Go libres ici")
    else: c, s = o("poids", "garde", 1, "--reserve", L - 600, "--", sys.executable, "-c", gros, **k); ok("poids : garde, la réserve est entamée, tout est coupé, code 4", c == 4, (c, s))
    ok("poids : mauvais usage, code 2", o("poids", "rien", **k)[0] == 2)


def essaie_devis():
    from datetime import datetime, timedelta
    def carnet(*l, brut=False):          # une tâche par jour, sauf « brut » : sinon elles se recouvriraient
        L = [dict({"nom": f"t{i}", "debut": "2026-01-01 10:00", "fin": "2026-01-01 11:00"}, **k) for i, k in enumerate(l)]
        for i, k in enumerate(L):
            for x in ("debut", "fin"):
                if k[x] and not brut: k[x] = k[x].replace("2026-01-01", (datetime(2026, 1, 1) + timedelta(days=i)).strftime("%Y-%m-%d"))
        ecrit("c.jsonl", "".join(json.dumps(k) + "\n" for k in L))
    def t(idee, reel, **k): return dict({"idee": idee, "debut": "2026-01-01 10:00", "fin": f"2026-01-01 {10 + reel // 60}:{reel % 60:02d}"}, **k)
    def j(*a): c, s = o("devis", "c.jsonl", *a, "--json"); return c, json.loads(s) if s.startswith("{") else s
    carnet(t(60, 92)); c, d = j("--duree", 40); s = o("devis", "c.jsonl", "--duree", 40)[1]; ok("devis : une seule tâche, aucune fausse fourchette", "pas de fourchette" in s and "entre" not in s, s); ok("devis : une heure annoncée, 1 h 32 réelle, 40 min deviennent 61", c == 0 and d["minutes"] == [61.33] * 3 and d["confiance"] == "faible", d)
    carnet(t(10, 10), t(10, 20), t(10, 90)); d = j("--duree", 10)[1]; ok("devis : le milieu, pas la moyenne ; fourchette entière", d["minutes"] == [10, 20, 90], d)
    carnet(t(10, 10), t(10, 500, abandon="raté"), t(10, 400, fin=""), {}); d = j("--duree", 10)[1]; ok("devis : abandon, tâche ouverte et tâche sans idée écartés", d["taches"] == 1 and d["minutes"][1] == 10, d)
    carnet(*[t(10, 10)] * 6, *[t(10, 30, genre="porte")] * 5); a, b = j("--duree", 10, "--genre", "porte")[1], j("--duree", 10, "--genre", "mur")[1]; ok("devis : cinq du même genre suffisent, sinon toutes et c'est dit", (a["minutes"][1], a["genre_suffisant"], b["minutes"][1], b["genre_suffisant"]) == (30, True, 10, False), (a, b))
    carnet(*[t(10, 10)] * 18, t(10, 1), t(10, 590)); d = j("--duree", 10)[1]; ok("devis : à 20 tâches, les cas extrêmes ne font plus la fourchette", d["minutes"] == [10, 10, 10] and d["confiance"] == "bonne", d)
    carnet(t(10, 10, idee_tokens=1, tokens=2)); r = [j("--duree", 10, "--tokens", 2, "--takt", x)[0] for x in (3, 4)]; ok("devis : au-dessus du takt, code 1 ; juste au takt, code 0", r == [1, 0], r)
    d = j("--duree", 10, "--tokens", 2, "--prix", 4); s = j("--duree", 10, "--prix", 4)[0]; ok("devis : 2 M pensés, 4 M probables, à 4 le million font 16 ; un prix sans tokens est refusé", d[1]["argent"][1] == 16 and s == 2, (d, s))
    carnet(t(10, 60, tokens=2, wh=500), t(10, 30, tokens=1, abandon="raté"), t(10, 30)); d = j("--projet", "--prix", 4, "--kwh", 0.2)[1]; s = o("devis", "c.jsonl", "--projet")[1]
    ok("devis : fiche du projet, l'abandon coûte aussi", (d["minutes"], d["tokens"], d["argent"], d["wh"], d["electricite"], d["abandons"]) == (120, [3, 2], 12, [500, 1], .1, 1), d); ok("devis : fiche, une donnée absente est dite", "connu pour 2 tâches sur 3" in s and "connu pour 1 tâches sur 3" in s, s)
    carnet(*[t(10, 20, devis=[5, 10, 15])] * 5, *[t(10, 11, devis=[5, 10, 15])] * 5); d = j("--bilan")[1]; ok("devis : le bilan voit la prévision s'améliorer", (d["dans_la_fourchette"], d["avant"], d["apres"]) == (5, 1, .1), d)
    carnet(t(10, 10, refus=0), t(10, 10, refus=6), t(10, 10, refus=0), t(10, 10), t(10, 10, abandon="raté"), t(10, 10, refus=0, reprise_de="t2")); d = j("--duree", 10)[1]; ok("devis : qualité, un refus, un abandon et une tâche reprise ne sont pas bons du premier coup", d["premier_coup"] == [1, 4], d)
    carnet(t(10, 10)); d = j("--duree", 10)[1]; ok("devis : aucun résultat noté, qualité inconnue et pas 100 %", d["premier_coup"] is None, d)
    carnet(t(60, 30, idee_tokens=2, tokens=1), t(60, 62, idee_tokens=2, tokens=3), t(60, 90, devis=[70, 95, 120]), t(60, 100), t(60, 500, abandon="raté"), {}); d = j("--bilan")[1]; ok("devis : en avance, à l'heure, en retard ; l'annonce est le devis quand il existe ; abandon écarté", [d["temps"][k] for k in ("taches", "a_temps", "en_avance", "avance", "en_retard", "retard", "annonce", "reel")] == [4, 3, 1, 30, 1, 40, 275, 282], d); ok("devis : coût annoncé contre coût réel", [d["cout"][k] for k in ("taches", "a_temps", "avance", "retard", "annonce", "reel")] == [2, 1, 1, 1, 4, 4], d)
    carnet(*[t(60, 30)] * 6); d = j("--bilan")[1]["temps"]["rejoue"]; carnet(*[t(60, 30)] * 3); e = j("--bilan")[1]["temps"]["rejoue"]; ok("devis : le passé rejoué, chaque tâche prévue avec celles d'avant seulement", (d, e) == ([3, 30, 0], None), (d, e))
    carnet({}); r = [j("--duree", 10)[0], j("--bilan")[0], j()[0], j("--duree", 0)[0], o("devis", "absent.jsonl", "--duree", 5)[0]]; ecrit("c.jsonl", "[1]\n"); r.append(j("--duree", 5)[0]); ok("devis : aucun passé, mauvais usage, carnet absent ou cassé : code 2", r == [2] * 6, r)

    B = {"debut": "2026-01-01 10:00", "fin": "2026-01-01 11:00"}; faux = [dict(B, idee="60"), dict(B, idee=True), dict(B, idee=-5), dict(B, tokens="2"), dict(B, tokens=-2), dict(B, devis=["1", "2", "3"]), dict(B, devis=[90, 60, 30]), {"debut": "2026-01-01 12:00", "fin": "2026-01-01 11:00"}, {"debut": None, "fin": "2026-01-01 11:00", "abandon": "x"}, {"nom": ""}]; r = []
    for x in faux: carnet(t(10, 10), x); c, s = o("devis", "c.jsonl", "--projet"); r.append(c == 2 and "ligne 2" in s and "Traceback" not in s)
    ok("devis : dix lignes abîmées, chacune refusée avec son numéro", all(r), r)
    carnet(dict(B, nom="a"), dict(B, nom="a")); c, s = o("devis", "c.jsonl", "--projet"); ok("devis : deux tâches du même nom, refusé", c == 2 and "même nom" in s, s)
    carnet(*[dict(B, idee=2 * (i + 1) ** 2) for i in range(20)]); d = j("--duree", 30)[1]; ok("devis : vingt tâches trop dispersées, confiance faible", (d["confiance"], d.get("disperse")) == ("faible", True), d)
    carnet(*[dict(B, devis=[1, 60, 9999])] * 10); c, s = o("devis", "c.jsonl", "--bilan"); ok("devis : une fourchette énorme ne passe pas pour un bon devis", "ATTENTION : 10" in s, s)
    carnet(dict(B, idee=30, fin="2026-01-01 12:00"), {"debut": "2026-01-01 10:30", "fin": "2026-01-01 11:30", "idee": 60}, brut=True); a, b = j("--projet")[1], j("--duree", 60)[1]; ok("devis : une urgence n'est pas comptée deux fois, ni à la tâche en pause", a["minutes"] == 120 and b["coefficient"] == 1.5, (a, b))
    carnet(dict(B, tokens=2, prix=8), dict(B, tokens=1)); d = j("--projet", "--prix", 4)[1]; ok("devis : deux modèles, chacun à son prix", d["argent"] == 20, d)
    q = lambda x: datetime.fromisoformat("2026-01-01 " + x).astimezone().isoformat(); ecrit("tr2/s.jsonl", "".join(json.dumps({"timestamp": q(h), "message": {"id": h, "usage": {"input_tokens": n * 10**6}}}) + "\n" for h, n in (("10:05", 3), ("10:05", 3), ("13:00", 9))))
    os.symlink("nulle-part", f"{T}/tr2/mort.jsonl"); carnet(dict(B)); lu0 = lu("c.jsonl"); d = j("--projet", "--transcriptions", "tr2")[1]; ok("devis : tokens lus dans les transcriptions, journal disparu ignoré, carnet intact", d["tokens"] == [3, 1] and lu("c.jsonl") == lu0, d)

    os.makedirs(f"{T}/mort"); os.symlink("nulle-part", f"{T}/mort/x.jsonl"); r = [o(x, "mort")[1] for x in ("memoire-perdue", "vieilles-sorties", "ou-partent-les-tokens", "ou-passe-le-temps")]; ok("lecture : un journal disparu n'arrête aucun outil de mesure", not any("Traceback" in x for x in r), r)


def essaie_une_tache():
    outil = os.path.abspath(os.environ.get("UNE_TACHE") or f"{ICI}/../../../atelier/une-tache.py")
    if not os.path.exists(outil): return saute("une-tache", f"introuvable ici : {outil}. Normal, il est dans le dossier atelier/ du dépôt, pas dans le skill. Pour l'essayer : UNE_TACHE=/chemin/une-tache.py")
    if not shutil.which("git"): return saute("une-tache", "git manque")
    G = os.path.join(T, "ut"); os.makedirs(G); H = f"{G}/.git/une-tache.histoire.jsonl"
    def git(*x): return subprocess.run(["git", "-C", G, "-c", "user.name=x", "-c", "user.email=x@x", "-c", "commit.gpgsign=false", *x], capture_output=True, text=True, env=ENV).returncode
    def u(*x): p = subprocess.run([sys.executable, outil, *map(str, x)], cwd=G, capture_output=True, text=True, env=ENV); return p.returncode, p.stdout + p.stderr
    git("init", "-q"); ecrit("ut/a", "1"); git("add", "-A"); git("commit", "-qm", "a"); u("installe")
    ecrit("ut/a", "2"); ok("une-tache : enregistrer sans tâche ouverte, refusé", git("commit", "-qam", "b") != 0); git("checkout", "-q", "a")
    r = [u("commence", "A", "--qui", "x", *k)[0] for k in (["--idee", -1], ["--devis", 30, 20, 10], ["--idee", 5, "--genre", "porte", "--devis", 4, 5, 6], ["--idee", 5])]; ok("une-tache : idée fausse refusée, puis une seule tâche ouverte", r == [1, 1, 0, 1], r)
    vu = ["--vu", "la porte s'ouvre bien"]; r = [u("finit", "--essai", x, *vu)[0] for x in ("exit 3", "exit 3", "true ")]; ok("une-tache : essai raté ou vide, la tâche reste ouverte", r == [1, 1, 1], r)
    c, s = u("finit", "--essai", "test -f a", *vu); d = json.loads(lu(H)) if os.path.exists(H) else {}; ok("une-tache : idée, genre, devis et deux refus notés tout seuls", c == 0 and (d.get("idee"), d.get("genre"), d.get("devis"), d.get("refus")) == (5, "porte", [4, 5, 6], 2), (s, d))
    c, s = o("devis", H, "--projet", "--json"); ok("une-tache : son carnet se lit tel quel par devis.py", c == 0 and json.loads(s)["premier_coup"] == [0, 1], s)


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]): print(__doc__); sys.exit(0)
    voulus = sys.argv[1:] or OUTILS
    if set(voulus) - set(OUTILS): sys.exit(__doc__)
    with tempfile.TemporaryDirectory(prefix="lean-token-") as t:
        T = os.path.realpath(t); ENV = dict(os.environ, HOME=T, DEJA_BON=f"{T}/memo", FILE_PLACES=f"{T}/file")
        for x in ("TOUT", "FILE_PLACES_DEDANS", "PYTHONIOENCODING"): ENV.pop(x, None)
        for x in voulus: globals()["essaie_" + x.replace("-", "_")]()
        if os.path.isdir(f"{T}/ferme"): os.chmod(f"{T}/ferme", 0o755)
    print(f"\n{bons} bons, {rates} ratés" + (f", {sautes} pas essayé(s)" if sautes else "")); sys.exit(1 if rates else 0)
