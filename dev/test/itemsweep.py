"""Every item of the list, one by one: added, saved, read again, removed; then found again from many ways to write its name, and through a PDF import."""
import asyncio,json,os
from playwright.async_api import async_playwright
R=[]
def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else str(a)[:1800],flush=True)
JS=r"""()=>{
const NEW=()=>{S=normalize(blank());S.example=false;S.name='Mia';S.classes=[{cls:'fighter',sub:'',level:5,hdUsed:0}];S.abil={str:16,dex:14,con:14,int:10,wis:10,cha:10};S.acMode='auto';S.hpMax=40;S.hp=40;fxReset();renderLists();refresh()};
const fin=x=>typeof x==='number'&&isFinite(x),bad=[],P=(c,m,x)=>bad.push(c.n+': '+m+(x===undefined?'':' '+JSON.stringify(x)));NEW();
const snap=()=>JSON.stringify([acTotal(),hpMax(),score('str'),score('con'),(document.getElementById('speedEff')||{}).textContent,initTotal(),ABILS.map(([k])=>saveBonus(k)),skillBonus('perception'),Object.keys(defenses().res)]);const base=snap();let n=0;
for(const c of CAT){const B=c.k==='i'?miBases(c):[null];for(const b of (B.length?B:[null])){n++;S.items=[];S.attacks=[];S.acMode='auto';S.ac=10;fxReset();
  try{CT.open=-1;CT.f=null;const i=CAT.indexOf(c);if(!$('catDlg'))catOpen();ACT.catPick(String(i));if(b)CT.f.base=b.n;if(c.fx&&c.fx.rt)CT.f.rt='fire';ACT.catAdd();}catch(e){P(c,'crash on add',e.message);continue}
  const it=S.items[0];if(!it){P(c,'not added');continue}
  if(!fin(it.val)||it.val<0)P(c,'price',it.val);if(!fin(it.wt)||it.wt<0)P(c,'weight',it.wt);if(!it.name.trim())P(c,'no name');if(/undefined|NaN|null/.test(JSON.stringify([it.name,it.notes])))P(c,'text',[it.name,it.notes]);
  const w=c.k==='w'?c:b&&b.k==='w'?b:null;if(w){const a=S.attacks[0];if(!a)P(c,'no attack');else{if(a.item!==it.id)P(c,'attack not linked');if(!fin(atkBonus(a))||!fin(dmgBonus(a)))P(c,'attack numbers',[atkBonus(a),dmgBonus(a)]);if(!/^\d+(d\d+)?/.test(a.dmg||''))P(c,'damage',a.dmg);const g=atkWeapon(a);if(!g||g.n!==w.n)P(c,'attack read as',[w.n,g&&g.n,a.name])}}
  if(!fin(acTotal())||acTotal()<5||acTotal()>40)P(c,'AC',acTotal());if(!fin(hpMax()))P(c,'HP');
  const arm=c.arm||b&&b.arm;if(arm&&arm.k!=='S'&&acInfo().v<arm.ac)P(c,'armor not counted',[arm.ac,acInfo().v]);
  const s1=JSON.stringify(S),t=snap();S=normalize(JSON.parse(s1));fxReset();if(snap()!==t)P(c,'changes after a reload');if(JSON.stringify(S)!==s1)P(c,'saved differently');
  try{exportDoc()}catch(e){P(c,'crash in export',e.message)}
  try{renderLists();refresh()}catch(e){P(c,'crash on display',e.message)}
  S.items=[];S.attacks=[];S.ac=10;fxReset();refresh();if(snap()!==base)P(c,'leaves something after it is removed',snap());
}}
if($('catDlg'))$('catDlg').hidden=true;
return {n,items:CAT.length,bad}}"""
FIND=r"""()=>{
const V=[['as is',n=>n],['UPPER CASE',n=>n.toUpperCase()],['lower case',n=>n.toLowerCase()],['spaces around',n=>'  '+n+' '],['curly apostrophe',n=>n.replace(/'/g,'’')],['quantity after',n=>n+' (2)'],['attuned after',n=>n+' (attuned)'],['x2 after',n=>n+' x2'],['2x before',n=>'2x '+n],['number before',n=>'3 '+n],['dash instead of comma',n=>n.replace(', ',' - ')],['bullet before',n=>'• '+n],['requires attunement',n=>n+' (requires attunement)'],['rarity after',n=>n+' (rare)'],['price after',n=>n+', 50 gp'],['weight after',n=>n+' 3 lb.'],['no apostrophe',n=>n.replace(/'/g,'')],['double space',n=>n.replace(' ','  ')],['plus glued',n=>n.replace(', +',' +')]];
const out={};let tot=0;for(const [t,f] of V){const miss=[];for(const c of CAT){const q=f(c.n);if(q===c.n&&t!=='as is')continue;tot++;const g=catFind(q)||miFind(q);if(!g||g!==c&&g.n!==c.n)miss.push(q+' → '+(g?g.n:'nothing'))}out[t]=[miss.length,miss.slice(0,12)]}return {tot,out}}"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); cx=await br.new_context(viewport={"width":1400,"height":950}); pg=await cx.new_page(); E=[]; pg.on("pageerror",lambda e:E.append(str(e)[:300])); pg.set_default_timeout(240000)
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2200)
        for full in (False,True):
            if full:
                code=open('/home/claude/test/.code').read().strip() if os.path.exists('/home/claude/test/.code') else ''
                await pg.evaluate("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn",code); await pg.click("#tcGo"); await pg.wait_for_timeout(4000)
            r=await pg.evaluate(JS); print("   ",("everything" if full else "SRD only"),r["items"],"items,",r["n"],"ways to add them"); ok("every item: added, linked, saved, removed",r["bad"],[])
        f=await pg.evaluate(FIND); print("    names tried:",f["tot"])
        for k,(n,l) in f["out"].items(): print("    %-24s missed %d"%(k,n),l if n else "")
        json.dump(f,open("/tmp/find.json","w")); ok("errors",E,[]); print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
