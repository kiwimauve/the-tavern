import os
import asyncio,shutil
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/game-table/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
def near(a,b): return [round(x-y) if abs(x-y)>1 else 0 for x,y in zip(a[:3],b)]
async def main():
    for a,b in (("village_1","My village"),("grotte_none","Some cave"),("foret_2","Forest 32x21"),("plaine_1","Plain")): (os.makedirs("/tmp/gi",exist_ok=True),shutil.copy(f"/home/claude/test/assets/{a}.jpg",f"/tmp/gi/{b}.jpg"))
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,mob in (("tab",1180,820,True),("phone",412,840,True)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
            await pg.goto(U); await pg.wait_for_timeout(1000)
            G=lambda: ev("()=>{const g=M().g;return [Math.round(g.s*10)/10,Math.floor(g.ox),Math.floor(g.oy),g.show]}")
            async def imp(n):
                if await ev("()=>!!M()"): await ev("()=>mapsDlg()")
                await pg.locator("[data-file=new]").last.set_input_files(f"/tmp/gi/{n}.jpg")
                for _ in range(80):
                    await pg.wait_for_timeout(100)
                    t=await pg.inner_text("#toast")
                    if t and "Looking" not in t and await ev("n=>M()&&M().name===n",n): break
                return t
            t=await imp("My village"); ok("grid of the picture found on import",[near(await G(),[67.3,21.4,40.2]),(await G())[3],"already has a grid" in t],[[0,0,0],False,True])
            t=await imp("Forest 32x21"); ok("a name with squares: the real offset is found too",near(await G(),[43.8,12,5]),[0,0,0])
            t=await imp("Some cave"); ok("no grid in the picture: the Grid tool opens",[await ev("()=>tool"),"Line the grid up" in t],["grid",True]); await pg.click("[data-act=gFind]"); await pg.wait_for_timeout(4500); ok("said plainly","No clear grid" in await pg.inner_text("#toast"))
            await imp("Plain"); await pg.click("[data-act=tool][data-v=grid]"); await ev("()=>{gridCols(20)}"); await pg.click("[data-act=gFind]"); await pg.wait_for_timeout(4500); ok("button: matched",near(await G(),[67.3,21.4,40.2]),[0,0,0]); await pg.screenshot(path=f"/tmp/gm1_{nm}.png"); await pg.click("#toast [data-act=gBack]"); ok("undo",(await G())[0],105)
            # a rough box over 3 squares is snapped to the lines
            await pg.click("[data-act=gBox][data-v='3']"); a=await ev("()=>{const r=cv.getBoundingClientRect(),f=(x,y)=>[(x-cam.x)*cam.z+r.left,(y-cam.y)*cam.z+r.top];return [f(21.4+67.3*8+5,40.2+67.3*6-4),f(21.4+67.3*11-4,40.2+67.3*9+5)]}"); await pg.mouse.move(*a[0]); await pg.mouse.down(); await pg.mouse.move(*a[1],steps=5); await pg.mouse.up(); await pg.wait_for_timeout(3500); ok("a rough box is snapped to the lines",near(await G(),[67.3,21.4,40.2]),[0,0,0])
            await pg.click("#gFineD summary"); g=await ev("()=>M().g.ox"); await pg.click("[data-act=gNudge][data-v='1,0']"); ok("fine tuning",[await ev("()=>M().g.ox")>g,await pg.locator("#gFineD").get_attribute("open") is not None],[True,True]); await pg.screenshot(path=f"/tmp/gm2_{nm}.png"); ok("no error",errs,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
