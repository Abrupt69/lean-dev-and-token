#!/usr/bin/env python3
"""formule.py DOSSIERS... : l'équation d'une session face aux vraies transcriptions (lecture seule).
Session = suite de n réponses entre deux résumés. B = contexte de départ, a = tokens ajoutés par réponse, S = tokens écrits.
Prévu = 1,25[B+(n-1)a] + 0,1[(n-1)B + a(n-1)(n-2)/2] + 5S. Longueur la moins chère par réponse : n* = racine(23(B-a)/a)."""
import sys,os,glob,json,statistics as st,math
P=[]; vus=set()
for f in sorted({f for s in sys.argv[1:] for f in glob.glob(os.path.join(s,'**','*.jsonl'),recursive=True)},key=os.path.getmtime):
    seg=[]; rep={}; ordre=[]
    for l in open(f,errors='ignore'):
        if '"usage"' not in l: continue
        try: m=json.loads(l)['message']; u=m['usage']; i=m['id']; g=[u.get(k) or 0 for k in('input_tokens','cache_creation_input_tokens','cache_read_input_tokens','output_tokens')]
        except Exception: continue
        if i in vus: continue
        if i not in rep: ordre.append(i); rep[i]=g
        else: rep[i][3]=max(rep[i][3],g[3])
    vus|=set(ordre); cur=[]
    for i in ordre:
        g=rep[i]; x=sum(g[:3])
        if not x: continue
        if cur and x<sum(cur[-1][:3])*.6: P.append((f,cur)); cur=[]
        cur.append(g)
    if cur: P.append((f,cur))
R=[]
for f,c in P:
    n=len(c)
    if n<10: continue
    B=sum(c[0][:3]); a=(sum(c[-1][:3])-B)/(n-1); S=sum(g[3] for g in c)
    if a<=0: continue
    vrai=sum(g[0]+1.25*g[1]+.1*g[2]+5*g[3] for g in c)
    prevu=1.25*(B+(n-1)*a)+.1*((n-1)*B+a*(n-1)*(n-2)/2)+5*S
    R.append((n,B,a,vrai,prevu,'agent' in os.path.basename(f) or 'subagents' in f,math.sqrt(23*max(B-a,0)/a)))
def dit(nom,r):
    if not r: return
    e=[x[4]/x[3]-1 for x in r]; tot=sum(x[4] for x in r)/sum(x[3] for x in r)-1
    q=lambda v:[round(z,3) for z in st.quantiles(v,n=4)] if len(v)>3 else v
    print(nom,len(r),'sessions | coût réel',round(sum(x[3] for x in r)/1e6),'M | écart prévu/réel total',f'{tot:+.1%}','| quartiles',q(e),'| n',q([x[0] for x in r]),'| B',q([x[1] for x in r]),'| a',q([x[2] for x in r]),'| n*',q([x[6] for x in r]))
    print('   part à moins de 10 % :',round(sum(abs(x)<.1 for x in e)/len(e),2),'| corrélation n/n* > 1 :',round(sum(x[0]>x[6] for x in r)/len(r),2))
dit('tout',R); dit('sessions principales',[x for x in R if not x[5]]); dit('agents',[x for x in R if x[5]])
