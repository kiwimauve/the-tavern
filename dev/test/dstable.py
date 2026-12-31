import asyncio,json,subprocess,sys,time
from playwright.async_api import async_playwright
B="http://localhost:8765/"; T=B+"tools/game-table/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
FAKE="""(()=>{const WHO=%s,rq=async(op,p,d)=>{const r=await(await fetch('http://localhost:8766',{method:'POST',body:JSON.stringify({op,p,d,u:WHO?{uid:'U'+WHO,email:WHO+'@players.tavern.local'}:null})})).json();if(r.err){if(r.err==='permission-denied')(window.__deny=window.__deny||[]).push(op+' '+p+' '+(r.why||''));const e=new Error(r.err);e.code=r.err;throw e}return r.d};
const W=(op,p,cb,bad)=>{let last,on=true;const go=async()=>{if(!on)return;try{const d=await rq(op,p),j=JSON.stringify(d);if(j!==last&&on){last=j;cb(d)}}catch(e){if(on){on=false;bad&&bad(e)}return}setTimeout(go,130)};go();return ()=>{on=false}};
window.TAVERN_TEST_BACKEND=async()=>({onAuth:f=>setTimeout(()=>f(WHO?{uid:'U'+WHO,email:WHO+'@players.tavern.local'}:null),40),get:p=>rq('get',p),set:(p,d)=>rq('set',p,d),update:(p,d)=>rq('update',p,d),del:p=>rq('del',p),list:p=>rq('list',p),bump:(p,f)=>rq('bump',p,f),watch:(p,c,b)=>W('get',p,c,b),watchList:(p,c,b)=>W('list',p,c,b),signOut:async()=>{}})})()"""
async def wait(pg,js,ms=6000):
    t=time.time()
    while time.time()-t<ms/1000:
        try:
            v=await pg.evaluate(js)
            if v: return v
        except Exception as e: pass
        await asyncio.sleep(.1)
    return await pg.evaluate(js)
def srv(op,p=None,d=None,u=None):
    import urllib.request
    return json.load(urllib.request.urlopen(urllib.request.Request("http://localhost:8766",data=json.dumps({"op":op,"p":p,"d":d,"u":u}).encode())))
