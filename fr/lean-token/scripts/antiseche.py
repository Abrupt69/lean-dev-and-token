#!/usr/bin/env python3
"""Antiseches d'expert : chercher la bonne fiche, puis controler les preuves citees.

  antiseche.py cherche "QUESTION" [-n 3]     les passages utiles (code 1 : rien trouve)
  antiseche.py verifie REPONSE.md            chaque citation existe-t-elle ? (- : entree standard)
  antiseche.py etat                          fiches sans source, sans date ou perimees
  antiseche.py nouvelle NOM --source S       une fiche vide a remplir

--en : messages in English. --fiches DOSSIER (plusieurs fois possible). Sinon : ./antiseches, puis le dossier fiches/ du skill.
Une preuve s'ecrit : [nom-de-fiche: "passage exact"]
Le programme prouve que le passage est dans la fiche. Il ne prouve ni que la fiche
dit vrai, ni que la reponse a bien compris le passage.
Python 3.8 ou plus, sans dependance. Ne va jamais sur Internet."""
import argparse, collections, datetime, math, os, re, sys, unicodedata

LANGUE = 'en' if '--en' in sys.argv else 'fr'
M = {
 'fr': dict(rien="rien trouvé : répondre « je ne sais pas », ou ouvrir la source", bon='bon', absent='ABSENT de la fiche',
   inconnue='FICHE INCONNUE', court='trop court pour prouver', perimee='fiche PÉRIMÉE', chiffre='chiffre absent de la preuve :',
   sans='SANS PREUVE', bilan='{} preuves bonnes, {} défauts', manque='manque : ', ok='à jour', existe='existe déjà : ',
   vide='aucune fiche trouvée', futur='date dans le futur', nulle='rien à contrôler : aucune preuve citée'),
 'en': dict(rien="nothing found: answer \"I do not know\", or open the source", bon='good', absent='NOT in the card',
   inconnue='UNKNOWN CARD', court='too short to prove anything', perimee='EXPIRED card', chiffre='figure not in the evidence:',
   sans='NO EVIDENCE', bilan='{} good citations, {} faults', manque='missing: ', ok='up to date', existe='already exists: ',
   vide='no card found', futur='date in the future', nulle='nothing to check: no evidence cited')}[LANGUE]
PREUVE = re.compile(r'\[([\w.-]+)\s*:\s*(?:"([^"]+)"|«\s*([^»]+?)\s*»|“([^”]+)”)\s*\]')
AVOUE = re.compile(r"suppos|calcul|je ne sais pas|assum|comput|do(?: not|n't) know", re.I)
VIDES = set('avec dans pour quel quelle quels quelles comment combien sans plus est-ce that what which with from does how many the and une des les est par sur qui que'.split())

def plat(s):
    s = s.replace('’', "'").replace('\u00a0', ' ').replace('\u202f', ' ').replace('**', '').replace('`', '')
    return re.sub(r'\s+', ' ', s).strip().lower()

def nombres(s):
    return {n.replace(',', '.') for n in re.findall(r'\d+(?:[.,]\d+)*', re.sub(r'(?<=\d) (?=\d{3}\b)', '', plat(s)))}

