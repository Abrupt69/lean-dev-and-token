#!/usr/bin/env python3
"""One task at a time / Une tâche à la fois. Python 3.8+, git, Linux.
  une-tache.py installe                                   the git repository of the current folder refuses commits without an open task
  une-tache.py etat                                       what is open
  une-tache.py commence "name" --qui WHO [--urgence] [--reprise-de "finished task"] [--idee MINUTES] [--idee-tokens MILLIONS] [--genre KIND] [--devis LOW LIKELY HIGH]     refused if a task is already open
  une-tache.py finit --essai "COMMAND" --vu "what was seen working"     the test runs here and must pass
  une-tache.py abandonne "reason"                         refused until the project is back to what it was before the task
Give --idee every time: devis.py needs it, and it cannot be changed afterwards. Every failed test is counted in "refus".
History is kept in .git/une-tache.histoire.jsonl: cout-par-tache.py and devis.py read it.
A guard rail, not a safe: --no-verify still goes around it."""
import json,os,sys,subprocess,time,argparse,fcntl
r=subprocess.run(['git','rev-parse','--show-toplevel','--absolute-git-dir','--git-path','hooks'],capture_output=True,text=True)
if r.returncode: sys.exit('REFUSÉ : pas dans un dépôt git')
JEU,G,CROCHETS=r.stdout.split('\n')[:3]; CROCHETS=os.path.abspath(CROCHETS); F=os.path.join(G,'une-tache.json'); H=F[:-5]+'.histoire.jsonl'
def non(m): print('REFUSÉ :',m); sys.exit(1)
def lit():
    try: return json.load(open(F,encoding='utf-8'))
    except FileNotFoundError: return []
def ecrit(p,fait=None):
    json.dump(p,open(F+'.n','w',encoding='utf-8'),ensure_ascii=False,indent=1); os.replace(F+'.n',F)
    if fait: open(H,'a',encoding='utf-8').write(json.dumps(fait,ensure_ascii=False)+'\n')
def tete(): return subprocess.run(['git','-C',JEU,'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()
def propre():
    s=subprocess.run(['git','-C',JEU,'status','--porcelain','-uno'],capture_output=True,text=True)
    if s.returncode: non('git ne répond pas')
    if s.stdout.strip(): non('le projet a des changements pas enregistrés :\n'+s.stdout[:600])
a=argparse.ArgumentParser(); s=a.add_subparsers(dest='c',required=True); s.add_parser('etat'); s.add_parser('installe'); s.add_parser('crochet')
c=s.add_parser('commence'); c.add_argument('nom'); c.add_argument('--qui',required=True); c.add_argument('--urgence',action='store_true'); c.add_argument('--reprise-de')
for x in('--idee','--idee-tokens'): c.add_argument(x,type=float)
c.add_argument('--genre'); c.add_argument('--devis',type=float,nargs=3)
f=s.add_parser('finit'); f.add_argument('--essai',required=True); f.add_argument('--vu',required=True)
b=s.add_parser('abandonne'); b.add_argument('raison'); o=a.parse_args()
if o.c=='installe':
    c=os.path.join(CROCHETS,'pre-commit')
    if os.path.exists(c) and 'une-tache' not in open(c,encoding='utf-8',errors='replace').read(): non(f'un crochet existe déjà ({c}). Ajoutes-y : python3 "{os.path.abspath(__file__)}" crochet')
    os.makedirs(CROCHETS,exist_ok=True); open(c,'w',encoding='utf-8').write(f'#!/bin/sh\n# une-tache\nexec python3 "{os.path.abspath(__file__)}" crochet\n'); os.chmod(c,0o755); print('INSTALLÉ :',c); sys.exit()
if o.c=='crochet':
    if not lit(): non('aucune tâche ouverte. une-tache.py commence "nom" --qui TOI')
    sys.exit()
v=open(F+'.verrou','w'); fcntl.flock(v,fcntl.LOCK_EX); p=lit(); h=time.strftime('%F %H:%M')
if o.c=='etat':
    print('AUCUNE TÂCHE OUVERTE' if not p else '\n'.join(('EN COURS : ' if i==len(p)-1 else 'EN PAUSE (urgence) : ')+f"{t['nom']} · {t['qui']} · depuis {t['debut']}" for i,t in enumerate(p)))
elif o.c=='commence':
    if p and not o.urgence: non(f"« {p[-1]['nom']} » n'est pas finie ({p[-1]['qui']}, depuis {p[-1]['debut']}). Finis-la d'abord.")
    if len(p)>1: non('une urgence est déjà ouverte.')
    if o.urgence and not p: non("rien n'est en cours, une tâche normale suffit.")
    faites=[json.loads(l)['nom'] for l in open(H,encoding='utf-8')] if os.path.exists(H) else []
    if o.nom in faites: non('ce nom a déjà servi, prends-en un autre.')
    if o.reprise_de and o.reprise_de not in faites: non(f"« {o.reprise_de} » n'est pas dans les tâches finies.")
    if any(x is not None and not 0<x<1e9 for x in(o.idee,o.idee_tokens,*(o.devis or[]))) or(o.devis and sorted(o.devis)!=o.devis): non('--idee, --idee-tokens et --devis : des nombres plus grands que zéro, du mieux au pire.')
    plus={k:v for k,v in(('idee',o.idee),('idee_tokens',o.idee_tokens),('genre',o.genre),('devis',o.devis)) if v is not None}
    propre(); p.append({'nom':o.nom,'qui':o.qui,'debut':h,'urgence':o.urgence,'avant':tete(),**({'reprise_de':o.reprise_de} if o.reprise_de else {}),**plus,'refus':0}); ecrit(p); print('COMMENCÉE :',o.nom,'' if o.idee else '(sans --idee : elle ne servira pas aux prochains devis)')
else:
    if not p: non('aucune tâche ouverte.')
    t=p[-1]; propre()
    if o.c=='finit':
        if o.essai.strip() in('true',':') or len(o.vu.strip())<15: non('il faut un vrai essai, et une phrase qui dit ce qui a été vu.')
        r=subprocess.run(o.essai,shell=True,cwd=JEU).returncode
        if r:
            if 'refus' in t: t['refus']+=1; ecrit(p)
            non(f"l'essai a raté (code {r}). La tâche reste ouverte.")
        propre(); t.update(fin=time.strftime('%F %H:%M'),essai=o.essai,vu=o.vu,apres=tete())
    else:
        av=t.get('avant')
        if av and subprocess.run(['git','-C',JEU,'diff','--quiet',av,'HEAD']).returncode: non(f"le projet n'est pas revenu comme avant la tâche. D'abord : git -C {JEU} revert --no-edit {av[:9]}..HEAD")
        t.update(fin=h,abandon=o.raison)
    p.pop(); ecrit(p,t); print('FINIE :' if o.c=='finit' else 'ABANDONNÉE :',t['nom'])
    if p: print('On reprend :',p[-1]['nom'])