async def main():
    sv=subprocess.Popen(["node","/home/claude/test/fakefire.js","/home/claude/the-tavern/firestore.rules"],stdout=subprocess.PIPE); sv.stdout.readline()
    try:
      async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        async def dev(who,w,h,mob=False):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob,permissions=["clipboard-read","clipboard-write"]); await cx.add_init_script(FAKE%json.dumps(who)); pg=await cx.new_page(); pg.errs=[]; pg.on("pageerror",lambda e:pg.errs.append(str(e)[:400])); return cx,pg
        cd,D=await dev("dm",1300,850); await D.goto(T); await D.wait_for_timeout(1500)
        await D.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await D.wait_for_timeout(500)
        ft=[x for x in D.frames if "combat-tracker" in x.url][0]; await ft.evaluate("()=>{addMonster('Goblin Warrior',2);E().list.forEach((c,i)=>c.init=10-i);render();save()}")
        await D.click("[data-act=players]"); await D.fill("#gName","Friday night"); await D.click("[data-act=gStart]"); code=await wait(D,"()=>st.game&&st.game.code"); ok("game started, code",len(code or ""),6); await D.wait_for_timeout(300); await D.screenshot(path="/tmp/on1.png")
        await D.click("[data-act=gCopy]"); inv=await D.evaluate("()=>navigator.clipboard.readText()"); ok("invitation",code in inv and "?join=" in inv); await D.click("[data-act=close]"); await D.click("[data-act=placeAll]")

        ca,A=await dev("aria",390,844,True); await A.goto(B+"tools/character-sheet/?join="+code); await A.wait_for_timeout(1500); a=A.evaluate
        await a("()=>{newChar();S.name='Aria';S.classes=[{cls:'cleric',level:3,sub:'',hdUsed:0}];S.hpMax=24;S.hp=24;renderLists();refresh();saveNow()}"); await A.wait_for_timeout(500); await a("()=>ACT.glShow()"); await A.click("[data-act=glJoin]"); await wait(D,"()=>document.getElementById('toast').innerText.includes('Aria')"); await D.click("[data-act=players]"); await D.wait_for_timeout(200); await D.click("[data-act=gOk]"); await D.click("[data-act=close]"); C="creatures().find(c=>c.name==='Aria')"; await wait(D,"()=>!!"+C); await a("()=>ACT.glHide()")
        d=D.evaluate; G="()=>{const c="+C+";return [c.hp,c.dead,c.ds||null]}"; K="()=>{const c=E().list.find(c=>c.name==='Aria');return [c.hp,!!c.dead,c.ds||null]}"; st="()=>[S.hp,S.deathS,S.deathF]"; roll=lambda v:a("v=>{const r=Math.random;Math.random=()=>v;ACT.death();Math.random=r;refresh();save()}",v); toast="()=>document.getElementById('toast').innerText"
        await d("()=>{sel="+C+".id;drawUi()}"); ok("alive: no death saves",await D.locator("#card .dsP").count(),0); await D.fill("#hpN","24"); await D.click("[data-act=hp][data-v=dmg]"); await wait(A,"()=>S.hp===0"); await A.wait_for_timeout(1300); ok("down: death saves on the card",await D.locator("#card .dsP button").count(),6)
        await D.fill("#hpN","4"); await D.click("[data-act=hp][data-v=dmg]"); ok("damage at 0 HP: 1 failure on the sheet",await wait(A,"()=>S.deathF===1")); await A.wait_for_timeout(1300); ok("   same in the tracker",[await d(G),await ft.evaluate(K)],[[0,False,[0,1]]]*2)
        await roll(.7); ok("a save on the sheet: seen here",await wait(D,"()=>JSON.stringify("+C+".ds)==='[1,1]'")); ok("   said","Aria makes a death save" in await d(toast)); ok("   in the turn order","down ✓1 ✕1" in await D.inner_text("#order")); await D.screenshot(path="/tmp/dg1.png")
        await D.locator("#card .dsf").nth(1).click(); ok("DM taps a failure: on the sheet",await wait(A,"()=>S.deathF===2&&S.deathS===1")); await A.wait_for_timeout(1300); await roll(.1); ok("third failure: dead here and in the tracker",[await wait(D,"()=>"+C+".dead"),await ft.evaluate(K)],[True,[0,True,None]]); ok("   said","Aria dies!" in await d(toast)); ok("   in the tracker's log once",await ft.evaluate("()=>log.filter(l=>l.label==='Aria dies!').length"),1); await D.screenshot(path="/tmp/dg2.png")
        await D.click("#card [data-act=undead]"); ok("Not dead: from nothing on the sheet",await wait(A,"()=>S.deathF===0&&S.deathS===0&&S.hp===0")); await A.wait_for_timeout(1300); await D.fill("#hpN","7"); await D.click("[data-act=hp][data-v=heal]"); ok("healed",await wait(A,"()=>S.hp===7"))
        await D.wait_for_timeout(5000); n0=len(srv("dump")["stat"]["log"]); await D.wait_for_timeout(4000); ok("nothing written when nothing happens",srv("dump")["stat"]["log"][n0+1:],[])
        ok("no errors",[D.errs,A.errs],[[],[]])
        # the table alone, with its own player token
        cx,X=await dev(None,390,844,True); await X.goto(T); await X.wait_for_timeout(1300); await X.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await X.wait_for_timeout(500); x=X.evaluate
        await x("()=>{M().own.push({id:'o1',name:'Borin',kind:'pc',hp:0,max:20,cond:{}},{id:'o2',name:'Rat',kind:'mon',hp:0,max:5,cond:{}});M().tok.o1={x:3,y:3};sel='o1';drawUi()}"); O="()=>{const c=creatures().find(c=>c.id==='o1');return [c.hp,c.dead,c.ds||null]}"
        await x("()=>hp('o1',3,'dmg')"); ok("alone: 1 failure",[await x(O),"1 death save failure" in await x(toast)],[[0,False,[0,1]],True]); await X.screenshot(path="/tmp/dg3.png"); await X.locator("#card .dsf").nth(2).click(); ok("   three: dead",[await x(O),"Borin dies!" in await x(toast)],[[0,True,None],True]); await x("()=>undo()"); ok("   Undo",await x(O),[0,False,[0,1]]); await x("()=>hp('o1',3,'heal')"); ok("   healed",await x(O),[3,False,None]); await x("()=>{sel='o2';drawUi()}"); ok("   not for monsters",await X.locator("#card .dsP").count(),0); ok("   no errors",X.errs,[])
        print(sum(R),"/",len(R)); await br.close()
    finally: sv.kill()
asyncio.run(main())
