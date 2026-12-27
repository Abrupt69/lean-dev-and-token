#!/usr/bin/env python3
"""Sonnette d'alarme des tokens. Lit les transcriptions de Claude Code, n'appelle aucun modèle, n'envoie rien.
  alarme.py            regarde les 3 dernières heures ; code 1 et une ligne par alarme
  alarme.py --histoire rejoue les 7 derniers jours, pour régler les seuils"""
import json,glob,os,sys,time,re,collections,calendar
def prix(m):
    """[lu sans cache, mis en cache, relu, écrit] x tarif public, en « tokens lus » (grille Anthropic, 27/12/2026).
    Mis en cache : 1,25 pour 5 min, 2 pour 1 h. Relu : 0,025 à 0,1 selon le modèle ; modèle inconnu : 0,1. À revoir si la grille change."""
    u = m["usage"]; x = str(m.get("model") or ""); w = u.get("cache_creation_input_tokens") or 0; h = min(w, (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0)
    r = .025 if any(k in x for k in ("fable-5-1", "fable-5-2", "mythos-5-1", "mythos-5-2")) else .05 if any(k in x for k in ("opus-5-5", "opus-5-6", "sonnet-5-5", "sonnet-5-6")) else .1
    return [u.get("input_tokens") or 0, 1.25 * (w - h) + 2 * h, r * (u.get("cache_read_input_tokens") or 0), 5 * (u.get("output_tokens") or 0)]
SEUIL_AGENTS=int(os.environ.get('SEUIL_AGENTS',8)); SEUIL_REPRISES=int(os.environ.get('SEUIL_REPRISES',4)); SEUIL_RYTHME=float(os.environ.get('SEUIL_RYTHME',2.5))
VIDES=set('de du des la le les un une et a au aux en pour par sur dans avec l d relire verifier corriger finir reprendre suite lot v2 v3 juge'.split())
def norme(t):
    m=re.findall(r'[a-zàâéèêëîïôûùç0-9]+',t.lower()); return ' '.join(sorted(w for w in m if w not in VIDES and len(w)>2)[:4])
def ne(f,A,lim):
    """Un fichier agent-*.jsonl = un agent : sa naissance et son nom."""
    nom=''
    try:
        d=json.load(open(f[:-6]+'.meta.json',encoding='utf-8')); nom=d.get('description') or d.get('label') or ''
    except Exception: pass
    try:
        with open(f,encoding='utf-8',errors='ignore') as h: d=json.loads(h.readline())
        t=calendar.timegm(time.strptime(d['timestamp'][:19],'%Y-%m-%dT%H:%M:%S'))
        if not nom:
            c=(d.get('message') or {}).get('content') or ''
            if isinstance(c,list): c=' '.join(x.get('text','') for x in c if isinstance(x,dict))
            nom=' '.join(c.split())[:70]
    except Exception: return
    if t>=lim: A.append((t,nom or 'sans nom'))
def charge(j=7):
    lim=time.time()-j*86400; U=[];A=[];vus=set()
    for f in glob.glob(os.path.expanduser('~/.claude/projects/**/*.jsonl'),recursive=True):
        if not os.path.exists(f) or os.path.getmtime(f)<lim: continue
        if os.path.basename(f).startswith('agent-'): ne(f,A,lim)
        for l in open(f,encoding='utf-8',errors='ignore'):
            if '"usage"' not in l: continue
            try: d=json.loads(l); t=calendar.timegm(time.strptime(d['timestamp'][:19],'%Y-%m-%dT%H:%M:%S'))
            except Exception: continue
            if t<lim: continue
            m=d.get('message') or {}; u=m.get('usage') or {}; m['usage']=u
            if m.get('id') in vus: continue
            vus.add(m.get('id')); U.append((t,sum(prix(m)),(u.get('output_tokens') or 0)*5))
    return U,A
def juge(U,A,fin):
    r=[]; d3=[x for x in U if fin-10800<x[0]<=fin]; tot=sum(x[1] for x in d3)
    actives=collections.Counter()
    for t,v,_ in U:
        if t<=fin: actives[t//3600]+=v
    moy=sum(actives.values())/max(1,len(actives))*3
    if len(actives)>24 and tot>SEUIL_RYTHME*moy: r.append(('rythme',f'{tot/moy:.1f} fois plus de tokens que d habitude en 3 heures, dont {100-100*sum(x[2] for x in d3)/tot:.0f} % de relecture'))
    a3=[x for x in A if fin-10800<x[0]<=fin]
    if len(a3)>=SEUIL_AGENTS: r.append(('agents',f'{len(a3)} agents lancés en 3 heures'))
    g=collections.defaultdict(list)
    for t,n in A:
        if fin-86400<t<=fin: g[norme(n)].append((t,n))
    for k,v in g.items():
        if k and len(v)>=SEUIL_REPRISES and max(v)[0]>fin-10800: r.append(('reprise '+k,f'la tâche « {v[-1][1]} » a été relancée {len(v)} fois en 24 heures'))
    return r
if __name__=='__main__':
    U,A=charge()
    if '--histoire' in sys.argv:
        n=int(time.time()); der={}; c=collections.Counter()
        for h in range(144,-1,-1):
            for k,m in juge(U,A,n-h*3600):
                if n-h*3600-der.get(k,0)>=21600: der[k]=n-h*3600; c[k.split()[0]]+=1; print(time.strftime('%d/%m %Hh',time.localtime(n-h*3600)),m[:130])
        print(dict(c),'agents',len(A)); sys.exit()
    e=os.path.expanduser('~/.local/share/lean-token/alarme.json'); os.makedirs(os.path.dirname(e),exist_ok=True)
    try: der=json.load(open(e))
    except Exception: der={}
    out=[(k,m) for k,m in juge(U,A,time.time()) if time.time()-der.get(k,0)>=21600]
    for k,m in out: der[k]=time.time(); print(m)
    json.dump(der,open(e,'w')); sys.exit(1 if out else 0)
