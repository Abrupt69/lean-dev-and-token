#!/usr/bin/env python3
"""vieilles-sorties.py DOSSIERS... [--jours 7] [--gros 8000] [--json]
Quelle part de ce que l'IA relit vient de vieilles sorties d'outils (commandes, fichiers lus) ? Lecture seule.
Une sortie entre au contexte une fois, puis chaque réponse suivante la relit, jusqu'au prochain résumé de la session.
Estimation : 1 jeton = 3,5 caractères (supposé), images non comptées. Aussi : appels répétés à l'identique, appels en erreur.
Idée : les gaspillages de Lean AI (Coinupbtc, licence MIT), refaite pour Claude Code sans reprendre son code."""
import sys,os,glob,json,time,collections
from datetime import datetime
a=sys.argv[1:]
def opt(n,d):
    if n in a: i=a.index(n); v=float(a[i+1]); del a[i:i+2]; return v
    return d
J=opt('--jours',7); GROS=opt('--gros',8000); js='--json' in a; a=[x for x in a if not x.startswith('--')]
lim=time.time()-J*86400; relu=vieux=gros=entre=0.; appels=rep=err=0; outil=collections.Counter(); vus=set(); refs=0
for f in sorted({f for s in a for f in glob.glob(os.path.join(s,'**','*.jsonl'),recursive=True) if os.path.exists(f) and os.path.getmtime(f)>=lim},key=os.path.getmtime):
    porte=portegros=0.; par=collections.Counter(); av=0; ids={}; deja=set(); ici=set()
    for l in open(f,encoding='utf-8',errors='ignore'):
        try: d=json.loads(l); t=datetime.fromisoformat(d['timestamp'].replace('Z','+00:00')).timestamp(); m=d['message']; c=m.get('content')
        except Exception: continue
        if t<lim: continue
        u=m.get('usage'); n=m.get('id')
        if isinstance(u,dict) and n and n not in vus and n not in ici:
            ici.add(n); x=sum(u.get(k) or 0 for k in('input_tokens','cache_creation_input_tokens','cache_read_input_tokens'))
            if x<av*.6: porte=portegros=0.; par.clear()      # la session vient d'être résumée
            if x:
                av=x; r=u.get('cache_read_input_tokens') or 0; k=min(1,r/porte) if porte else 0
                relu+=r; vieux+=porte*k; gros+=portegros*k
                for o,v in par.items(): outil[o]+=v*k
        if isinstance(c,list):
            for x in c:
                if not isinstance(x,dict): continue
                if x.get('type')=='tool_use' and x.get('id') not in vus:
                    vus.add(x['id']); ids[x['id']]=x.get('name',''); appels+=1; k=x.get('name','')+json.dumps(x.get('input'),sort_keys=True)
                    rep+=k in deja; deja.add(k)
                elif x.get('type')=='tool_result' and x.get('tool_use_id') in ids:
                    r=x.get('content'); s=len(r) if isinstance(r,str) else sum(len(y.get('text','')) for y in r if isinstance(y,dict)) if isinstance(r,list) else 0
                    porte+=s/3.5; entre+=s/3.5; par[ids[x['tool_use_id']]]+=s/3.5; err+=bool(x.get('is_error'))
                    if s>GROS: portegros+=s/3.5
    vus|=ici
if not relu: print('rien à compter'); sys.exit(2)
o=dict(relu_millions=round(relu/1e6,3),part_vieilles_sorties=round(vieux/relu,3),part_grosses=round(gros/relu,3),relu_par_jeton_entre=round(vieux/entre,1) if entre else 0,appels=appels,repetes=round(rep/max(1,appels),3),en_erreur=round(err/max(1,appels),3),par_outil={k:round(v/relu,3) for k,v in outil.most_common(5)})
print(json.dumps(o,ensure_ascii=False,indent=None if js else 1))
