"""Remplacements exacts.  from edit import site,gt   (sys.path.insert(0,'/home/claude/test'))
site('tools/combat-tracker/index.html',[(ancien,nouveau),...])  |  gt('app3.js',[...]) puis python3 /home/claude/gt/build.py
version('tracker','1.20.0') : change la version partout (sheet, tracker, table, site, README)"""
import re
R='/home/claude/the-tavern/'
def _s(p,L):
    s=open(p,encoding='utf-8').read()
    for a,b in L:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w',encoding='utf-8').write(s)
site=lambda f,L:_s(R+f,L)
gt=lambda f,L:_s('/home/claude/gt/'+f,L)
def _v(p,pat,new,n):
    s=open(p,encoding='utf-8').read(); s,k=re.subn(pat,lambda m:m[1]+new+m[2],s); assert k==n,(p,pat,k,n); open(p,'w',encoding='utf-8').write(s)
V=r'\d+\.\d+\.\d+'
def version(tool,new):
    head=r'(<meta name="version" content=")'+V+'(")'; app=r'(APP_VERSION\s*=\s*")'+V+'(")'
    if tool=='site':
        _v(R+'index.html',head,new,1); _v(R+'index.html',r'(SITE_VERSION\s*=\s*")'+V+'(")',new,1); _v(R+'README.md',r'(^# .*\(v)'+V+r'(\))' if 0 else r'(\A[^\n]*\(v)'+V+r'(\))',new,1); return
    d={'sheet':'character-sheet','tracker':'combat-tracker','table':'game-table'}[tool]
    if tool=='table': _v('/home/claude/gt/head.html',head,new,1); _v('/home/claude/gt/app1.js',app,new,1); import subprocess; subprocess.run(['python3','/home/claude/gt/build.py'],check=True)
    else: _v(R+f'tools/{d}/index.html',head,new,1); _v(R+f'tools/{d}/index.html',app,new,1)
    s=open(R+'index.html',encoding='utf-8').read(); m=re.search(r'tools/'+d+r'/[\s\S]{0,900}?version:"('+V+')"',s); assert m,d; s=s[:m.start(1)]+new+s[m.end(1):]; open(R+'index.html','w',encoding='utf-8').write(s)
    n={'sheet':'fiche personnage','tracker':'DM Combat Tracker','table':'Game Table'}[tool]; _v(R+'README.md',r'('+n+r' \(v)'+V+r'([),])',new,1)
