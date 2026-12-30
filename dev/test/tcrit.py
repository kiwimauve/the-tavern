import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"expected",b))
        for nm,w,h in (("phone",390,844),("tablet",820,1180),("computer",1400,950)):
            cx=await br.new_context(viewport={"width":w,"height":h}); pg=await cx.new_page(); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:300])); ev=pg.evaluate
            await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(1200); C=pg.locator("#critPanel"); print(nm)
            await ev("()=>{addMonster('Winter Wolf',1);E().list[0].init=9;render()}")
            ok("closed, book rule by default",[await ev("()=>document.getElementById('critPanel').open"),(await C.locator("summary").inner_text()).split("Critical Hits")[1].strip()],[False,"roll the dice twice"])
            atk="()=>{Math.random=()=>.99;ACT.atk(E().list[0].id+'|0');const l=log[0];return [l.r.dmg.sum,l.r.dmg.parts[0].det,l.r.dmg.dbl,/CRITICAL HIT, [^·]*/.exec(l.det)[0].trim(),document.querySelector('#toast .rtag.crit').innerText]}"
            rdc="()=>{ACT.rdc('Bite|2d6 + 4|Piercing');return [log[0].total,log[0].det]}"; hit="()=>{ACT.rd('Bite|2d6 + 4|Piercing');return log[0].total}"
            ok("twice: attack",await ev(atk),[28,"4d6 [6, 6, 6, 6] +4",False,"CRITICAL HIT, dice rolled twice","Critical: dice rolled twice"]); ok("twice: crit button",await ev(rdc),[28,"4d6 [6, 6, 6, 6] +4 Piercing"])
            await C.locator("summary").click(); await C.locator('input[value="double"]').check(); await pg.wait_for_timeout(100)
            ok("double: attack",await ev(atk),[28,"2d6 [6, 6] ×2 +4",True,"CRITICAL HIT, dice result doubled","Critical: dice result doubled"]); ok("double: crit button",await ev(rdc),[28,"2d6 [6, 6] ×2 +4 Piercing"]); ok("double: normal hit unchanged",await ev(hit),16)
            await ev("()=>{document.getElementById('toast').hidden=true;document.getElementById('critPanel').scrollIntoView({block:'center'})}"); await pg.screenshot(path=f"/tmp/tc_{nm}.png")
            await pg.wait_for_timeout(500); await pg.reload(); await pg.wait_for_timeout(1200); ok("kept after reload",[await ev("()=>D.critDbl"),await ev("()=>document.getElementById('critNow').textContent")],[True,"roll once, double the result"])
            ok("fits",await ev("()=>document.documentElement.scrollWidth<=innerWidth"),True); ok("no error",errs,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
