"""Random play in each tool: clicks and values chosen at random (always the same for a given seed). Looks for crashes, NaN / undefined on screen, and a save that can't be read again.  python3 monkey.py [steps] [seeds]"""
import asyncio,sys
from playwright.async_api import async_playwright
N=int(sys.argv[1]) if len(sys.argv)>1 else 160; SEEDS=int(sys.argv[2]) if len(sys.argv)>2 else 2
R=[]
def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else str(a)[:2500],flush=True)
JS=r"""async ([seed,N,skip,keep])=>{
let s=seed*7919+13;const rnd=()=>{s=(s*1103515245+12345)&0x7fffffff;return s/0x7fffffff},pick=L=>L[Math.floor(rnd()*L.length)];const bad=[],trail=[],seen={};let err=null;
const onE=e=>{err=e.message||String(e.reason&&e.reason.message||e.reason)};addEventListener('error',onE);addEventListener('unhandledrejection',onE);const ce=console.error;console.error=(...a)=>{const m=a.map(x=>x&&x.message||String(x)).join(' ');if(!/Failed to load|net::/.test(m))err='console: '+m;ce(...a)};
window.confirm=()=>rnd()<.5;window.prompt=()=>'x';window.alert=()=>{};window.open=()=>null;HTMLElement.prototype.click0=HTMLElement.prototype.click;HTMLInputElement.prototype.showPicker=()=>{};HTMLAnchorElement.prototype.click=function(){};
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href]');if(a)e.preventDefault()},true);
const vis=e=>{const r=e.getBoundingClientRect();return r.width>1&&r.height>1&&!e.disabled&&getComputedStyle(e).visibility!=='hidden'};
const lab=e=>(e.dataset.act||e.dataset.pg||e.dataset.soc||e.dataset.ml||e.id||e.dataset.b||e.dataset.k||e.tagName)+(e.dataset.v?'='+e.dataset.v.slice(0,24):'')+' «'+(e.innerText||e.getAttribute('aria-label')||e.value||'').trim().replace(/\s+/g,' ').slice(0,26)+'»';
const S_=new RegExp(skip);let modal=0;
for(let i=0;i<N;i++){
  const M=[...document.querySelectorAll('.modal,#mlDlg,#turnDlg,#dlg')].filter(m=>!m.hidden&&m.getBoundingClientRect().width>1),root=M.length&&rnd()<.93?M[M.length-1]:document;
  const L=[...root.querySelectorAll('button,input:not([type=file]),select,textarea,summary,[data-act]')].filter(e=>vis(e)&&!S_.test((e.dataset.act||e.dataset.pg||e.dataset.soc||e.id||'')+' '+(e.innerText||'').slice(0,40)));if(!L.length){document.querySelectorAll('.modal').forEach(m=>m.hidden=true);continue}
  // prefer what was used the least
  let e=pick(L);for(let k=0;k<3;k++){const f=pick(L);if((seen[lab(f)]||0)<(seen[lab(e)]||0))e=f}const l=lab(e);seen[l]=(seen[l]||0)+1;trail.push(l);err=null;
  try{if(e.tagName==='SELECT'){const o=[...e.options].filter(x=>!x.disabled);if(o.length){e.value=pick(o).value;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}}
    else if(e.tagName==='INPUT'&&!/checkbox|radio|button/.test(e.type)||e.tagName==='TEXTAREA'){e.focus();e.value=e.type==='number'?pick(['','0','1','7','13','-3','20','999','2.5']):e.type==='date'?pick(['','2026-12-31']):pick(['','Aria','<b>x</b>"&\'','3','+2','1d8','-5','Dagger +1 (attuned)','é漢字 😀','2d6+3 fire','x'.repeat(80)]);e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));e.blur()}
    else HTMLElement.prototype.click0.call(e)}catch(x){err=x.message}
  if(i%4===0)await new Promise(r=>setTimeout(r,0));if(i%40===39)await new Promise(r=>setTimeout(r,60));
  const T=document.body.innerText,m=/(^|[^A-Za-z])(NaN|undefined|\[object)/.exec(T);const inj=document.querySelector('body b')&&[...document.querySelectorAll('b')].some(b=>b.textContent==='x'&&!b.closest('.mlP'));
  let sv=null;if(i%25===24)try{sv=new Function(keep)()}catch(x){sv='save: '+x.message}
  if(err||m||sv||inj){bad.push([i,err||(m&&'on screen: '+T.slice(Math.max(0,m.index-50),m.index+40).replace(/\s+/g,' '))||sv||'HTML typed by the player is shown as HTML',trail.slice(-3)]);if(bad.length>7)break;if(m||inj)break}
}
removeEventListener('error',onE);console.error=ce;return {bad,kinds:Object.keys(seen).length}}"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); B="http://localhost:8765/tools/"
        SH="const st=x=>JSON.stringify(x,(k,v)=>v&&typeof v==='object'&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort()):v),j=JSON.parse(JSON.stringify(S)),a=normalize(JSON.parse(JSON.stringify(j))),a1=JSON.parse(JSON.stringify(a)),b=normalize(JSON.parse(JSON.stringify(a)));if(st(a1)!==st(b))return 'a second reload changes the character';for(const k in j){if(k==='tools'){if((j.tools||[]).length!==(a1.tools||[]).length)return 'tools lost';continue}if(st(j[k])!==st(a1[k]))return 'a reload changes '+k+': '+st(j[k]).slice(0,200)+' / '+st(a1[k]).slice(0,200)}if(/:null/.test(JSON.stringify([S.hp,S.hpMax,S.abil,S.attacks])))return 'a number was lost '+JSON.stringify([S.hp,S.hpMax,S.abil]);exportDoc();return null"
        TR="const j=JSON.stringify(D);JSON.parse(j);const c=E().list.find(c=>!isFinite(c.hp)||!isFinite(c.max)||c.hp<0);return c?'creature '+JSON.stringify(c).slice(0,200):null"
        GT="JSON.stringify(st);const m=M();if(!m)return null;const t=Object.values(m.tok).find(t=>!isFinite(t.x)||!isFinite(t.y));return t?'token '+JSON.stringify(t):null"
        sheets=[("cleric",9,"Life Domain"),("fighter",12,"Champion"),("wizard",7,"Evoker"),("druid",8,"Circle of the Land"),("monk",11,"Warrior of the Open Hand"),("warlock",5,"Fiend Patron"),("barbarian",3,""),("rogue",17,"Thief"),("bard",20,"College of Lore"),("paladin",6,"Oath of Devotion"),("ranger",10,"Hunter"),("sorcerer",14,"Draconic Sorcery")]
        async def one(t,url,seed,skip,keep,setup=None,w=1300,h=900):
            cx=await br.new_context(viewport={"width":w,"height":h}); pg=await cx.new_page(); pe=[]; pg.on("pageerror",lambda e:pe.append(str(e)[:300])); pg.set_default_timeout(300000); await pg.goto(B+url); await pg.wait_for_timeout(1500)
            if setup: await pg.evaluate(*setup) if isinstance(setup,tuple) else await pg.evaluate(setup)
            try: r=await pg.evaluate(JS,[seed,N,skip,keep])
            except Exception as e: r=dict(bad=["stopped: "+str(e)[:300]],kinds=0)
            await pg.wait_for_timeout(400); await pg.reload(); await pg.wait_for_timeout(1500); al=await pg.evaluate("()=>document.body.innerText.length>90"); ok(f"{t}: {N} random steps, {r['kinds']} different controls",[r["bad"],[x for x in pe if 'x' and x not in str(r['bad'])][:3],al],[[],[],True]); await cx.close()
        for i,(c,l,s) in enumerate(sheets):
            await one(f"sheet {c} {l}","character-sheet/",i+1,"glShow|glJoin|tcBtn|print|download|export|pdf|charDel|Feedback|homeLink",SH,("([c,l,s])=>{newChar();S.example=false;S.name='Zed';S.classes=[{cls:c,level:l,sub:s&&SUBS[c].list[s]?s:'',hdUsed:0}];ABILS.forEach(([k],i)=>S.abil[k]=16-i);S.hpMax=50;S.hp=50;renderLists();refresh()}",[c,l,s]))
        for k in range(SEEDS*2): await one(f"tracker, seed {k+1}","combat-tracker/",k+31,"Export|Import|Feedback|download",TR,"()=>{addMonster('Goblin Warrior',3);addMonster('Lich',1);addMonster('Adult Red Dragon',1);['Aria','Bob','Cid'].forEach((n,i)=>TRK.addPc({name:n,max:20+i*9,ac:14+i}));E().list.forEach((c,i)=>c.init=20-i);render();save()}",*( (1300,900) if k%2 else (900,1100)))
        for k in range(SEEDS): await one(f"Game Table, seed {k+1}","game-table/",k+61,"Export|Import|Feedback|download|trkWin",GT,"()=>{ACT.blank&&ACT.blank();const m=M();if(m){addOwn({name:'Aria',kind:'pc',hp:20,max:20},1);addOwn({name:'Ogre',kind:'mon',hp:50,max:50},2)}drawUi()}")
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
