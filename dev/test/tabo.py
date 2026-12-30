import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
POS="()=>Object.fromEntries([...document.querySelectorAll('#tab-play .panel')].filter(p=>p.offsetHeight&&p.querySelector('h2')).map(p=>[p.querySelector('h2').textContent.trim(),[Math.round(p.getBoundingClientRect().left),Math.round(p.getBoundingClientRect().top+scrollY)]]))"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,tab in (("tablet upright",820,1180,1),("tablet lying",1180,820,1),("small tablet",768,1024,1),("phone",390,844,0)):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=True,has_touch=True); pg=await cx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:200])); await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(1400); P=await pg.evaluate(POS); F=["Combat","Attacks","Active effects","Class resources"]
            if tab:
                ok(nm+": scores and skills on the first row",P["Ability scores"][1]==P["Skills"][1]==min(v[1] for v in P.values())); ok(nm+": all combat below them in each column",[k for k in F if any(P[s][0]==P[k][0] and P[s][1]>P[k][1] for s in ("Ability scores","Skills","Tools and other checks"))],[]); ok(nm+": saves and skills seen without scrolling much",P["Skills"][1]<h*.5)
                await pg.evaluate("()=>ACT.initYes&&(ACT.init(),ACT.initYes())"); await pg.wait_for_timeout(500); Q=await pg.evaluate(POS); ok(nm+": in a fight too",Q["Skills"][1]<Q["Attacks"][1])
            else: ok("phone: combat still first",P["Combat"][1]<P["Ability scores"][1])
            ok(nm+": no sideways scroll, no error",[await pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth"),errs],[True,[]]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
