import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else (a,"expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h in (("computer",1400,950),("tablet",820,1100),("phone",390,844)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=w<900,has_touch=w<900); pg=await cx.new_page(); E=[]; pg.on("pageerror",lambda e:E.append(str(e)[:300])); pg.on("console",lambda m:m.type=="error" and "Failed to load" not in m.text and E.append(m.text[:300])); ev=pg.evaluate; W=pg.wait_for_timeout
            await pg.goto("http://localhost:8765/tools/character-sheet/"); await W(2300); lab=lambda:pg.inner_text("#thOpen"); up=lambda s:pg.is_visible(s)
            async def go(): 
                await ev("()=>{document.getElementById('toast').hidden=true}"); await pg.click("#thOpen"); await W(250)
            ok("no fight: the button is there",[await up("#thOpen"),await lab()],[True,"Open the turn helper"]); await pg.locator("#thOpen").scroll_into_view_if_needed(); await pg.screenshot(path=f"/tmp/ro_{nm}.png")
            await go(); ok("opens on turn 1, without rolling initiative",[await up("#turnPanel"),await up("#thOpen"),await ev("()=>log.length")],[True,False,0])
            await ev("()=>ACT.turnMove?0:0"); await pg.click("#turnPanel [data-act=turnMove] >> visible=true >> nth=0"); mv=await ev("()=>document.querySelector('#turnPanel').innerText.match(/(\\d+) \\/ \\d+ ft/)[1]"); await pg.click("[data-act=turnHide]"); await W(200); ok("closed with the cross: both buttons bring it back",[await up("#turnPanel"),await lab(),await pg.inner_text("#turnBtn")],[False,"Show the turn helper (turn 1)","Show turn 1"])
            await go(); ok("   same turn, same movement left",[await up("#turnPanel"),await ev("()=>document.querySelector('#turnPanel').innerText.match(/(\\d+) \\/ \\d+ ft/)[1]")],[True,mv])
            await pg.click("[data-act=turnEnd]"); await W(200); ok("between two turns",await lab(),"▶ Start turn 2"); await go(); ok("   opens turn 2",await ev("()=>document.querySelector('#turnTitle').textContent.includes('2')")); await pg.click("#turnPanel [data-act=turnMove] >> visible=true >> nth=0"); mv=await ev("()=>document.querySelector('#turnPanel').innerText.match(/(\\d+) \\/ \\d+ ft/)[1]")
            await pg.click("[data-act=turnEndFight]"); await W(200); ok("End fight by mistake",[await up("#turnPanel"),await lab()],[False,"Reopen the turn helper"]); await go(); ok("   asks which fight",await up("#askDlg")); await pg.click('#askDlg [data-v="last"]'); await W(250); ok("   back to turn 2, same movement left",[await up("#turnPanel"),await ev("()=>document.querySelector('#turnTitle').textContent.includes('2')"),await ev("()=>document.querySelector('#turnPanel').innerText.match(/(\\d+) \\/ \\d+ ft/)[1]")],[True,True,mv])
            await pg.click("[data-act=turnEndFight]"); await go(); await pg.click('#askDlg [data-v="new"]'); await W(250); ok("   or a new fight at turn 1",await ev("()=>document.querySelector('#turnTitle').textContent.includes('1')")); await pg.click("[data-act=turnEndFight]")
            # joue sans le turn helper, puis change d'avis
            await ev("()=>{document.getElementById('toast').hidden=true}"); await pg.click("#initRoll"); await W(1500); await pg.click("#initDlg .col [data-act=initNo]"); await W(200); ok("played without it: still offered",[await up("#turnPanel"),await lab()],[False,"Open the turn helper"]); await go(); ok("   opens",[await up("#askDlg"),await up("#turnPanel")],[False,True]); await pg.click("[data-act=turnEndFight]")
            await ev("()=>{ACT.turnMode('never');refresh()}"); await go(); 
            if await up("#askDlg"): await pg.click('#askDlg [data-v="new"]'); await W(200)
            ok("set to Never: the button still opens it",await up("#turnPanel")); await pg.click("[data-act=turnEndFight]"); await pg.reload(); await W(2200); ok("after a reload",[await up("#turnPanel"),await lab()],[False,"Open the turn helper"])
            ok("no sideways scroll",await ev("()=>document.documentElement.scrollWidth<=innerWidth")); ok("errors",E,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
