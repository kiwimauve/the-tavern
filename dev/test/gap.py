import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); bad=0;n=0
        for nm,w,h,g in (("tablette couchee",1180,820,44),("tablette debout",820,1180,44),("tel",390,844,24),("ordi",1500,1000,18)):
            cx=await br.new_context(viewport={"width":w,"height":h},has_touch=nm!="ordi",is_mobile=nm!="ordi"); pg=await cx.new_page(); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
            await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500); L=[]
            for sel in ('[data-act="atk"]','[data-act="dmgRoll"]','[data-act="check"]','[data-act="skill"]','[data-act="saveRoll"]','#initRoll'):
                els=pg.locator(sel+":visible"); c=await els.count()
                for i in sorted({0,c//2,c-1}) if c else []:
                    b=els.nth(i); await b.scroll_into_view_if_needed(); await pg.evaluate("()=>{document.getElementById('toast').hidden=true}"); await pg.wait_for_timeout(60)
                    q=await b.bounding_box(); await (b.click() if nm=="ordi" else b.tap()); await pg.wait_for_timeout(350)
                    if await pg.locator('.modal:not([hidden])').count(): await pg.evaluate("()=>document.querySelectorAll('.modal').forEach(m=>m.hidden=true)"); continue
                    t=await pg.locator("#toast").bounding_box()
                    if not t: continue
                    d=max(q["y"]-t["y"]-t["height"],t["y"]-q["y"]-q["height"]); inside=t["x"]>=0 and t["y"]>=0 and t["x"]+t["width"]<=w and t["y"]+t["height"]<=h
                    L.append(round(d)); n+=1
                    if d<g-2 or not inside: bad+=1; print("  KO",sel,i,q,t)
                    if nm=="tablette couchee" and sel=='[data-act="atk"]' and i==0: await pg.screenshot(path="/tmp/gap.png")
            print(nm,await pg.evaluate("()=>document.documentElement.className"),"ecarts",L,errs); await cx.close()
        print(n,"jets, problemes:",bad); await br.close()
asyncio.run(main())
