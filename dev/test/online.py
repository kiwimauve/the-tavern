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
        # no account
        cn,N=await dev(None,390,844,True); await N.goto(T+"?join="+code); await N.wait_for_timeout(1500); ok("without an account: told to sign in",await N.locator("#dlg").inner_text()!="" and "account" in await N.locator("#dlg").inner_text()); await cn.close()
        # the player's sheet
        ca,A=await dev("aria",390,844,True); await A.goto(B+"tools/character-sheet/"); await A.wait_for_timeout(1500)
        await A.evaluate("()=>{newChar();S.name='Aria';S.classes=[{cls:'cleric',level:3,sub:'',hdUsed:0}];S.abil.con=14;S.abil.wis=16;S.hpMax=24;S.hp=24;const c=document.createElement('canvas');c.width=c.height=200;const x=c.getContext('2d');x.fillStyle='#2f6';x.fillRect(0,0,200,200);S.portrait=c.toDataURL('image/jpeg');renderLists();refresh();saveNow()}")
        mx=await A.evaluate("()=>[hpMax(),acTotal()]")
        await A.goto(T+"?join="+code.lower()); await A.wait_for_timeout(1800); await A.screenshot(path="/tmp/on2.png"); await A.click("[data-act=joinGo]"); await wait(A,"()=>!!RM"); ok("player waits",await wait(A,"()=>document.getElementById('empty').innerText.includes('Waiting for dm')"))
        ok("scene can't be read while waiting",srv("get","games/"+(await D.evaluate("()=>st.game.g"))+"/pub/scene",None,{"uid":"Uaria","email":"aria@players.tavern.local"}).get("err"),"permission-denied")
        ok("DM is told",await wait(D,"()=>!document.getElementById('toast').hidden&&document.getElementById('toast').innerText.includes('Aria')")); await D.click("[data-act=players]"); await D.wait_for_timeout(200); await D.screenshot(path="/tmp/on3.png"); await D.click("[data-act=gOk]")
        ok("player added to the fight with the sheet's numbers",await wait(D,f"()=>{{const c=creatures().find(c=>c.name==='Aria');return c&&c.max==={mx[0]}&&c.hp===24&&c.ac==={mx[1]}&&[c.kind]}}"),["pc"]); await D.click("[data-act=close]"); await D.wait_for_timeout(200)
        await D.click("[data-act=chip]:has-text('Aria')"); 
        ok("map arrives at the player",await wait(A,"()=>pS&&mapImg(pS.map)&&pS.tokens.length===1&&!!rmMine()"),True); ok("no hidden monster sent",await A.evaluate("()=>/Goblin/.test(JSON.stringify(pS))"),False); ok("portrait from the sheet",await D.evaluate("()=>picOf(creatures().find(c=>c.name==='Aria'))"),"s:aria"); await A.wait_for_timeout(500); await A.screenshot(path="/tmp/on4.png")
        # player moves
        T_="""([type,x,y])=>{cv.setPointerCapture=()=>{};cv.dispatchEvent(new PointerEvent(type,{pointerId:1,pointerType:'touch',clientX:x,clientY:y,bubbles:true,button:0}))}"""
        q=await A.evaluate("()=>{rmFocus(rmMine());const t=rmMine(),r=cv.getBoundingClientRect(),[x,y]=scr(t.x+.5,t.y+.5);return [x+r.left,y+r.top,pS.map.g.s*cam.z,t.x,t.y]}")
        await A.evaluate(T_,["pointerdown",q[0],q[1]]); await A.evaluate(T_,["pointermove",q[0]+q[2]*2,q[1]-q[2]]); await A.wait_for_timeout(100); ok("distance shown",await A.evaluate("()=>meas.txt"),"10 ft"); await A.screenshot(path="/tmp/on5.png"); await A.evaluate(T_,["pointerup",0,0])
        ok("the DM's table moves the token",await wait(D,f"()=>{{const t=M().tok[creatures().find(c=>c.name==='Aria').id];return t.x==={q[3]+2}&&t.y==={q[4]-1}}}")); ok("and the player sees it settled",await wait(A,f"()=>!RM.pend&&rmMine().x==={q[3]+2}"))
        await D.click("[data-act=undo]"); ok("the DM can undo it",await wait(A,f"()=>rmMine().x==={q[3]}"))
        # someone else's token
        await D.click("[data-act=showAll]"); ok("monsters shown to the player",await wait(A,"()=>pS.tokens.length===3"))
        g=await A.evaluate("()=>{fit();const t=pS.tokens.find(t=>t.kind==='mon'),r=cv.getBoundingClientRect(),[x,y]=scr(t.x+.5,t.y+.5);return [x+r.left,y+r.top,t.x]}"); n0=len(srv("dump")["stat"]["log"]); await A.evaluate(T_,["pointerdown",g[0],g[1]]); await A.evaluate(T_,["pointermove",g[0]+90,g[1]]); await A.evaluate(T_,["pointerup",0,0]); await A.wait_for_timeout(500); ok("a player can't move a monster",[await A.evaluate("()=>pS.tokens.find(t=>t.kind==='mon').x"),[x for x in srv("dump")["stat"]["log"][n0:] if "moves" in x]],[g[2],[]])
        # HP both ways, through the sheet in the frame
        fs=[x for x in A.frames if "character-sheet" in x.url][0]; ok("the sheet opens the right character and is connected",await wait(fs,"()=>S.name==='Aria'&&document.getElementById('glState').textContent"),"Connected")
        await D.evaluate("()=>{const c=creatures().find(c=>c.name==='Aria');sel=c.id;drawUi()}"); await D.fill("#hpN","9"); await D.click("[data-act=hp][data-v=dmg]"); ok("DM's damage reaches the sheet",await wait(fs,"()=>S.hp===15")); ok("and the player's map",await wait(A,"()=>rmMine().hpv[0]===15"))
        await fs.evaluate("()=>{ACT.cond('poisoned');S.hpTemp=5;refresh();save()}"); ok("the player's condition and Temp HP reach the tracker",await wait(ft,"()=>{const c=E().list.find(c=>c.name==='Aria');return c.cond.Poisoned&&c.temp===5}")); await D.wait_for_timeout(600); ok("no ping-pong",await fs.evaluate("()=>[S.hp,S.hpTemp]"),[15,5])
        await D.wait_for_timeout(5000); n0=len(srv("dump")["stat"]["log"]); await D.wait_for_timeout(4000); ok("nothing written when nothing happens",srv("dump")["stat"]["log"][n0+1:],[])
        await fs.evaluate("()=>{ACT.init()}"); ok("initiative goes to the tracker",await wait(ft,"()=>{const c=E().list.find(c=>c.name==='Aria');return c.init!=null}"),True)
        # DM changes while the player is away
        await A.goto("about:blank"); await D.evaluate("()=>TRK.hp(creatures().find(c=>c.name==='Aria').id,3,'dmg')"); await D.wait_for_timeout(900); await A.goto(T); ok("comes back by itself into the game",await wait(A,"()=>RM&&RM.st==='on'&&!!pS",8000)); fs=None
        for _ in range(50):
            L=[x for x in A.frames if "character-sheet" in x.url]
            if L: fs=L[0]; break
            await asyncio.sleep(.1)
        ok("damage taken while away is applied",await wait(fs,"()=>num(S.hp)+num(S.hpTemp)===17",8000))
        await D.evaluate("()=>TRK.hp(creatures().find(c=>c.name==='Aria').id,60,'dmg')"); ok("instant death from the DM reaches the sheet",await wait(fs,"()=>S.hp===0&&S.deathF===3",8000)); await fs.wait_for_timeout(900); await D.evaluate("()=>TRK.set(creatures().find(c=>c.name==='Aria').id,{dead:false})"); ok("Not dead reaches it too",await wait(fs,"()=>S.hp===0&&S.deathF===0",8000)); await D.wait_for_timeout(900)
        await fs.evaluate("()=>{S.deathF=3;refresh();save()}"); ok("death on the sheet reaches the tracker",await wait(D,"()=>creatures().find(c=>c.name==='Aria').dead===true",8000)); await fs.evaluate("()=>{S.deathF=0;S.hp=12;S.hpTemp=5;refresh();save()}"); ok("and coming back to life",await wait(D,"()=>{const c=creatures().find(c=>c.name==='Aria');return c.hp===12&&!c.dead}",8000)); await D.wait_for_timeout(500)
        # player changes while the DM is away
        await D.wait_for_timeout(900); await D.goto("about:blank"); await fs.evaluate("()=>{S.hpTemp=0;S.hp=20;refresh();save()}"); await A.wait_for_timeout(1200); await D.goto(T); ok("the DM's table comes back online",await wait(D,"()=>ON.up&&!!Object.keys(ON.mem).length",8000)); ok("and takes the sheet's Hit Points",await wait(D,"()=>{const c=creatures().find(c=>c.name==='Aria');return c&&c.hp===20&&c.temp===0}")); await A.wait_for_timeout(700); ok("sheet unchanged",await fs.evaluate("()=>S.hp"),20)
        # new encounter
        ft=[x for x in D.frames if "combat-tracker" in x.url][0]; await ft.evaluate("()=>{const e=blankEnc('Second');D.encs[e.id]=e;D.cur=e.id;const r=D.roster.find(r=>r.name==='Aria');r.max=24;ACT.partyAdd(r.id);render();save()}"); ok("in a new fight the creature takes the sheet's HP",await wait(D,"()=>{const c=creatures().find(c=>c.name==='Aria');return trk.name==='Second'&&c&&c.hp===20}")); await D.wait_for_timeout(1200); ok("and the sheet keeps its own",await fs.evaluate("()=>S.hp"),20)
        # turn, fog
        await D.click("[data-act=placeAll], [data-act=chip]"); await D.click("[data-act=next]"); ok("your turn",await wait(A,"()=>document.getElementById('toast').innerText.includes('your turn')")); await D.evaluate("()=>{setTool('fog');fogAll(true)}"); ok("fog reaches the player",await wait(A,"()=>pS.map.fogOn")); await A.wait_for_timeout(1500); await A.evaluate("()=>rmFocus(rmMine())"); await A.wait_for_timeout(200); await A.screenshot(path="/tmp/on6.png")
        await A.click("#trkBtn"); await A.wait_for_timeout(500); await A.screenshot(path="/tmp/on7.png"); await fs.evaluate("()=>ACT.glShow()"); await A.wait_for_timeout(400); await A.screenshot(path="/tmp/on8.png"); await A.click("#trk .th [data-act=trkShut]")
        # remove
        await D.click("[data-act=players]"); await D.wait_for_timeout(200); await D.screenshot(path="/tmp/on9.png"); await D.click("#gBox [data-act=gNo]"); ok("removed: back to the own table",await wait(A,"()=>!RM&&GameLink.mine().length===0",8000)); ok("sheet's Hit Points stay",json.loads(await A.evaluate("()=>localStorage.getItem('dnd-2024-sheet-v2:'+JSON.parse(localStorage.getItem('dnd-2024-roster-v1')).cur)"))["hp"],20)
        await D.click("[data-act=gEnd]"); await D.click("[data-act=gEnd]"); await D.wait_for_timeout(1500); ok("end: nothing left of the game",[k for k in srv("dump")["d"] if k.startswith(("games/","codes/"))],[])
        ok("DM errors",D.errs,[]); ok("player errors",A.errs,[]); ok("refused requests DM",await D.evaluate("()=>window.__deny||[]"),[]); ok("refused requests player",[x for x in await A.evaluate("()=>window.__deny||[]") if "stats/" not in x and "admins" not in x and "/pub/" not in x],[])
        print(sum(R),"/",len(R)); await br.close()
    finally: sv.kill()
asyncio.run(main())
