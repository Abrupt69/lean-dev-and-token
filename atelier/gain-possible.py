#!/usr/bin/env python3
"""gain-possible.py DOSSIERS... [--jours 7] [--json] : ce qu'on aurait pu économiser, calculé sur le passé. Lecture seule.
Coût en millions d'unités pondérées (tarif public : lu sans cache 1, mis en cache 1,25 ou 2, relu 0,025 à 0,1 selon le modèle, écrit 5).
A. contexte plafonné : si aucune session n'avait dépassé P jetons ; chaque redémarrage recharge REPRISE jetons (variable d'environnement, 30 000 par défaut ; compté en moins).
B. même fichier relu par la même session sans avoir été modifié entre-temps (mêmes lignes demandées).
C. même fichier lu par plusieurs agents ou sessions : toutes les lectures sauf la première. Plafond haut : souvent nécessaire.
B et C : le texte entre une fois en cache, puis est relu à chaque réponse suivante. 1 jeton = 3,5 caractères (supposé).
A, B et C se recouvrent : ne pas les additionner."""
import sys,os,glob,json,time
from datetime import datetime
a=[x for x in sys.argv[1:] if not x.startswith('--')]; J=float(sys.argv[sys.argv.index('--jours')+1]) if '--jours' in sys.argv else 7
if '--jours' in sys.argv: a.remove(sys.argv[sys.argv.index('--jours')+1])
lim=time.time()-J*86400; PLAF=(100_000,150_000,200_000,300_000); REPRISE=int(os.environ.get("REPRISE",30_000))
def prix(m):
    """[lu sans cache, mis en cache, relu, écrit] x tarif public, en « tokens lus » (grille Anthropic, 27/12/2026).
    Mis en cache : 1,25 pour 5 min, 2 pour 1 h. Relu : 0,025 à 0,1 selon le modèle ; modèle inconnu : 0,1. À revoir si la grille change."""
    u = m["usage"]; x = str(m.get("model") or ""); w = u.get("cache_creation_input_tokens") or 0; h = min(w, (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0)
    r = .025 if any(k in x for k in ("fable-5-1", "fable-5-2", "mythos-5-1", "mythos-5-2")) else .05 if any(k in x for k in ("opus-5-5", "opus-5-6", "sonnet-5-5", "sonnet-5-6")) else .1
    return [u.get("input_tokens") or 0, 1.25 * (w - h) + 2 * h, r * (u.get("cache_read_input_tokens") or 0), 5 * (u.get("output_tokens") or 0)]
P={'input_tokens':1,'cache_creation_input_tokens':1.25,'cache_read_input_tokens':.1,'output_tokens':5}
tot=0; relu=0; A={p:0. for p in PLAF}; B=C=0.; nB=nC=0; vus=set(); lus={}; ctxs=[]; nses=0
fs=sorted({f for s in a for f in glob.glob(os.path.join(s,'**','*.jsonl'),recursive=True) if os.path.exists(f) and os.path.getmtime(f)>=lim},key=os.path.getmtime)
for f in fs:
    rep={}; ordre=[]; ev=[]            # réponses dans l'ordre ; lectures (position, clé, taille)
    att={}; modif={}
    for l in open(f,encoding='utf-8',errors='ignore'):
        try: d=json.loads(l); t=datetime.fromisoformat(d['timestamp'].replace('Z','+00:00')).timestamp()
        except Exception: continue
        if t<lim: continue
        m=d.get('message'); 
        if not isinstance(m,dict): continue
        u=m.get('usage'); c=m.get('content')
        if isinstance(u,dict):
            n=m.get('id') or l[:80]
            if n not in rep:
                if n in vus: continue
                rep[n]={k:0 for k in P}; rep[n]['m']=m; ordre.append(n)
            for k in P: rep[n][k]=max(rep[n][k],u.get(k) or 0)
        if isinstance(c,list):
            for x in c:
                if not isinstance(x,dict): continue
                if x.get('type')=='tool_use':
                    i=x.get('input') or {}; p=i.get('file_path')
                    if x.get('name')=='Read' and p: att[x.get('id')]=(p,i.get('offset'),i.get('limit'),i.get('pages'))
                    elif x.get('name') in('Edit','Write','NotebookEdit') and p: modif[p]=len(ev); ev.append(('m',p,0,len(ordre)))
                    elif x.get('name')=='Bash': ev.append(('b',i.get('command') or '',0,len(ordre)))
                elif x.get('type')=='tool_result' and x.get('tool_use_id') in att:
                    r=x.get('content'); s=len(r) if isinstance(r,str) else sum(len(y.get('text','')) for y in r if isinstance(y,dict)) if isinstance(r,list) else 0
                    ev.append(('l',att.pop(x['tool_use_id']),s/3.5,len(ordre)))
    vus|=set(rep)
    if not ordre: continue
    nses+=1; R=[rep[n] for n in ordre]
    q=[prix(r['m'])[:3]+[5*r['output_tokens']] for r in R]; tot+=sum(map(sum,q)); relu+=sum(x[2] for x in q); e=sum(r['cache_creation_input_tokens'] for r in R); W=sum(x[1] for x in q)/e if e else 1.25; Q=sum(prix(dict(r['m'],usage={'cache_read_input_tokens':1}))[2] for r in R)/len(R)
    ctx=[r['input_tokens']+r['cache_creation_input_tokens']+r['cache_read_input_tokens'] for r in R]; ctxs+=ctx
    for p in PLAF:
        # rejoue la session : au-delà du plafond, on repart de REPRISE
        dec=0; g=0; avant=0
        for x in ctx:
            if x<avant*.6: dec=0           # la vraie session a déjà été résumée ici
            avant=x
            if x-dec>p: dec=x-REPRISE; g-=REPRISE*W
            g+=min(dec,x)*Q
        A[p]+=max(0,g)
    deja={}; vu=set()
    for g,k,s,pos in ev:
        if g=='m': deja={q:v for q,v in deja.items() if q[0]!=k}
        elif g=='b': deja={q:v for q,v in deja.items() if os.path.basename(q[0]) not in k}     # une commande a pu le changer
        else:
            # relu jusqu'à la fin, ou jusqu'au prochain résumé de la session
            fin=next((j for j in range(pos+1,len(ctx)) if ctx[j]<ctx[j-1]*.6),len(ctx)); cout=s*(W+Q*max(0,fin-pos-1))
            if k in deja: B+=cout; nB+=1
            elif k in lus and k not in vu: C+=cout; nC+=1
            deja[k]=1; lus[k]=1; vu.add(k)
if not tot: print('rien à compter'); sys.exit(2)
ctxs.sort(); o=dict(total=round(tot/1e6,3),relu_seul=round(relu/tot,3),sessions=nses,reponses=len(ctxs),contexte_median=ctxs[len(ctxs)//2],contexte_90=ctxs[int(len(ctxs)*.9)],
 plafond={p:round(v/tot,3) for p,v in A.items()},meme_fichier=(nB,round(B/tot,4)),autre_agent=(nC,round(C/tot,4)))
print(json.dumps(o,ensure_ascii=False,indent=None if '--json' in sys.argv else 1))
