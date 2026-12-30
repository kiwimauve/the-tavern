import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,str(a)[:300],"" if a==b else ("expected",b))
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        cx=await br.new_context(viewport={"width":820,"height":1180},is_mobile=True,has_touch=True,color_scheme="dark"); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
        await pg.goto("http://localhost:8765/tools/game-table/"); await pg.wait_for_timeout(1000)
        await ev("()=>{const c=document.createElement('canvas');c.width=c.height=300;const x=c.getContext('2d');x.fillStyle='#2f6';x.fillRect(0,0,300,300);localStorage.setItem('dnd-2024-roster-v1',JSON.stringify({cur:'a',list:{a:{name:'Aria'}}}));localStorage.setItem('dnd-2024-sheet-v2:a',JSON.stringify({name:'Aria',hp:17,hpMax:22,portrait:c.toDataURL('image/jpeg')}))}")
        await pg.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await pg.wait_for_timeout(500)
        await pg.click("[data-act=add]"); await pg.click("[data-act=addSheet]"); await pg.wait_for_timeout(500); ok("character from the sheet",await ev("()=>{const c=creatures()[0];return [c.name,c.hp,c.max,c.kind,picOf(c),!!small['s:aria']]}"),["Aria",17,22,"pc","s:aria",True])
        T="""([type,id,x,y])=>cv.dispatchEvent(new PointerEvent(type,{pointerId:id,pointerType:'touch',clientX:x,clientY:y,bubbles:true,button:0}))"""
        await ev("()=>{cv.setPointerCapture=()=>{}}"); z0=await ev("()=>cam.z")
        for a in (("pointerdown",1,300,500),("pointerdown",2,400,500),("pointermove",1,200,500),("pointermove",2,500,500),("pointerup",1,200,500),("pointerup",2,500,500)): await ev(T,list(a))
        ok("pinch zooms ×3",await ev("()=>Math.round(cam.z*100)/100")/z0>2.8); ok("and moves nothing",await ev("()=>UND.length"),1)
        q=await ev("()=>{focusOn(creatures()[0].id,true);const c=creatures()[0],t=M().tok[c.id],r=cv.getBoundingClientRect(),[x,y]=scr(t.x+.5,t.y+.5);return [x+r.left,y+r.top,t.x]}")
        await ev(T,["pointerdown",1,q[0],q[1]]); await ev(T,["pointermove",1,q[0]+200,q[1]]); mid=await ev("()=>M().tok[creatures()[0].id].x"); await ev(T,["pointerdown",2,50,900]); ok("second finger cancels the drag",[mid>q[2],await ev("()=>M().tok[creatures()[0].id].x")],[True,q[2]]); await ev(T,["pointerup",1,0,0]); await ev(T,["pointerup",2,0,0])
        await ev("()=>{sel=creatures()[0].id;drawUi()}"); await pg.wait_for_timeout(200); await pg.screenshot(path="/tmp/tb1.png")
        await pg.click("[data-act=more]"); await pg.click("#dlg [data-act=pic]"); await pg.set_input_files(".tpM input[type=file]","/home/claude/test/assets/cave 24x16.png"); await pg.wait_for_timeout(400); ok("own picture",await ev("()=>picOf(creatures()[0])"),"p:aria")
        
        async with pg.expect_popup() as pi: await pg.click("[data-act=trk]")
        w=await pi.value; await pg.wait_for_function("()=>twOn()"); await pg.wait_for_timeout(300); await pg.screenshot(path="/tmp/tb2.png"); ok("tracker never over the map on a tablet",await pg.evaluate("()=>getComputedStyle($('trk')).visibility"),"hidden"); ok("no dock in its tab",await w.evaluate("()=>{const d=document.getElementById('tavernDock');return !d||getComputedStyle(d).display}"),"none"); await w.close(run_before_unload=True); await pg.wait_for_timeout(1500)
        await pg.click("[data-act=maps]"); await pg.wait_for_timeout(400); await pg.screenshot(path="/tmp/tb3.png")
        ok("errors",errs,[]); await cx.close()
        pg=await br.new_page(viewport={"width":1200,"height":1500}); await pg.goto("http://localhost:8765/"); await pg.wait_for_timeout(900); await pg.locator("#tools").scroll_into_view_if_needed(); await pg.screenshot(path="/tmp/home.png",full_page=True)
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
