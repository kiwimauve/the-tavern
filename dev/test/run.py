#!/usr/bin/env python3
"""Lance les tests en parallele.  python3 run.py                 -> seulement les outils modifies (git) : pendant le travail
                                 python3 run.py all             -> tout : une fois, juste avant de publier
                                 python3 run.py sheet tracker table online site | nom_de_test   [-j N]
Un echec est relance seul une fois : s'il passe, il est note « instable » (machine chargee), sinon KO. Sorties : /tmp/tests/<test>.txt"""
import subprocess,sys,time,re,os,threading,queue,urllib.request
H=os.path.dirname(os.path.abspath(__file__)); REPO=os.environ.get('TAVERN','/home/claude/the-tavern'); OUT='/tmp/tests'; os.makedirs(OUT,exist_ok=True)
G=dict(
 sheet='mine xcpack realtxt species itemread itemsweep reopen magic pdfgear xclass spslot spitem forest castz smoke askm bard book ch1 cnt condi critw duel expert gap gloss gwm heal mv passp pslots ranged rng rolls se skd sum tabo tabp tmpk todo ws wshp',
 tracker='endf layout twowin monkey diffi paste cround rnpc facs humn clrall deal death neg pdeal pfull ppt saves social tcrit',
 table='tpic table table2 tcloud dock envt stuff lib prep gridm trkwin',
 online='pwreset access minesync chat dsave dstable rulestat socg multi combat shjoin aoe inireq fxlink online online2 trksh adminru',      # partagent le port 8766 : toujours l'un apres l'autre
 site='stats pages')
G={k:v.split() for k,v in G.items()}
NEWUI=('layout','monkey','twowin')  # these use the tracker as a new visitor sees it; the others use its Classic style
def changed():
    f=subprocess.run('git diff --name-only origin/main; git ls-files -o --exclude-standard',shell=True,cwd=REPO,capture_output=True,text=True).stdout.split('\n'); g=set()
    for x in f:
        if x.startswith('tools/character-sheet/') or x in('class-import.js','my-content.js'): g.add('sheet')
        elif x.startswith('tools/combat-tracker/'): g|={'tracker'}
        elif x.startswith('tools/game-table/'): g.add('table')
        elif x in('account.js','game-link.js','effects-link.js','chat.js','token-pics.js','area-spells.js','firestore.rules'): g|={'online','site'}
        elif x=='index.html' or x.startswith('admin/'): g.add('site')
    return sorted(g)
def server():
    try: urllib.request.urlopen('http://localhost:8765/',timeout=3); return None
    except Exception: pass
    p=subprocess.Popen([sys.executable,'-m','http.server','8765','-d',REPO],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL); time.sleep(1); return p
def one(t,limit=420):
    t0=time.time()
    try: r=subprocess.run([sys.executable,os.path.join(H,t+'.py')],env={**os.environ,**({} if t in NEWUI else {'PYTHONPATH':os.path.join(H,'compat')})},capture_output=True,text=True,timeout=limit,stdin=subprocess.DEVNULL,cwd=H); o=r.stdout+('\n'+r.stderr[-1500:] if r.returncode else ''); rc=r.returncode
    except subprocess.TimeoutExpired as e: o=(e.stdout or b'').decode() if isinstance(e.stdout,bytes) else (e.stdout or ''); o+='\nTIMEOUT'; rc=9
    open(f'{OUT}/{t}.txt','w').write(o); L=[l for l in o.strip().split('\n') if l.strip()]; ko=[l for l in L if re.match(r'\s*(KO|FAIL|XX)\b',l)]
    m=[re.match(r'\s*(\d+)\s*/\s*(\d+)\s*$',l) for l in L]; m=[x for x in m if x]; bad=rc!=0 or ko or any(x[1]!=x[2] for x in m[-1:]); return dict(t=t,s=time.time()-t0,bad=bool(bad),ko=ko,last=L[-1][:110] if L else '')
if __name__=='__main__':
    a=sys.argv[1:]; j=int(a.pop(a.index('-j')+1)) if '-j' in a else 3; a=[x for x in a if x!='-j']
    import fcntl; lk=open(OUT+'/lock','w')
    try: fcntl.flock(lk,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except OSError: sys.exit('un autre run.py tourne deja')
    if not a: a=changed(); print('modifie :',' '.join(a) or 'rien')
    if a==['all']: a=list(G)
    names=[]; [names.append(t) for x in a for t in G.get(x,[x]) if t not in names and os.path.exists(os.path.join(H,t+'.py'))]
    try: D=__import__('json').load(open(os.path.join(H,'durees.json')))
    except Exception: D={}
    names.sort(key=lambda t:-D.get(t,30)); on=[t for t in names if t in G['online']]; q=queue.Queue(); [q.put([t]) for t in names if t not in on]
    if on: q.queue.appendleft(on); q.unfinished_tasks+=1
    sv=server(); R=[]; t0=time.time(); say=lambda k,r:print(f"{k:<4}{r['t']:<10}{r['s']:5.0f}s  {r['last']}",flush=True)
    def w():
        while 1:
            try: n=q.get_nowait()
            except queue.Empty: return
            for t in n: r=one(t); R.append(r); say('?' if r['bad'] else 'ok',r)
    T=[threading.Thread(target=w) for _ in range(j)]; [t.start() for t in T]; [t.join() for t in T]
    bad=[]
    for r in [r for r in R if r['bad']]:
        n=one(r['t']); say('KO' if n['bad'] else 'instable',n); [print('     ',k[:300]) for k in (n['ko'] if n['bad'] else r['ko'])]
        if n['bad']: bad.append(r['t'])
    for r in R:
        if not r['bad']: D[r['t']]=round(r['s'])
    __import__('json').dump(D,open(os.path.join(H,'durees.json'),'w'))
    print(f"{len(R)-len(bad)} / {len(R)} suites, {round(time.time()-t0)} s (a la suite : {round(sum(r['s'] for r in R))} s)",'KO: '+' '.join(bad) if bad else '')
    if sv: sv.kill()
    sys.exit(bool(bad))
