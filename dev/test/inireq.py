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
        await d("()=>{addMonster('Goblin Warrior',1);TRK.addPc({name:'Borin',max:40,ac:18});render();save()}"); ok("nobody linked: no button",await D.locator("#askIniBtn").is_visible(),False)
        await D.click("#pgD summary"); await D.fill("#pgN","Friday"); await D.click("[data-pg=start]"); code=await wait(D,"()=>D.game&&D.game.code")
        ca,A=await dev("aria",390,844,True); a=A.evaluate; await A.goto(B+"tools/character-sheet/?join="+code); await A.wait_for_timeout(1500); await a(MK); await A.wait_for_timeout(500); await a("()=>ACT.glShow()"); await A.click("[data-act=glJoin]"); await D.click("#toast [data-pg=ok]"); ok("linked: the button is there",await wait(D,"()=>!!"+C+".efl&&!$('askIniBtn').hidden"))
        ini="()=>"+C+".init"; vis="()=>!!$('iniAsk')&&!$('iniAsk').hidden" 
        # an old roll must not answer a new question
        await a("()=>{ACT.init();ACT.initNo&&ACT.initNo()}"); await wait(D,"()=>"+C+".init!=null"); await D.click("#askIniBtn"); await D.wait_for_timeout(100); ok("asked: the old result is cleared, chip on the card",[await d(ini),await D.locator(".chip.iq").count(),"Borin" in await D.locator("#toast").inner_text()],[None,1,True]); await D.screenshot(path="/tmp/iq1.png")
        ok("window on the player's sheet",await wait(A,"()=>!!document.getElementById('iniAsk')&&!document.getElementById('iniAsk').hidden")); await A.wait_for_timeout(300); await A.screenshot(path="/tmp/iq2.png"); ok("the tracker knows it arrived",await wait(D,"()=>/asked to roll/.test(document.querySelector('.chip.iq').innerText)")); await D.wait_for_timeout(700); ok("still empty",await d(ini),None)
        await A.click("[data-act=iniAskGo]"); ok("the roll arrives",await wait(D,"()=>"+C+".init!=null&&!"+C+".iq")); ok("   the same as on the sheet",await A.evaluate("()=>document.getElementById('initDlgV').textContent"),str(await d(ini))); ok("   window closed, chip gone",[await A.locator("#iniAsk").is_visible(),await D.locator(".chip.iq").count()],[False,0]); await a("()=>{ACT.initNo();refresh();save()}")
        # closed without rolling, then the usual button; sheet reloaded in between
        await D.click("#askIniBtn"); await wait(A,"()=>!document.getElementById('iniAsk').hidden"); await A.click("[data-act=iniAskNo]"); await A.wait_for_timeout(1200); await A.reload(); await A.wait_for_timeout(2500); ok("not asked twice after a reload",await A.locator("#iniAsk").count(),0); await a("()=>{ACT.init();ACT.initNo();refresh();save()}"); ok("the Initiative button answers too",await wait(D,"()=>"+C+".init!=null&&!"+C+".iq"))
        # during the fight: only the missing ones, and the turn stays
        await d("()=>{E().list.forEach(c=>c.init=c.name==='Aria'?null:c.name==='Borin'?-20:-10);$('popOn').checked=false;D.popup=false;ACT.next();ACT.next();render();save()}"); cur=await d("()=>order()[E().turn].name"); await D.click("#askIniBtn"); await wait(A,"()=>!!document.getElementById('iniAsk')&&!document.getElementById('iniAsk').hidden"); await A.click("[data-act=iniAskGo]"); ok("late result: first in the order, the turn does not move",[await wait(D,"()=>"+C+".init!=null"),await d("()=>order()[0].name"),await d("()=>order()[E().turn].name")],[True,"Aria",cur]); await a("()=>{ACT.initNo();refresh();save()}"); await D.click("#askIniBtn"); ok("everyone has one: says so","already has" in await D.locator("#toast").inner_text()); await d("()=>{ACT.endCombat();render();save()}")
        # the DM types it
        await D.click("#askIniBtn"); i=D.locator('.cb',has=D.locator('input[value="Aria"]')).locator("[data-cf=init]"); await i.fill("7"); await i.press("Tab"); await D.wait_for_timeout(300); ok("typed by the DM: request over",await d("()=>["+C+".init,"+C+".iq||0]"),[7,0]); await A.wait_for_timeout(900); await a("()=>{const w=document.getElementById('iniAsk');if(w)w.hidden=true}")
        # Game Table open; the player is on the map
        M=await cd.new_page(); m=M.evaluate; M.errs=[]; M.on("pageerror",lambda e:M.errs.append(str(e)[:300])); await M.goto(B+"tools/game-table/"); await M.wait_for_timeout(1500); await M.keyboard.press("Escape"); await M.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await M.wait_for_timeout(1500); await M.click("[data-act=placeAll]"); ok("the table has the link",await wait(D,"()=>!pg.up"))
        await A.goto(B+"tools/game-table/"); await A.wait_for_timeout(1000)
        if not await a("()=>!!RM"): await a("()=>{const r=GL.mine()[0];if(r)rmEnter(r)}")
        ok("player on the map, sheet hidden",[await wait(A,"()=>!!RM&&!!pS",9000),await a("()=>$('app').classList.contains('trkOn')")],[True,False]); await A.wait_for_timeout(1500)
        await M.click("#trkInBtn"); await M.frame_locator("#trk iframe").locator("#askIniBtn").click(); ok("the sheet opens over the map with the question",await wait(A,"()=>$('app').classList.contains('trkOn')",8000)); await A.wait_for_timeout(400); await A.screenshot(path="/tmp/iq3.png"); await A.frame_locator("#trk iframe").locator("[data-act=iniAskGo]").click(); ok("the roll is in the turn order",await wait(M,"()=>{const c=creatures().find(c=>c.name==='Aria');return c.init!=null&&!c.iq}",8000))
        ok("other tracker page too",await wait(D,"()=>"+C+".init!=null")); await D.set_viewport_size({"width":390,"height":844}); await D.wait_for_timeout(200); ok("phone: fits",await d("()=>document.documentElement.scrollWidth<=innerWidth")); await D.locator("#askIniBtn").scroll_into_view_if_needed(); await D.screenshot(path="/tmp/iq4.png")
        ok("errors",D.errs+A.errs+M.errs,[]); ok("refused",(await d("()=>window.__deny||[]"))+(await a("()=>window.__deny||[]")),[]); print(sum(R),"/",len(R)); await br.close()
    finally: sv.kill()
asyncio.run(main())
