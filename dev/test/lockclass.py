"""Met une classe dans le contenu verrouille, SANS aucun texte du livre : niveaux, noms, sorts et effets seulement.
python3 lockclass.py <fichier de classe (json ou texte)>          -> lit et montre, n'ecrit rien
python3 lockclass.py <fichier> --write                            -> ecrit dans la fiche (meme cle, meme kid, nouveau pid)"""
import asyncio,json,sys,re,os,base64,hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
H='/home/claude/test/'; P='/home/claude/the-tavern/tools/character-sheet/index.html'; RX=r'(<script id="tav-pack" type="application/json">)(.*?)(</script>)'
b=lambda s:base64.urlsafe_b64decode(s+'='*(-len(s)%4)); e=lambda x:base64.urlsafe_b64encode(x).decode().rstrip('=')
def opened():
    s=open(P,encoding='utf-8').read(); m=json.loads(re.search(RX,s)[2]); w=m['w']; kek=hashlib.pbkdf2_hmac('sha256',open(H+'.code').read().strip().lower().encode(),b(w['salt']),w['it'],32)
    raw=AESGCM(kek).decrypt(b(w['iv']),b(w['wk']),None); return s,m,raw,json.loads(AESGCM(raw).decrypt(b(m['iv']),b(m['ct']),None))
def texts(c): return [f['t'] for F in [c['feats']]+[s['feats'] for s in c['subs'].values()] for f in F if f['t']]+[x for s in c['nsp'] for x in s['p']]
def write(c):
    assert not texts(c),'il reste du texte du livre'; s,m,raw,d=opened(); d['xc']=[x for x in d.get('xc',[]) if x['id']!=c['id']]+[c]
    t=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode(); iv=os.urandom(12); m.update(iv=e(iv),ct=e(AESGCM(raw).encrypt(iv,t,None)),pid=hashlib.sha256(t).hexdigest()[:12])
    open(P,'w',encoding='utf-8').write(re.sub(RX,lambda q:q[1]+json.dumps(m,separators=(',',':'))+q[3],s,count=1,flags=re.S)); print('ecrit, pid',m['pid'],'kid',m['kid'])
REF="t=>{const r=CLI.read(t,{spells:SPELLS.filter(s=>!s.x||s.x!=='x_'),prep:Object.fromEntries(Object.entries(PREP).filter(([k])=>!XC[k])),skills:SKILLS,tools:Object.keys(TOOLMAP)});return r.err?r:{full:r.d,chk:r.chk,bare:CLI.bare(r.d)}}"
async def read(txt):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); cx=await br.new_context(); _,m,_,d=opened()
        await cx.add_init_script("localStorage.setItem('tavern.pack.%s',%s)"%(m['pid'],json.dumps(json.dumps(d)))); pg=await cx.new_page(); await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(1500); r=await pg.evaluate(REF,txt); await br.close(); return r
if __name__=='__main__':
    r=asyncio.run(read(open(sys.argv[1],encoding='utf-8').read()))
    if r.get('err'): sys.exit(r['err'])
    c=r['bare']; print('A VERIFIER',*r['chk'],sep='\n - '); print({k:c[k] for k in c if k not in('feats','subs','spells')}); print(len(c['spells']),c['spells'])
    for n,F in [('',c['feats'])]+[(k,s['feats']) for k,s in c['subs'].items()]:
        print('==',n or c['n'],c['subs'][n]['sp'] if n else '')
        for f in F: print(f['l'],f['n'],'|',json.dumps([{k:v for k,v in p.items() if v} for p in f['m']]),f.get('o',''))
    if '--write' in sys.argv: write(c)
