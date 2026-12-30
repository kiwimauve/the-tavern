import asyncio
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/game-table/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,mob in (("tabL",1180,820,True),("tabP",820,1180,True),("phone",412,840,True),("comp",1300,850,False)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
            await pg.goto(U); await pg.wait_for_timeout(900); await ev("()=>libAdd('plain')"); await pg.wait_for_timeout(1000)
            box=lambda: ev("()=>{const r=cv.getBoundingClientRect(),b=dkBox();return b&&{l:b.l+r.left,r:b.r+r.left,t:b.t+r.top,b:b.b+r.top,top:r.top,H,W}}")
            S=lambda x,y: ev("([x,y])=>{const r=cv.getBoundingClientRect(),[a,b]=scr(x,y);return [a+r.left,b+r.top]}",[x,y])
            under="()=>{const o=EL(M(),'o').at(-1),b=dkBox(),[x,y]=scr(o.x+.5,o.y+.5);return x>b.l&&x<b.r&&y>b.t&&y<b.b||y>H||y<0}"
            async def drag(a,b):
                await pg.mouse.move(*a); await pg.mouse.down(); await pg.mouse.move((a[0]+b[0])/2,(a[1]+b[1])/2,steps=4); await pg.mouse.move(*b,steps=4); await pg.mouse.up(); await pg.wait_for_timeout(60)
            await pg.click("[data-act=tool][data-v=scene]"); await pg.click("[data-act=sM][data-v=obj]"); await pg.wait_for_timeout(80)
            await ev("()=>{const b=dkBox();cam.z*=1.6;cam.y=M().h*.35;cam.x=M().w*.3;paint()}")
            q=await box(); await pg.mouse.click((q['l']+q['r'])/2,q['t']-12); await pg.wait_for_timeout(120); ok("placed just above the panel: not hidden by its card",[await ev("()=>EL(M(),'o').length"),await ev(under)],[1,False]); await pg.screenshot(path=f"/tmp/dk1_{nm}.png")
            await pg.click("#card [data-act=dX]"); ok("removed",await ev("()=>EL(M(),'o').length"),0)
            c0=await ev("()=>[cam.x,cam.y]"); q=await box(); await drag((w/2,q['top']+q['H']*.4),(w/2-60,q['top']+q['H']*.4-90)); c1=await ev("()=>[cam.x,cam.y]"); ok("one finger moves the map, nothing is placed",[c1[0]>c0[0],c1[1]>c0[1],await ev("()=>EL(M(),'o').length")],[True,True,0])
            # an object that was under the panel: chosen, it comes out
            await ev("()=>{const b=dkBox(),[x,y]=cell((b.l+b.r)/2,(b.t+b.b)/2);EL(M(),'o').push({id:'u1',x:Math.floor(x),y:Math.floor(y),w:1,h:1,k:'chest',n:'Chest'});selE={t:'o',id:'u1'};drawUi()}"); ok("an object under the panel comes out once chosen",await ev(under),False)
            # drag the panel to the top
            g=await pg.locator("#dockGrip").bounding_box(); await drag((g['x']+30,g['y']+18),(g['x']+30+(40 if w>500 else 0),q['top']+30)); b=await box(); ok("the panel is dragged to the top",[b['t']-b['top']<60,await ev("()=>DK.top"),await ev("()=>EL(M(),'o').length")],[True,True,1]); await pg.screenshot(path=f"/tmp/dk2_{nm}.png")
            await ev("()=>{selE=null;drawUi()}"); b=await box(); ok("inside the screen with other contents",[b['l']>=0,b['r']<=w,b['b']-b['top']<=b['H'],b['t']-b['top']>=0],[True]*4)
            await pg.click("#dkF"); ok("hidden",[await pg.locator("#opt").is_visible(),await pg.locator("#dockGrip").is_visible()],[False,True]); await pg.screenshot(path=f"/tmp/dk3_{nm}.png")
            a=await S(await ev("()=>EL(M(),'o')[0].x+.5"),await ev("()=>EL(M(),'o')[0].y+.5")); await ev("()=>{const o=EL(M(),'o')[0];cam.x=(M().g.ox+o.x*M().g.s)-W/2/cam.z;cam.y=(M().g.oy+o.y*M().g.s)-H/2/cam.z;paint()}"); a=await S(await ev("()=>EL(M(),'o')[0].x+.5"),await ev("()=>EL(M(),'o')[0].y+.5")); await pg.mouse.click(*a); await pg.wait_for_timeout(80); ok("choosing something shows the panel again",[await pg.locator("#card").is_visible(),await ev("()=>dkFold")],[True,False])
            await pg.wait_for_timeout(500); await pg.reload(); await pg.wait_for_timeout(1000); ok("place kept after a reload",await ev("()=>DK.top"))
            await pg.click("[data-act=tool][data-v=scene]"); await pg.locator("#dockGrip").dblclick(position={"x":30,"y":18}); b=await box(); ok("double tap: back to the bottom",[await ev("()=>DK.top"),b['b']>b['top']+b['H']*.8],[False,True])
            ok("no error, no sideways scroll",[errs,await ev("()=>document.documentElement.scrollWidth<=innerWidth")],[[],True]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
