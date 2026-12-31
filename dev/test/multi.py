import asyncio,json,subprocess,time
from playwright.async_api import async_playwright
SRC=open('/home/claude/test/online2.py').read(); exec(SRC[SRC.index('FAKE='):SRC.index('async def main')])
B="http://localhost:8765/"; R=[]; RULES="/home/claude/the-tavern/firestore.rules"
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
MK="()=>{newChar();S.name='Aria';S.classes=[{cls:'cleric',level:5,sub:'',hdUsed:0}];S.abil.wis=16;S.hpMax=30;S.hp=22;renderLists();refresh();saveNow()}"
C="E().list.find(c=>c.name==='Aria')"
async def main():
    sv=subprocess.Popen(["node","/home/claude/test/fakefire.js",RULES],stdout=subprocess.PIPE); sv.stdout.readline()
    try:
      async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        async def dev(who,w,h,mob=False):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob); await cx.add_init_script(FAKE%json.dumps(who)); pg=await cx.new_page(); pg.errs=[]; pg.on("pageerror",lambda e:pg.errs.append(str(e)[:400])); return cx,pg
        cd,D=await dev("dm",1300,850); await D.goto(B+"tools/combat-tracker/"); await D.wait_for_timeout(1200); d=D.evaluate
        await D.click("#pgD summary"); await D.fill("#pgN","Friday"); await D.click("[data-pg=start]"); code=await wait(D,"()=>D.game&&D.game.code")
        # not signed in
        d=D.evaluate; names="()=>[D.game.n,...(D.games||[]).map(x=>x.n)]"; use=lambda n:d("n=>{const s=$('pgSel');s.value=[...s.options].find(o=>o.text===n).value;s.dispatchEvent(new Event('change',{bubbles:true}))}",n)
        g1=code; ca,A=await dev("aria",1400,900); a=A.evaluate; await A.goto(B+"tools/character-sheet/"); await A.wait_for_timeout(1500)
        mk="""n=>{newChar();S.name=n;S.classes=[{cls:'fighter',level:3,sub:'',hdUsed:0}];S.hpMax=n==='Cora'?16:30;S.hp=S.hpMax;renderLists();refresh();saveNow();return roster.cur}"""
        join="async c=>{ACT.glShow();$('glCode').value=c;await ACT.glJoin();ACT.glHide()}"; acc=lambda n:wait(D,"()=>{const e=Object.entries(pg.mem).find(x=>!x[1].ok&&x[1].c.name==='"+n+"');if(e){PGA.ok(e[0]);return true}}",9000)
        ar=await a(mk,"Aria"); await a(join,g1); await acc("Aria"); tag="()=>$('glTag').textContent"; ok("Aria in Friday",[await wait(A,"()=>$('glState').textContent==='Connected'"),await a(tag)],[True,"🎲 Friday"])
        # a second game for the same DM
        await use("+ New game…"); ok("form for the second game",await D.locator("#pgN").is_visible()); await D.screenshot(path="/tmp/mu1.png"); await D.fill("#pgN","Sunday"); await D.click("[data-pg=start]"); ok("two games",await wait(D,"()=>D.game&&D.game.n==='Sunday'&&D.game.code") is not None and await d(names),["Sunday","Friday"]); g2=await d("()=>D.game.code"); ok("   its own code, party and encounter",[g2!=g1,await d("()=>RO().length"),await d("()=>E().list.length")],[True,0,0])
        co=await a(mk,"Cora"); ok("Cora: not in a game, offered to join",await a(tag),"🎲 Join a game"); await A.click("#glTag"); t=await A.inner_text("#glDlgB"); ok("   sees her other game",["Aria in “Friday”" in t.replace("\n"," "),"Open Aria" in t],[True,True]); await A.screenshot(path="/tmp/mu2.png"); await a(join,g2); ok("   the DM gets the request in Sunday",await acc("Cora")); ok("Cora in Sunday",[await wait(A,"()=>$('glState').textContent==='Connected'"),await a(tag)],[True,"🎲 Sunday"])
        ok("one account, two games, one character each",sorted(await a("()=>GameLink.mine().map(r=>r.name+' '+r.n)")),["Aria Friday","Cora Sunday"]); ok("   the character menu says it",await a("()=>[...$('charSel').options].map(o=>o.text).filter(t=>t.includes('🎲')).sort()"),["Aria · 🎲 Friday","Cora · 🎲 Sunday"])
        await a("()=>ACT.glHide()"); await A.select_option("#charSel",ar); ok("open Aria: back in Friday by itself",[await wait(A,"()=>$('glTag').textContent==='🎲 Friday'"),await wait(A,"()=>$('glState').textContent==='Connected'")],[True,True])
        # the two characters open at the same time, in two tabs
        A2=await ca.new_page(); A2.errs=[]; A2.on("pageerror",lambda e:A2.errs.append(str(e)[:300])); await A2.goto(B+"tools/character-sheet/?char="+co); await A2.wait_for_timeout(1800); ok("two tabs, two games",[await a(tag),await A2.evaluate(tag)],["🎲 Friday","🎲 Sunday"])
        await wait(D,"()=>pg.up&&E().list.some(c=>c.name==='Cora'&&c.efl)"); await d("()=>{hpChange(E().list.find(c=>c.name==='Cora'),6,'dmg');render();save()}"); ok("DM in Sunday: Cora is hurt",await wait(A2,"()=>S.hp===10")); ok("   Aria isn't",await a("()=>S.hp"),30)
        await a("()=>{S.hp=21;refresh();save()}"); await A.wait_for_timeout(1500)
        await use("Friday"); await D.wait_for_timeout(300); await D.screenshot(path="/tmp/mu3.png"); ok("DM goes back to Friday: its party and encounter",[await d("()=>D.game.n"),await d("()=>RO().map(r=>r.name)"),await d("()=>E().list.map(c=>c.name)")],["Friday",["Aria"],["Aria"]]); ok("   what Aria did meanwhile arrives",await wait(D,"()=>E().list[0].hp===21",9000)); ok("   nobody has to be accepted again",await d("()=>Object.values(pg.mem).every(m=>m.ok)"))
        await d("()=>{hpChange(E().list[0],1,'dmg');render();save()}"); ok("   and the link works again",await wait(A,"()=>S.hp===20")); ok("   Cora stays connected in Sunday",await A2.evaluate("()=>$('glState').textContent"),"Connected")
        en=await d("()=>Object.values(D.encs).find(e=>e.list.some(c=>c.name==='Cora')).id"); await D.select_option("#encSel",en); ok("opening an encounter of Sunday goes to Sunday",await d("()=>[D.game.n,E().list.map(c=>c.name)]"),["Sunday",["Cora"]]); ok("   effects still linked for both",await d("()=>Object.values(D.encs).flatMap(e=>e.list).filter(c=>c.efl).length"),2)
        await D.reload(); await D.wait_for_timeout(1800); ok("tracker reloaded: same",await d(names),["Sunday","Friday"])
        # the Game Table
        M=await cd.new_page(); m=M.evaluate; M.errs=[]; M.on("pageerror",lambda e:M.errs.append(str(e)[:300])); await M.goto(B+"tools/game-table/"); await M.wait_for_timeout(1800); await M.keyboard.press("Escape"); mg="()=>[st.game.n,(st.games||[]).map(x=>x.n)]"; ok("table: both games known",await m(mg),["Sunday",["Friday"]]); await M.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await M.wait_for_timeout(1500); await m("()=>ACT.placeAll()"); await M.wait_for_timeout(600); m1=await m("()=>st.cur")
        ok("Cora's token on Sunday's map",await wait(M,"()=>{const c=creatures().find(c=>c.name==='Cora');return !!c&&!!M().tok[c.id]}"))
        P=await ca.new_page(); await P.goto(B+"tools/game-table/?game="+await a("()=>GameLink.mine().find(r=>r.n==='Sunday').g")); ok("   the player sees it",await wait(P,"()=>!!RM&&!!pS&&pS.tokens.some(t=>t.name==='Cora')",9000))
        await M.click("[data-act=players]"); await M.wait_for_timeout(200); await M.screenshot(path="/tmp/mu4.png"); await M.select_option("#gSel",label="Friday"); await M.wait_for_timeout(900); ok("table on Friday: no map yet, tracker follows",[await m("()=>[st.game.n,M()]"),await wait(D,"()=>D.game.n==='Friday'"),await d("()=>E().list.map(c=>c.name)")],[["Friday",None],True,["Aria"]]); await M.click("[data-act=close]") if await M.locator("#dlg").is_visible() else None; await M.screenshot(path="/tmp/mu5.png")
        await m("()=>newMap({name:'Tower',w:1400,h:700,cols:20,bg:'#55624a'})"); await M.wait_for_timeout(700); await m("()=>ACT.placeAll()"); await M.wait_for_timeout(500); ok("first map of Friday: shown to its players",await m("()=>[M().name,st.live===st.cur]"),["Tower",True]); Q=await ca.new_page(); await Q.goto(B+"tools/game-table/?game="+await a("()=>GameLink.mine().find(r=>r.n==='Friday').g")); ok("   Aria's player sees the Tower",await wait(Q,"()=>!!RM&&!!pS&&pS.map.w===1400&&pS.tokens.some(t=>t.name==='Aria')",9000)); ok("   Cora's player still sees the cave",await P.evaluate("()=>pS.map.w!==1400&&pS.tokens.map(t=>t.name)"),["Cora"])
        await m("()=>{const c=creatures().find(c=>c.name==='Aria');hp(c.id,3,'dmg')}"); ok("   damage from the table to Aria",await wait(A,"()=>S.hp===17",9000)); ok("   not to Cora",await A2.evaluate("()=>S.hp"),10)
        await M.click("#mapBtn"); await M.wait_for_timeout(200); await M.screenshot(path="/tmp/mu6.png"); await M.click(f"[data-act=mapOpen][data-v='{m1}']"); await M.wait_for_timeout(900); ok("opening a map of Sunday goes to Sunday",[await m(mg),await m("()=>creatures().map(c=>c.name)"),await m("()=>st.live===st.cur")],[["Sunday",["Friday"]],["Cora"],True])
        await P.evaluate("()=>{const t=rmMine();RM.pend={x:t.x+1,y:t.y,m:pS.map.id};window._x=t.x;rmSend()}"); ok("   Cora's player moves again",await wait(P,"()=>rmMine().x===window._x+1",9000))
        await m("()=>{const c=creatures().find(c=>c.name==='Cora');hp(c.id,2,'dmg')}"); ok("   damage to Cora",await wait(A2,"()=>S.hp===8",9000))
        await M.reload(); await M.wait_for_timeout(2000); ok("table reloaded: same",[await m(mg),await m("()=>st.cur")],[["Sunday",["Friday"]],m1])
        # ending one game
        await M.click("[data-act=players]"); await M.click("[data-act=gEnd]"); await M.click("[data-act=gEnd]"); await M.wait_for_timeout(1500); ok("Sunday ended: Friday takes its place, everywhere",[await m(mg),await wait(D,"()=>D.game.n==='Friday'&&!(D.games||[]).length"),await m("()=>M().name")],[["Friday",[]],True,"Tower"]); ok("   Cora is told",await wait(A2,"()=>$('glTag').textContent.includes('Join')")); ok("   Aria isn't touched",[await a(tag),await a("()=>$('glState').textContent")],["🎲 Friday","Connected"]); await m("()=>{const c=creatures().find(c=>c.name==='Aria');hp(c.id,2,'dmg')}"); ok("   and still linked",await wait(A,"()=>S.hp===15",9000))
        await M.close(); await D.reload(); await D.wait_for_timeout(1800); ok("after a reload Sunday doesn't come back",await d(names),["Friday"])
        # one character changes game: it leaves the first one
        c2,D2=await dev("bob",1000,800); await D2.goto(B+"tools/combat-tracker/"); await D2.wait_for_timeout(1500); await D2.click("#pgD summary"); await D2.fill("#pgN","Bob's"); await D2.click("[data-pg=start]"); g3=await wait(D2,"()=>D.game&&D.game.code"); await a("async c=>{const d=await GameLink.find(c);await GameLink.ask(d,{cid:roster.cur,name:S.name})}",g3); ok("Aria joins Bob's game: she leaves Friday",[await a("()=>GameLink.mine().map(r=>r.n)"),await wait(D,"()=>!Object.keys(pg.mem).length",9000)],[["Bob's"],True])
        ok("errors",D.errs+A.errs+A2.errs+M.errs+D2.errs,[]); ok("refused",(await d("()=>window.__deny||[]"))+(await a("()=>window.__deny||[]")),[]); print(sum(R),"/",len(R)); await br.close()
    finally: sv.kill()
asyncio.run(main())