def mots(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', plat(s)) if not unicodedata.combining(c))
    return [m if re.search(r'[-_0-9]', m) else m[:6] for m in re.findall(r'-{0,2}[a-z0-9_]+(?:-[a-z0-9_]+)*', s) if len(m) > 1 and m not in VIDES]

def charge(dossiers):
    F = collections.OrderedDict()
    for d in dossiers:
        for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if not n.endswith('.md') or n[:-3] in F: continue
            t = open(os.path.join(d, n), encoding='utf-8').read()
            e = re.match(r'---\n(.*?)\n---\n', t, re.S)
            tete = dict(l.split(':', 1) for l in e.group(1).split('\n') if ':' in l) if e else {}
            F[n[:-3]] = dict(tete={k.strip(): v.strip() for k, v in tete.items()}, corps=t[e.end():] if e else t,
                             debut=t[:e.end()].count('\n') + 1 if e else 1)
    return F

def defauts(f):
    t = f['tete']; r = [k for k in ('source', 'version', 'date', 'perime') if not t.get(k)]
    if r: return M['manque'] + ', '.join(r)
    try:
        d, p = (datetime.date.fromisoformat(t[k]) for k in ('date', 'perime'))
    except ValueError: return M['manque'] + 'date AAAA-MM-JJ'
    if d > datetime.date.today(): return M['futur']
    return M['perimee'] if p < datetime.date.today() else ''

def passages(F):
    for nom, f in F.items():
        titre = ''; bloc = []; ligne = f['debut']
        for i, l in enumerate(f['corps'].split('\n') + ['']):
            if l.startswith('#') or not l.strip():
                if bloc: yield nom, ligne, titre, '\n'.join(bloc); bloc = []
                if l.startswith('#'): titre = l.strip('# ')
            else:
                if not bloc: ligne = f['debut'] + i
                bloc.append(l)

def cherche(F, question, n):
    P = list(passages(F)); S = [collections.Counter(mots(p[0] + ' ' + p[2] + ' ' + p[3])) for p in P]
    if not P: return []
    moy = sum(sum(s.values()) for s in S) / len(S); Q = set(mots(question)); R = []
    for p, s in zip(P, S):
        note = 0; vus = 0
        for m in Q:
            if s[m]:
                df = sum(1 for x in S if x[m]); vus += 1
                note += math.log(1 + (len(S) - df + .5) / (df + .5)) * s[m] * 2.2 / (s[m] + 1.2 * (.25 + .75 * sum(s.values()) / moy))
        if vus >= min(2, len(Q)): R.append((note, p))
    sortie = []
    for _, p in sorted(R, key=lambda x: -x[0]):
        i = P.index(p); t = p[3]                       # un passage court : montrer aussi la suite de la section
        while i + 1 < len(P) and P[i + 1][:1] + P[i + 1][2:3] == p[:1] + p[2:3] and len(t) + len(P[i + 1][3]) < 900:
            i += 1; t += '\n\n' + P[i][3]
        if not any(p[3] in x[3] for x in sortie): sortie.append((*p[:3], t))
        if len(sortie) == n: break
    return sortie

def verifie(F, texte):
    bons, L = 0, []
    texte = re.sub(r'```.*?```', lambda m: '\n' * m.group().count('\n'), texte, flags=re.S)
    for i, l in enumerate(texte.split('\n'), 1):
        cites = [(a, b or c or d) for a, b, c, d in PREUVE.findall(l)]; ok = []
        for nom, q in cites:
            f = F.get(nom)
            if not f: d = M['inconnue']
            elif len(plat(q)) < 12: d = M['court']
            elif plat(q) not in plat(f['corps']): d = M['absent']
            else: d = defauts(f); ok.append(q)
            bons += not d
            L.append((i, bool(d), f'{nom} : {d or M["bon"]}'))
        nu = PREUVE.sub('', l); N = nombres(re.sub(r'^\s*(?:\d+[.)]|#+.*)', '', nu))
        if AVOUE.search(nu): continue
        if N and not cites: L.append((i, True, M['sans'] + ' : ' + nu.strip()[:90]))
        elif ok and N - nombres(' '.join(ok)):
            L.append((i, True, M['chiffre'] + ' ' + ', '.join(sorted(N - nombres(' '.join(ok))))))
    return bons, L

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('geste', choices=['cherche', 'verifie', 'etat', 'nouvelle']); a.add_argument('quoi', nargs='?')
    a.add_argument('-n', type=int, default=3); a.add_argument('--fiches', action='append'); a.add_argument('--source', default='')
    a.add_argument('--en', action='store_true', help='messages in English'); o = a.parse_args(); ici = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fiches')
    D = o.fiches or ['antiseches', ici]
    if o.geste != 'etat' and not o.quoi: a.error('quoi ?')
    if o.geste == 'nouvelle':
        if not re.fullmatch(r'[\w.-]+', o.quoi): a.error('nom : lettres, chiffres, tirets')
        os.makedirs(D[0], exist_ok=True); c = os.path.join(D[0], o.quoi + '.md')
        if os.path.exists(c): sys.exit(M['existe'] + c)
        j = datetime.date.today()
        open(c, 'w', encoding='utf-8').write(f'---\nsource: {o.source}\nversion: \ndate: {j}\nperime: {j + datetime.timedelta(90)}\n---\n# {o.quoi}\n\n'); print(c); return 0
    F = charge(D)
    if not F: print(M['vide']); return 2
    if o.geste == 'etat':
        R = [(n, defauts(f)) for n, f in F.items()]
        for n, d in R: print(f'{n} : {d or M["ok"]}')
        return int(any(d for _, d in R))
    if o.geste == 'cherche':
        R = cherche(F, o.quoi, o.n)
        for n, l, t, p in R:
            d = defauts(F[n]); print(f'=== {n} (l. {l}) {t}' + (f'  /!\\ {d}' if d else '') + f'\n{p}\n')
        if not R: print(M['rien'])
        return int(not R)
    texte = sys.stdin.read() if o.quoi == '-' else open(o.quoi, encoding='utf-8').read()
    bons, L = verifie(F, texte); rates = sum(1 for x in L if x[1])
    for i, d, s in L: print(f'{"X" if d else " "} {i:4} {s}')
    if not L: print(M['nulle']); return 3
    print(M['bilan'].format(bons, rates)); return int(rates > 0)

if __name__ == '__main__': sys.exit(main())
