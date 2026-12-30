import asyncio,json,subprocess,sys,time
from playwright.async_api import async_playwright
OLD="old" in sys.argv; RULES="/tmp/old.rules" if OLD else "/home/claude/the-tavern/firestore.rules"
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
    sv=subprocess.Popen(["node","/home/claude/test/fakefire.js",RULES],stdout=subprocess.PIPE); sv.stdout.readline()
    try:
      async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        async def dev(who,w,h,mob=False):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob,permissions=["clipboard-read","clipboard-write"]); await cx.add_init_script(FAKE%json.dumps(who)); pg=await cx.new_page(); pg.errs=[]; pg.on("pageerror",lambda e:pg.errs.append(str(e)[:400])); return cx,pg
        cd,D=await dev("dm",1300,850); await D.goto(T); await D.wait_for_timeout(1200)
        # alone, without the tracker
        await D.click("[data-act=opts]"); await D.click("#oLink"); await D.click("[data-act=close]"); await D.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await D.wait_for_timeout(400)
        await D.click("[data-act=players]"); await D.click("[data-act=gStart]"); code=await wait(D,"()=>st.game&&st.game.code")
        if OLD: ok("before the new rules: a clear message",[code,"new rules" in await D.inner_text("#gBox")],[None,True]); print(await D.inner_text("#gBox")); await br.close(); return
        P=[]
        for who,name in (("bob","Borin"),("zoe","Zoe")):
            cx,A=await dev(who,820,1180,True); await A.goto(T+"?join="+code); await A.wait_for_timeout(1500); await A.fill("#jName",name); await A.click("[data-act=joinGo]"); await wait(A,"()=>!!RM"); P.append(A); await wait(D,f"()=>Object.values(ON.mem).some(m=>m.c.name==='{name}')"); await D.locator("[data-act=gOk]").first.click(); await wait(A,"()=>!!rmMine()")
        ok("two players without a sheet, each their token",[await a.evaluate("()=>rmMine().name") for a in P],["Borin","Zoe"]); ok("no sheet button",await P[0].locator("#trkBtn").is_visible(),False); await D.click("[data-act=close]")
        x0=await P[1].evaluate("()=>rmMine().x"); await P[1].evaluate("()=>{const t=rmMine();RM.pend={x:t.x-3,y:t.y,m:pS.map.id};rmSend()}"); ok("Zoe moves, Borin sees it",await wait(P[0],f"()=>pS.tokens.find(t=>t.name==='Zoe').x==={x0-3}"))
        r=await P[0].evaluate("()=>GM().set('games/'+RM.rec.g+'/moves/Uzoe',{m:pS.map.id,x:1,y:1,at:Date.now()}).then(()=>'yes',e=>e.code)"); ok("Borin can't move Zoe",r,"not_granted")
        await D.evaluate("()=>{const m=M(),t=m.tok[m.own[0].id],x=t.x,y=t.y;ENV(m).d=[{id:'dA',a:[x+1,y],b:[x+1,y+1]},{id:'dB',a:[x+6,y],b:[x+6,y+1]},{id:'dC',a:[x,y],b:[x,y+1],lock:true}];save()}"); ok("doors reach the players",await wait(P[0],"()=>pS.env&&pS.env.doors.length===3"))
        me=0 if await P[0].evaluate("()=>rmMine().name")==await D.evaluate("()=>M().own[0].name") else 1
        await P[me].evaluate("()=>rmDoor(pS.env.doors[0])"); ok("a player opens the door beside them",await wait(D,"()=>M().env.d[0].open")); await P[me].evaluate("()=>rmDoor(pS.env.doors[1])"); ok("too far: told so",await P[me].evaluate("()=>document.getElementById('toast').innerText.includes('next to the door')")); await P[me].evaluate("()=>rmDoor(pS.env.doors[2])"); ok("locked: stays closed, the player sees the padlock",await wait(P[me],"()=>pS.env.doors[2].lk")); ok("   closed",await D.evaluate("()=>!!M().env.d[2].open"),False)
        await D.evaluate("()=>{const m=M(),t=m.tok[m.own[0].id],x=t.x,y=t.y;m.env.r=[(x)+','+(y+1)];m.env.n=[{id:'n1',x:x+3,y:y+3,l:'1',txt:'Zorg waits'}];m.env.o=[{id:'oA',x:x+1,y:y+1,w:1,h:1,k:'chest',n:'Chest',txt:'A silver key'},{id:'oB',x:x+5,y:y,w:1,h:1,k:'chest',n:'Chest',txt:'Far gold'},{id:'oC',x:x-1,y:y+1,w:1,h:1,k:'chest',n:'Chest',hid:true}];m.env.t=[newTrap('pit',0,x,y+3,2,2)];selE=null;save()}"); ok("objects reach the players, nothing secret",await wait(P[me],"()=>pS.env.objs&&pS.env.objs.length===2")); ok("   no note, no trap, no content",await P[me].evaluate("()=>/Zorg|Pit|silver|Far gold/.test(JSON.stringify(pS))"),False)
        await P[me].evaluate("()=>rmObj(pS.env.objs[1])"); ok("chest too far: told so",await P[me].evaluate("()=>document.getElementById('toast').innerText.includes('next to it')")); await P[me].evaluate("()=>rmObj(pS.env.objs[0])"); ok("a player opens the chest beside them",await wait(D,"()=>M().env.o[0].open")); ok("   and reads what is inside",await wait(P[me],"()=>document.getElementById('dlgP').innerText.includes('A silver key')")); await P[me].screenshot(path="/tmp/on_chest.png"); await P[me].evaluate("()=>close_()")
        await P[me].evaluate("()=>{const t=rmMine();RM.pend={x:t.x,y:t.y+3,m:pS.map.id};rmSend()}"); ok("walks on the trap: the DM is told, not the player",await wait(D,"()=>trapQ&&document.getElementById('card').innerText.includes('steps on it')")); ok("   the player sees nothing",await P[me].evaluate("()=>(pS.env.traps||[]).length"),0); await D.click("[data-act=trGo]"); ok("   once it goes off, they see it",await wait(P[me],"()=>pS.env.traps[0].st==='sprung'")); await D.evaluate("()=>{undo();undo();selE=null;drawUi()}")
        n0=await D.evaluate("()=>(st.game.imgs||[]).length"); old=await D.evaluate("()=>st.cur"); await D.evaluate("async()=>{await libAdd('cave');showLive()}"); await D.wait_for_timeout(900); await D.evaluate("()=>{ACT.lib;M().own.push({id:'zz1',name:'Borin',kind:'pc',size:'Medium',hp:10,max:10,temp:0,init:null,cond:{}});place(ownC(M().own[0]),...pcSpot());save()}"); ok("ready-made map: the picture reaches the players",await wait(P[me],"()=>pS.map.lib==='cave'&&IMG['lib-cave']&&IMG['lib-cave'].ok")); ok("   without copying it into Firebase",await D.evaluate("()=>(st.game.imgs||[]).length"),n0); ok("   no wall sent",await P[me].evaluate("()=>/\"w\":\\[/.test(JSON.stringify(pS))"),False); await D.evaluate("id=>{openMap(id);showLive()}",old); await wait(P[me],"()=>!pS.map.lib"); await D.evaluate("()=>libAdd('castle')"); await D.wait_for_timeout(1800); ok("prepared map: the online players stay on theirs",[await P[me].evaluate("()=>!pS.map.lib"),await D.evaluate("()=>[M().lib,prepping()]")],[True,["castle",True]]); x0=await P[me].evaluate("()=>rmMine().x"); await P[me].evaluate("()=>{const t=rmMine();RM.pend={x:t.x+1,y:t.y,m:pS.map.id};rmSend()}"); ok("   and their moves still count",await wait(P[me],f"()=>rmMine().x==={x0+1}")); ok("   on the DM's side too, without leaving the prepared map",await D.evaluate("()=>[M().lib,!!fogBits]"),["castle",True]); await D.evaluate("id=>openMap(id)",old); await wait(P[me],"()=>!pS.map.lib")
        await D.evaluate("()=>newMap({name:'Second',w:1400,h:700,cols:20,bg:'#55624a'})"); ok("a new map: the players don't follow by themselves",await D.evaluate("()=>prepping()")); await D.evaluate("()=>showLive()"); ok("the players follow to another map",await wait(P[0],"()=>pS.map.w===1400&&pS.tokens.length===0")); await P[0].screenshot(path="/tmp/on10.png")
        await P[0].click("#mapBtn"); await P[0].click("#dlg [data-act=rmHome]"); await P[0].wait_for_timeout(800); ok("back to the own table, and again in the game",await P[0].evaluate("()=>!RM&&GameLink.mine().length")); await P[0].click("#empty [data-act=join]"); await P[0].click("[data-act=enter]"); ok("   in",await wait(P[0],"()=>RM&&RM.st==='on'&&!!pS"))
        await P[0].click("#mapBtn"); await P[0].click("#dlg [data-act=rmLeave]"); ok("leaving tells the DM",await wait(D,"()=>Object.keys(ON.mem).length===1"))
        # sheet alone: join from the sheet, concentration
        cx,A=await dev("cara",1200,900); await A.goto(B+"tools/character-sheet/"); await A.wait_for_timeout(1300); await A.evaluate("()=>{newChar();S.name='Cara';S.classes=[{cls:'wizard',level:5,sub:'',hdUsed:0}];S.hpMax=30;S.hp=30;S.effects.push({id:'c1',name:'Haste',on:true,conc:true,du:'none',q:1,left:0,fx:{}});renderLists();refresh();saveNow();ACT.glShow()}"); await A.wait_for_timeout(500); await A.fill("#glCode",code); await A.click("[data-act=glJoin]"); ok("joins from the sheet",await wait(D,"()=>Object.values(ON.mem).some(m=>m.c.name==='Cara')")); await A.wait_for_timeout(300); await A.screenshot(path="/tmp/on11.png")
        await D.click("[data-act=players]"); await D.click("[data-act=gOk]"); await D.click("[data-act=close]"); ok("connected",await wait(A,"()=>document.getElementById('glState').textContent==='Connected'")); ok("token with 30 HP",await wait(D,"()=>{const c=creatures().find(c=>c.name==='Cara');return c&&c.hp===30}"))
        await D.evaluate("()=>hp(creatures().find(c=>c.name==='Cara').id,12,'dmg')"); ok("DM's damage rolls the concentration save on the sheet",await wait(A,"()=>S.hp===18&&log.some(l=>/Concentration save/.test(l.label))")); await A.wait_for_timeout(300); await A.screenshot(path="/tmp/on12.png")
        await A.evaluate("()=>{const b=document.getElementById('hpAmt');b.value=4;document.querySelector('[data-act=heal]').click()}"); ok("healing on the sheet shows on the table",await wait(D,"()=>creatures().find(c=>c.name==='Cara').hp===22"))
        await A.evaluate("()=>openChar(Object.keys(roster.list).find(k=>k!==roster.cur))"); await A.wait_for_timeout(900); ok("another character: not linked, nothing sent",[await A.evaluate("()=>!/Connected/.test(document.getElementById('glState').hidden?'':document.getElementById('glState').textContent)"),await D.evaluate("()=>creatures().find(c=>c.name==='Cara').hp")],[True,22])
        ok("errors",D.errs+A.errs+P[0].errs+P[1].errs,[]); ok("refused",await D.evaluate("()=>window.__deny||[]"),[])
        print(sum(R),"/",len(R)); await br.close()
    finally: sv.kill()
asyncio.run(main())
