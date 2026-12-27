#!/usr/bin/env python3
"""memoire-perdue.py DOSSIERS... [--json] : contexte repayé au prix fort parce que le cache était perdu (lecture seule).
Pour chaque réponse après la première : attendu relu = contexte précédent ; perdu = ce qui n'a pas été relu depuis le cache.
Surcoût = 1,15 x perdu (écrit à 1,25 au lieu de relu à 0,1). Classé selon l'attente depuis la réponse précédente."""
import sys,os,glob,json,collections
from datetime import datetime
js='--json' in sys.argv; SRC=[x for x in sys.argv[1:] if x!='--json']
if {'-h','--help'}&set(SRC): print(__doc__); sys.exit(0)
vus=set(); cout=collections.Counter(); sur=collections.Counter(); nb=collections.Counter(); ttl=collections.Counter(); tot=collections.Counter(); cl=['< 1 min','1 à 5 min','5 à 60 min','> 60 min']
for f in sorted({f for s in SRC for f in glob.glob(os.path.join(s,'**','*.jsonl'),recursive=True)},key=os.path.getmtime):
    A='agents' if 'agent' in os.path.basename(f) or 'subagents' in f else 'principales'; R={}
    for l in open(f,errors='ignore'):
        if '"usage"' not in l: continue
        try: d=json.loads(l); m=d['message']; u=m['usage']; i=m['id']; t=datetime.fromisoformat(d['timestamp'].replace('Z','+00:00')).timestamp()
        except Exception: continue
        if i in vus: continue
        g=[u.get(k) or 0 for k in('input_tokens','cache_creation_input_tokens','cache_read_input_tokens','output_tokens')]
        if i in R: R[i][1][3]=max(R[i][1][3],g[3]); R[i][3]=t; continue
        R[i]=[t,g,u.get('cache_creation') or {},t]
    vus|=set(R); av=None
    for t,g,cc,fin in R.values():
        x=sum(g[:3])
        if not x: continue
        cout[A]+=g[0]+1.25*g[1]+.1*g[2]+5*g[3]
        for k in cc:
            if 'ephemeral' in k: ttl[A,k]+=cc[k] or 0
        if av and x>=av[0]*.6:
            tot[A]+=1; perdu=max(0,av[0]-g[2]); at=t-av[1]
            if perdu>.2*av[0]:
                k=cl[0 if at<60 else 1 if at<300 else 2 if at<3600 else 3]; sur[A,k]+=1.15*perdu; nb[A,k]+=1
        av=(x,fin)
if not cout: print('rien à compter'); sys.exit(2)
o={}
for A in cout:
    s=sum(v for (a,_),v in sur.items() if a==A)
    o[A]=dict(cout_millions=round(cout[A]/1e6,2),surcout_millions=round(s/1e6,2),part=round(s/cout[A],3),reponses=tot[A],sans_cache=sum(v for (a,_),v in nb.items() if a==A),apres_une_attente={k:nb[A,k] for k in cl})
o['part_du_total']=round(sum(sur.values())/sum(cout.values()),3)
if js: print(json.dumps(o,ensure_ascii=False)); sys.exit(0)
for A in cout: d=o[A]; print(f"{A} : {d['surcout_millions']} M repayés sur {d['cout_millions']} M, soit {d['part']:.0%} ; {d['sans_cache']} réponse(s) sur {d['reponses']} sans cache, après une attente de : "+', '.join(f'{k} {v}' for k,v in d['apres_une_attente'].items()))
print(f"TOTAL : {o['part_du_total']:.0%} du coût. Un cache dure 5 min ou 1 h selon l'outil : comparer aux attentes ci-dessus.")
