import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,str(a)[:260],"" if a==b else ("expected",b),flush=True)
U="http://localhost:8765/tools/game-table/"
async def setup(cx,errs):
    pg=await cx.new_page(); pg.on("pageerror",lambda e:errs.append("table "+str(e)[:300])); await pg.goto(U); await pg.wait_for_timeout(1200)
    await pg.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await pg.wait_for_timeout(600)
    await pg.evaluate("()=>{TRK.addPc({name:'Aria',max:22,hp:22,ac:15});TRK.addPc({name:'Borin',max:30,hp:30,ac:18});pull();drawUi();save()}"); await pg.wait_for_timeout(600); return pg
async def pop(pg,sel="#trkBtn"):
    async with pg.expect_popup() as i: await pg.click(sel)
    w=await i.value; await w.wait_for_load_state(); await pg.wait_for_function("()=>twOn()",timeout=8000); await pg.wait_for_timeout(300); return w
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs=[]
        cx=await br.new_context(viewport={"width":1300,"height":800}); pg=await setup(cx,errs); ev=pg.evaluate; hp="n=>creatures().find(c=>c.name===n).hp"
        await pg.screenshot(path="/tmp/tw1.png")
        vis="()=>getComputedStyle($('trk')).visibility"; ok("no panel unless asked",await ev(vis),"hidden")
        await ev("()=>{hp(creatures().find(c=>c.name==='Borin').id,2,'dmg')}") # just before opening: not saved yet
        w=await pop(pg); w.on("pageerror",lambda e:errs.append("win "+str(e)[:300])); await pg.screenshot(path="/tmp/tw3.png")
        ok("frame gone, panel closed",[await pg.locator("#trk iframe").count(),await ev("()=>$('app').classList.contains('trkOn')"),await ev("()=>TRK===tw.TRK")],[0,False,True])
        ok("last change kept",[await ev(hp,"Borin"),await w.evaluate("()=>E().list.find(c=>c.name==='Borin').hp")],[28,28])
        ok("no home link in the window",await w.evaluate("()=>getComputedStyle($('tavernHome')).display"),"none")
        await w.evaluate("()=>TRK.hp(E().list.find(c=>c.name==='Aria').id,5,'dmg')"); await pg.wait_for_timeout(150); ok("window → table at once",await ev(hp,"Aria"),17)
        await ev("()=>{hp(creatures().find(c=>c.name==='Aria').id,4,'heal')}"); ok("table → window at once",await w.evaluate("()=>E().list.find(c=>c.name==='Aria').hp"),21)
        await ev("()=>{creatures().forEach((c,i)=>setC(c,{init:20-i}))}"); await ev("()=>nextTurn()"); await pg.wait_for_timeout(200); ok("next turn from the table",[await w.evaluate("()=>E().round"),await ev("()=>turnNow().r")],[1,1]); await w.screenshot(path="/tmp/tw4.png")
        ok("same after the 300 ms save",await ev("()=>{return new Promise(r=>setTimeout(()=>r(JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>k.startsWith('dnd-2024-dm-v1')))).encs),500)).then(e=>Object.values(e)[0].list.map(c=>c.hp))}"),[21,28])
        await w.reload(); await pg.wait_for_timeout(1800); ok("window reloaded: linked again",[await ev("()=>TRK===tw.TRK"),await ev(hp,"Aria")],[True,21]); await w.evaluate("()=>TRK.hp(E().list.find(c=>c.name==='Aria').id,1,'dmg')"); await pg.wait_for_timeout(150); ok("still live",await ev(hp,"Aria"),20)
        await pg.reload(); await pg.wait_for_timeout(2800); ok("table reloaded: finds the window",[await ev("()=>twOn()&&TRK===tw.TRK"),await pg.locator("#trk iframe").count()],[True,0]); await w.evaluate("()=>TRK.hp(E().list.find(c=>c.name==='Aria').id,1,'dmg')"); await pg.wait_for_timeout(150); ok("live",await ev(hp,"Aria"),19)
        n=len(cx.pages); await pg.click("#trkBtn"); await pg.wait_for_timeout(200); ok("Tracker button shows the window, no panel",[len(cx.pages)==n,await ev("()=>$('app').classList.contains('trkOn')")],[True,False])
        await w.evaluate("()=>{document.querySelector('[data-act=view],[data-v=social]')&&0;SOC.view('social')}"); await ev("()=>{sel=creatures()[0].id;ACT.trkTurn()}"); await pg.wait_for_timeout(200); ok("turn window opens there",await w.locator("#turnDlg").is_visible())
        await w.evaluate("()=>TRK.hp(E().list.find(c=>c.name==='Borin').id,8,'dmg')"); await w.close(run_before_unload=True); await pg.wait_for_timeout(1800); ok("closed: linked by the hidden frame",[w.is_closed(),await pg.locator("#trk iframe").count(),await ev("()=>!twOn()&&TRK===frame.contentWindow.TRK"),await ev(hp,"Borin")],[True,1,True,20])
        ok("frame never shown",await ev(vis),"hidden")
        async with pg.expect_popup() as i: await ev("()=>{sel=creatures()[0].id;ACT.trkTurn()}")
        w=await i.value; await pg.wait_for_function("()=>twOn()&&!twPend"); await pg.wait_for_timeout(300); ok("Attacks with the window closed: it opens there",[await w.locator("#turnDlg").is_visible(),await ev(vis)],[True,"hidden"]); await w.close(run_before_unload=True); await pg.wait_for_timeout(1500)
        await ev("()=>{const f=TRK.act;window._f=f;TRK.act=(...x)=>x[0]==='next'?true:f.apply(TRK,x)}"); r0=await ev("()=>trk.cur")
        async with pg.expect_popup() as i: await pg.click("[data-act=next]")
        w=await i.value; await pg.wait_for_function("()=>twOn()&&!twPend"); await pg.wait_for_timeout(300); ok("Next with a question: asked in the window, turn moves once",[await ev("()=>trk.cur")!=r0,await ev(vis)],[True,"hidden"]); await w.close(run_before_unload=True); await pg.wait_for_timeout(1500)
        async with pg.expect_popup() as i: await ev("()=>twDo(()=>TRK.saves([]))")
        w=await i.value; await pg.wait_for_function("()=>twOn()&&!twPend"); await pg.wait_for_timeout(300); ok("saves too",await w.locator("#svDlg").is_visible()); await w.close(run_before_unload=True); await pg.wait_for_timeout(1500)
        # Embed
        n=len(cx.pages); await pg.click("#trkInBtn"); await pg.wait_for_timeout(300); ok("Embed: panel beside the map",[await pg.locator("#trk iframe").is_visible(),await ev("()=>$('trkInBtn').getAttribute('aria-pressed')"),len(cx.pages)==n],[True,"true",True]); await pg.screenshot(path="/tmp/em1.png")
        await ev("()=>{sel=creatures()[0].id;ACT.trkTurn()}"); await pg.wait_for_timeout(400); ok("Attacks: in the panel, no window",[await pg.frame_locator("#trk iframe").locator("#turnDlg").is_visible(),len(cx.pages)==n],[True,True]); await ev("()=>TRK.close()")
        w=await pop(pg); ok("Tracker: window takes over, panel closed",[await ev(vis),await pg.locator("#trk iframe").count()],["hidden",0])
        await w.evaluate("()=>TRK.hp(E().list.find(c=>c.name==='Borin').id,1,'dmg')"); await pg.click("#trkInBtn"); await pg.wait_for_timeout(1800); ok("Embed with the window open: back in the panel, nothing lost",[w.is_closed(),await pg.locator("#trk iframe").is_visible(),await ev(hp,"Borin"),await ev("()=>TRK===frame.contentWindow.TRK")],[True,True,19,True])
        await ev("()=>{hp(creatures().find(c=>c.name==='Borin').id,1,'heal')}"); w=await pop(pg,"#trkWin2"); ok("Own window from the panel",[await ev(vis),await ev(hp,"Borin")],["hidden",20]); await w.close(run_before_unload=True); await pg.wait_for_timeout(1500); ok("window closed: panel does not come back alone",await ev(vis),"hidden")
        await pg.click("#trkInBtn"); await pg.click("#trk .th [data-act=trkShut]"); ok("Back to the map",[await ev(vis),await ev("()=>$('trkInBtn').getAttribute('aria-pressed')")],["hidden","false"]); await pg.click("#trkInBtn"); await pg.click("#trkInBtn"); ok("Embed again hides it",await ev(vis),"hidden")
        w=await pop(pg); await w.evaluate("()=>TRK.hp(E().list.find(c=>c.name==='Borin').id,3,'dmg')"); await w.close(run_before_unload=True); await pg.wait_for_timeout(1800); ok("window closed by hand: nothing lost",[await pg.locator("#trk iframe").count(),await ev(hp,"Borin")],[1,17])
        w=await pop(pg); await pg.click("[data-act=opts]"); await pg.click("#oLink"); await pg.wait_for_timeout(300); ok("link off",[await ev("()=>TRK"),await pg.locator("#trkBtn").is_visible(),w.is_closed()],[None,False,False]); await pg.wait_for_timeout(1200); ok("stays off",await ev("()=>TRK"),None); await pg.click("#oLink"); await pg.wait_for_timeout(500); ok("link on: the window again",await ev("()=>TRK===tw.TRK&&!frame"))
        await w.close(); await pg.close(); w2=None
        pg=await cx.new_page(); await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(700); ok("tracker alone: as before",await pg.evaluate("()=>[!document.documentElement.classList.contains('embed'),E().list.length]"),[True,2]); await cx.close()
        # browser blocks the window
        cx=await br.new_context(viewport={"width":820,"height":1180},is_mobile=True,has_touch=True,color_scheme="dark"); pg=await setup(cx,errs); await pg.evaluate("()=>{window._o=window.open;window.open=()=>null}"); await pg.click("#trkBtn"); await pg.wait_for_timeout(400); ok("blocked: says so, with a button",await pg.locator("#toast [data-act=trkWin]").count(),1); ok("tracker still there",await pg.evaluate("()=>!!frame&&!!TRK")); await pg.evaluate("()=>{window.open=window._o}")
        w=await pop(pg,"#toast [data-act=trkWin]"); await pg.screenshot(path="/tmp/tw5.png"); ok("bar fits on a tablet",await pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth&&document.querySelector('.bar').scrollWidth<=innerWidth"))
        # the window is another tab, hidden
        for x in (w,): await x.evaluate("()=>Object.defineProperty(document,'hidden',{get:()=>true})")
        await pg.evaluate("()=>{hp(creatures()[0].id,3,'dmg')}"); await pg.wait_for_timeout(30); ok("hidden tab: saved and told at once",await pg.evaluate("()=>[creatures()[0].hp,Object.values(JSON.parse(localStorage.getItem('dnd-2024-dm-v1')).encs)[0].list.find(c=>c.id===creatures()[0].id).hp]"),[creat:=await pg.evaluate("()=>creatures()[0].hp")]*2); await cx.close()
        cx=await br.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True); pg=await setup(cx,errs); w=await pop(pg); ok("phone: bar fits",await pg.evaluate("()=>document.querySelector('.bar').scrollWidth<=innerWidth")); await pg.screenshot(path="/tmp/em2.png"); ok("phone: another tab, no panel",await pg.evaluate("()=>getComputedStyle($('trk')).visibility"),"hidden"); await pg.screenshot(path="/tmp/tw6.png"); await cx.close(); await br.close()
        # two screens
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--screen-info={0,0 1600x900}{1600,0 1280x720}"]); cx=await br.new_context(no_viewport=True); cd=await br.new_browser_cdp_session(); T=await cd.send("Target.getTargets"); pg=await setup(cx,errs); T=[t for t in (await cd.send("Target.getTargets"))["targetInfos"] if "game-table" in t["url"]]; await cd.send("Browser.grantPermissions",{"permissions":["windowManagement"],"origin":"http://localhost:8765","browserContextId":T[0]["browserContextId"]}); ext=await pg.evaluate("()=>[screen.isExtended,'getScreenDetails' in window]"); print("screens",ext)
        w=await pop(pg); await pg.wait_for_timeout(500); b=await w.evaluate("()=>[screenX,screenY,outerWidth,outerHeight]"); print("window at",b,await pg.locator("#toast").inner_text()); ok("on the other screen",b[0]>=1600)
        await w.evaluate("()=>resizeTo(700,600)"); await w.wait_for_timeout(400); await w.evaluate("()=>moveTo(1700,50)"); await w.wait_for_timeout(1300); b0=await w.evaluate("()=>[screenX,screenY,outerWidth]"); print("moved to",b0); await w.close(run_before_unload=True); await pg.wait_for_timeout(1500); w=await pop(pg); await pg.wait_for_timeout(400); b=await w.evaluate("()=>[screenX,screenY,outerWidth]"); print(b,await pg.evaluate("()=>localStorage.getItem('gt-trkWin')")); ok("same place next time",[b0[0]>1650 and abs(b[0]-b0[0])<30,abs(b[2]-700)<60],[True,True])
        await w.close(run_before_unload=True); await pg.wait_for_timeout(1200)
        async with pg.expect_popup() as i: await pg.evaluate("()=>ACT.pOpen()")
        v=await i.value; await v.wait_for_load_state(); await v.evaluate("()=>moveTo(1650,40)"); await pg.wait_for_timeout(1500); print("players at",await pg.evaluate("()=>twPv()"))
        w=await pop(pg); await pg.wait_for_timeout(400); b=await w.evaluate("()=>[screenX,screenY,outerWidth]"); ok("players' view on the other screen: the tracker stays off it",b[0]+b[2]<=1610); await w.close(run_before_unload=True); await pg.reload(); await pg.wait_for_timeout(2500); await v.reload(); await pg.wait_for_timeout(1500); w=await pop(pg); await pg.wait_for_timeout(400); b=await w.evaluate("()=>[screenX,screenY,outerWidth]"); ok("same after a reload",[await pg.evaluate("()=>pWin===true"),b[0]+b[2]<=1610],[True,True])
        ok("errors",errs,[]); print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
