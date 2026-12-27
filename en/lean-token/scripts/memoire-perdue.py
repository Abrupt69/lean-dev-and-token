#!/usr/bin/env python3
"""memoire-perdue.py DOSSIERS... [--jours N] [--json] : contexte repayé au prix fort parce que le cache était perdu (lecture seule).
Pour chaque réponse après la première : attendu relu = contexte précédent ; perdu = ce qui n'a pas été relu depuis le cache.
Surcoût = perdu x (prix de l'écriture − prix de la relecture), au tarif public du modèle. Classé selon l'attente depuis la réponse précédente.
Sans --jours : toute l'histoire. Pour comparer à ou-partent-les-tokens.py, donner le même --jours aux deux.
M = millions d'unités pondérées, les mêmes dans les deux outils : lu sans cache 1, mis en cache 1,25 ou 2, relu 0,025 à 0,1, écrit 5."""
import sys,os,glob,json,collections,time
from datetime import datetime
js='--json' in sys.argv; SRC=[x for x in sys.argv[1:] if x!='--json']; lim=0; jours=None
if {'-h','--help'}&set(SRC): print(__doc__); sys.exit(0)
if '--jours' in SRC:
    i=SRC.index('--jours')
    try: jours=float(SRC[i+1]); assert 0<jours<1e5
    except (IndexError,ValueError,AssertionError): print('IMPOSSIBLE : --jours attend un nombre de jours, plus grand que 0',file=sys.stderr); sys.exit(2)
    del SRC[i:i+2]; lim=time.time()-jours*86400
def prix(m):
    """[lu sans cache, mis en cache, relu, écrit] x tarif public, en « tokens lus » (grille Anthropic, 27/12/2026).
    Mis en cache : 1,25 pour 5 min, 2 pour 1 h. Relu : 0,025 à 0,1 selon le modèle ; modèle inconnu : 0,1. À revoir si la grille change."""
    u = m["usage"]; x = str(m.get("model") or ""); w = u.get("cache_creation_input_tokens") or 0; h = min(w, (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0)
    r = .025 if any(k in x for k in ("fable-5-1", "fable-5-2", "mythos-5-1", "mythos-5-2")) else .05 if any(k in x for k in ("opus-5-5", "opus-5-6", "sonnet-5-5", "sonnet-5-6")) else .1
    return [u.get("input_tokens") or 0, 1.25 * (w - h) + 2 * h, r * (u.get("cache_read_input_tokens") or 0), 5 * (u.get("output_tokens") or 0)]


vus=set(); bornes=[]; cout=collections.Counter(); sur=collections.Counter(); nb=collections.Counter(); ttl=collections.Counter(); tot=collections.Counter(); cl=['< 1 min','1 à 5 min','5 à 60 min','> 60 min']
for f in sorted({f for s in SRC for f in glob.glob(os.path.join(s,'**','*.jsonl'),recursive=True) if os.path.exists(f) and os.path.getmtime(f)>=lim},key=os.path.getmtime):
    A='agents' if 'agent' in os.path.basename(f) or 'subagents' in f else 'principales'; R={}
    for l in open(f,encoding='utf-8',errors='ignore'):
        if '"usage"' not in l: continue
        try: d=json.loads(l); m=d['message']; u=m['usage']; i=m['id']; t=datetime.fromisoformat(d['timestamp'].replace('Z','+00:00')).timestamp()
        except Exception: continue
        if i in vus: continue
        g=[u.get(k) or 0 for k in('input_tokens','cache_creation_input_tokens','cache_read_input_tokens','output_tokens')]
        if i in R: R[i][1][3]=max(R[i][1][3],g[3]); R[i][3]=t; continue
        R[i]=[t,g,u.get('cache_creation') or {},t,m]
    vus|=set(R); av=None
    for t,g,cc,fin,m in R.values():
        x=sum(g[:3])
        if not x: continue
        if t<lim: av=(x,fin); continue            # avant la période : sert de contexte précédent, n'est pas compté
        bornes=[min(bornes[0],t),max(bornes[1],t)] if bornes else [t,t]; p=prix(m); cout[A]+=sum(p[:3])+5*g[3]; ecr=p[1]/g[1] if g[1] else 1.25; rel=prix(dict(m,usage={'cache_read_input_tokens':1}))[2]
        for k in cc:
            if 'ephemeral' in k: ttl[A,k]+=cc[k] or 0
        if av and x>=av[0]*.6:
            tot[A]+=1; perdu=max(0,av[0]-g[2]); at=t-av[1]
            if perdu>.2*av[0]:
                k=cl[0 if at<60 else 1 if at<300 else 2 if at<3600 else 3]; sur[A,k]+=(ecr-rel)*perdu; nb[A,k]+=1
        av=(x,fin)
if not cout: print('rien à compter'); sys.exit(2)
o={}
for A in cout:
    s=sum(v for (a,_),v in sur.items() if a==A)
    o[A]=dict(cout_millions=round(cout[A]/1e6,2),surcout_millions=round(s/1e6,2),part=round(s/cout[A],3),reponses=tot[A],sans_cache=sum(v for (a,_),v in nb.items() if a==A),apres_une_attente={k:nb[A,k] for k in cl})
o['part_du_total']=round(sum(sur.values())/sum(cout.values()),3); o['M']=round(1-o['part_du_total'],3)
j=lambda t: datetime.fromtimestamp(t).strftime('%d/%m/%Y'); o['jours']=jours; o['du'],o['au']=map(j,bornes)
if js: print(json.dumps(o,ensure_ascii=False)); sys.exit(0)
print(f"du {o['du']} au {o['au']} ({f'{jours:g} derniers jours' if jours else 'toute l’histoire'}), en millions d'unités pondérées (M)")
for A in cout: d=o[A]; print(f"{A} : {d['surcout_millions']} M repayés sur {d['cout_millions']} M, soit {d['part']:.0%} ; {d['sans_cache']} réponse(s) sur {d['reponses']} sans cache, après une attente de : "+', '.join(f'{k} {v}' for k,v in d['apres_une_attente'].items()))
print(f"TOTAL : {o['part_du_total']:.0%} du coût, donc M (mémoire, dans le rendement) = {o['M']:.0%}. Un cache dure 5 min ou 1 h selon l'outil : comparer aux attentes ci-dessus.")
