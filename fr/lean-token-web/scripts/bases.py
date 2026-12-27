"""bases.py : une petite base d'essai jetable, préparée une fois, remise à neuf en un instant.

PostgreSQL : un conteneur podman « devrapide-essai-… », données en mémoire. Les fichiers SQL sont joués une seule fois
             dans une base « modele » ; une base neuve est une copie de ce modèle.
MySQL      : un serveur mariadbd à nous, dans le dossier d'état de l'outil ; les fichiers SQL sont rejoués (ils sont petits).
Tout écoute sur 127.0.0.1 seulement. Rien n'est écrit dans le projet, aucune vraie base n'est jamais contactée.
"""
import fcntl, hashlib, json, os, re, secrets, shutil, signal, socket, subprocess, time


def lance(cmd, entree=None, doit=True):
    r = subprocess.run(cmd, input=entree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    if doit and r.returncode: raise SystemExit(f"base : « {' '.join(cmd[:4])} … » a échoué\n{r.stdout[-1500:]}")
    return r


def port_repond(port):
    with socket.socket() as s:
        s.settimeout(.3); return s.connect_ex(("127.0.0.1", port)) == 0


def port_libre(depart):
    """Le premier port que personne n'occupe. On essaie de le prendre, sans jamais parler à celui des autres."""
    for p in [depart, *range(depart + 3, depart + 500)]:              # les deux suivants sont pour le serveur et les écrans
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try: s.bind(("127.0.0.1", p)); return p
            except OSError: pass
    raise SystemExit("base : aucun port libre")


def ouvrir(projet, etat, reglages):
    """Rend la base décrite dans les réglages, ou None si le projet n'en a pas."""
    sorte = {"postgres": Postgres, "mysql": MySQL}.get((reglages.get("base") or {}).get("moteur"))
    return sorte(projet, etat, reglages["base"]) if sorte else None


class Base:
    def __init__(self, projet, etat, r):
        self.projet, self.etat, self.r = projet, etat, r
        self.note = os.path.join(etat, "base.json")             # ce que l'outil sait de SA base
        self.relit()

    def relit(self):
        try:
            with open(self.note, encoding="utf-8") as f: self.m = json.load(f)
        except (OSError, ValueError): self.m = {}
        self.m.setdefault("mot", secrets.token_hex(8))          # mot de passe d'essai, tiré au hasard

    def garde(self):
        with open(self.note, "w", encoding="utf-8") as f: json.dump(self.m, f)

    def sql(self):
        if absents := [f for f in self.r["sql"] if not os.path.exists(os.path.join(self.projet, f))]: raise SystemExit(f"base : fichier SQL absent : {', '.join(absents)} (liste « sql » de {self.etat}/reglages.json)")
        return "\n".join(open(os.path.join(self.projet, f), encoding="utf-8").read() for f in self.r["sql"])

    def variables(self, nom):
        """Les variables d'environnement que le projet attend, remplies pour cette base."""
        valeurs = dict(hote="127.0.0.1", port=self.m["port"], nom=nom, utilisateur="essai", mot=self.m["mot"])
        return {k: v.format(**valeurs) for k, v in self.r["variables"].items()}

    def prete(self):
        """Démarre la base si besoin, refait le modèle si le SQL a changé. Rend ce qui a été fait."""
        with open(os.path.join(self.etat, "base.verrou"), "w") as v:
            fcntl.flock(v, fcntl.LOCK_EX); self.relit()         # une « veille » et un « essais » peuvent la vouloir au même instant
            fait = [] if self.vit() else [self.demarre()]
            marque = hashlib.sha256(self.sql().encode()).hexdigest()
            if self.m.get("modele") != marque:
                self.fait_modele(); self.m["modele"] = marque; fait.append("modèle refait")
            self.garde()
        return ", ".join(fait) or "déjà prête"


class Postgres(Base):
    def nom(self): return "devrapide-essai-" + os.path.basename(self.etat)
    def vit(self):
        r = lance(["podman", "inspect", "-f", "{{.Id}} {{.State.Running}}", self.nom()], doit=False).stdout.split()
        return r == [self.m.get("conteneur"), "true"]

    def psql(self, texte, base="postgres"):
        return lance(["podman", "exec", "-i", self.m["conteneur"], "psql", "-qAt", "-v", "ON_ERROR_STOP=1", "-U", "essai", "-d", base], texte).stdout

    def demarre(self):
        if self.m.get("conteneur"): lance(["podman", "rm", "-f", self.m["conteneur"]], doit=False)      # le nôtre, arrêté
        self.m["port"] = port_libre(self.r["port"])
        r = lance(["podman", "run", "-d", "--pull=never", "--name", self.nom(), "-p", f"127.0.0.1:{self.m['port']}:5432",
                   "--image-volume=ignore", "--tmpfs", "/var/lib/postgresql/data:size=512m", "--memory", "512m",
                   "-e", "POSTGRES_USER=essai", "-e", f"POSTGRES_PASSWORD={self.m['mot']}", self.r["image"],
                   # base jetable : inutile d'attendre le disque
                   "-c", "fsync=off", "-c", "full_page_writes=off", "-c", "synchronous_commit=off", "-c", "shared_buffers=64MB"])
        self.m.update(conteneur=r.stdout.split()[-1], modele=None); self.garde()
        for _ in range(150):
            # par le réseau : pendant sa préparation, l'image ouvre un premier serveur sans réseau
            if lance(["podman", "exec", self.m["conteneur"], "pg_isready", "-q", "-h", "127.0.0.1", "-U", "essai"], doit=False).returncode == 0: return f"démarrée (port {self.m['port']})"
            time.sleep(.2)
        raise SystemExit("base : PostgreSQL ne répond pas après 30 s")

    def fait_modele(self):
        self.psql("DROP DATABASE IF EXISTS modele WITH (FORCE);\nCREATE DATABASE modele;"); self.psql(self.sql(), "modele")

    def neuves(self, noms):
        self.psql("\n".join(f"DROP DATABASE IF EXISTS {n} WITH (FORCE);\nCREATE DATABASE {n} TEMPLATE modele;" for n in noms))

    def arrete(self):
        if self.m.get("conteneur"): lance(["podman", "rm", "-f", "-v", self.m["conteneur"]], doit=False)
        if os.path.exists(self.note): os.remove(self.note)


class MySQL(Base):
    def prise(self): return os.path.join(self.etat, "mysql.sock")
    def vit(self):
        try:
            with open(f"/proc/{self.m.get('pid')}/cmdline") as f: return self.etat in f.read()       # bien le nôtre
        except OSError: return False

    def client(self, texte, base=None):
        return lance(["mariadb", "--no-defaults", "--default-character-set=utf8mb4", "-N", "-B", "-u", "root", f"--socket={self.prise()}"] + ([base] if base else []), texte).stdout

    def demarre(self):
        d = os.path.join(self.etat, "mysql"); serveur = shutil.which("mariadbd") or shutil.which("mysqld") or "/usr/libexec/mariadbd"
        shutil.rmtree(d, ignore_errors=True)
        lance(["mariadb-install-db", "--no-defaults", f"--datadir={d}", "--auth-root-authentication-method=normal", "--skip-test-db"])
        self.m["port"] = port_libre(self.r["port"])
        with open(os.path.join(self.etat, "mysql.log"), "w") as j:
            p = subprocess.Popen([serveur, "--no-defaults", f"--datadir={d}", f"--socket={self.prise()}", f"--port={self.m['port']}", "--bind-address=127.0.0.1",
                                  f"--pid-file={d}/pid", "--skip-log-bin", "--innodb-flush-log-at-trx-commit=0", "--innodb-buffer-pool-size=64M"],
                                 stdout=j, stderr=j, stdin=subprocess.DEVNULL, start_new_session=True)
        self.m.update(pid=p.pid, modele=None); self.garde()
        for _ in range(150):
            if p.poll() is not None: raise SystemExit(f"base : mariadbd s'est arrêté, voir {self.etat}/mysql.log")
            if lance(["mariadb-admin", "--no-defaults", f"--socket={self.prise()}", "-u", "root", "ping"], doit=False).returncode == 0: break
            time.sleep(.1)
        else: raise SystemExit("base : MySQL ne répond pas après 15 s")
        self.client(f"CREATE USER 'essai'@'%' IDENTIFIED BY '{self.m['mot']}'; GRANT ALL ON `essai%`.* TO 'essai'@'%';")
        return f"démarrée (port {self.m['port']})"

    def fait_modele(self): self.neuves(["essai_modele"])        # vérifie que le SQL passe

    def neuves(self, noms):
        self.client("\n".join(f"DROP DATABASE IF EXISTS `{n}`; CREATE DATABASE `{n}` CHARACTER SET utf8mb4; USE `{n}`;\n{self.sql()}" for n in noms))

    def arrete(self):
        if self.vit():
            os.kill(self.m["pid"], signal.SIGTERM)
            for _ in range(100):
                if not self.vit(): break
                try: os.waitpid(self.m["pid"], os.WNOHANG)
                except ChildProcessError: pass
                time.sleep(.1)
        shutil.rmtree(os.path.join(self.etat, "mysql"), ignore_errors=True)
        if os.path.exists(self.note): os.remove(self.note)


def deviner(textes, depart):
    """Propose des réglages de base d'après les fichiers du projet (chemin → contenu)."""
    sql = [c for c in textes if c.endswith(".sql") and re.match(r"(base|bdd|db|sql|database)/", c)]
    sql.sort(key=lambda c: (not re.search(r"\bcreate\s+table\b", textes[c] or "", re.I), c))      # la structure d'abord
    tout = "\n".join(t or "" for c, t in textes.items() if c.endswith((".cs", ".php", ".csproj")))
    if not sql: return None
    if "Npgsql" in tout:
        noms = [n for n in set(re.findall(r'GetEnvironmentVariable\("(\w+)"\)', tout)) if re.search(r"BASE|DB|CONN|SQL", n)]
        return {"moteur": "postgres", "image": "docker.io/library/postgres:16", "port": depart, "sql": sql,
                "variables": {n: "Host={hote};Port={port};Database={nom};Username={utilisateur};Password={mot}" for n in sorted(noms)}}
    if "mysql:" in tout:
        roles = [("hote", r"HOTE|HOST"), ("port", r"PORT"), ("nom", r"NOM$|NAME$|BASE$"), ("mot", r"MOT|PASS|MDP"), ("utilisateur", r"USER|UTIL")]
        noms = {n: next((f"{{{r}}}" for r, m in roles if re.search(m, n)), None) for n in sorted(set(re.findall(r"getenv\(['\"](\w+)", tout)))}
        return {"moteur": "mysql", "port": depart, "sql": sql, "variables": {n: v for n, v in noms.items() if v}}
    return None
