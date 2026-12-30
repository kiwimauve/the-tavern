import asyncio,time
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/game-table/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,mob in (("comp",1300,900,False),("phone",412,880,True)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
            await pg.goto(U); await pg.wait_for_timeout(900); await pg.click("[data-act=opts]"); await pg.click("#oLink"); await pg.click("[data-act=close]")
            await pg.click("#empty [data-act=lib]"); await pg.wait_for_timeout(900); ok("12 maps offered",await pg.locator(".lib button").count(),12); await pg.screenshot(path=f"/tmp/lb0_{nm}.png")
            keys=await ev("()=>Object.keys(LIB)")
            for i,k in enumerate(keys):
                if i: await ev("()=>libDlg()"); await pg.wait_for_timeout(120)
                await pg.click(f"[data-act=libAdd][data-v={k}]"); await pg.wait_for_timeout(700); await ev("()=>{addOwn({name:'Aria',kind:'pc',hp:20,max:20},1);addOwn({name:'Bob',kind:'pc',hp:20,max:20},1);sel=null;st.dv={aria:60};showLive();save();drawUi()}"); t0=time.time(); 
                q=await ev("()=>{const m=M();visK='';const t=performance.now();visNow(m);return [IMG[m.img].ok,Math.round(m.w/m.g.s*100)/100,m.env.w.length,m.fogOn,m.env.auto,Math.round(performance.now()-t),!!m.env&&JSON.stringify(m.tok[m.own[0].id])]}"); await pg.wait_for_timeout(300); print("   ",k,q); ok(k+": picture and grid",[q[0],q[1]==await ev("()=>LIB[M().lib].cols")],[True,True]); ok(k+": sight computed fast",q[5]<700)
                if k!='city' and q[3]: ok(k+": the way in shows, the rest doesn't",await ev("()=>{const m=M(),t=m.tok[m.own[0].id];return [fogAt(t.x+.5,t.y+.5),fogAt(m.w/m.g.s*.97,m.h/m.g.s*.03)]}"),[False,True])
                await ev("()=>{fit()}"); await ev("()=>setHere(true)"); await pg.wait_for_timeout(250); await pg.screenshot(path=f"/tmp/lp_{k}_{nm}.png"); await ev("()=>setHere(false)")
                if nm=="comp": await pg.wait_for_timeout(200); await pg.screenshot(path=f"/tmp/ld_{k}.png")
            # village: inside and roofs; doors open
            await ev("()=>openMap(st.maps.find(m=>m.alt).id)"); n=await ev("()=>scene().env.doors.length"); await ev("()=>{const d=M().env.d[0];doorGo(d)}"); await pg.wait_for_timeout(300); ok("the village has its doors",await ev("()=>M().env.d.length"),12)
            await pg.click("#mapBtn"); await pg.wait_for_timeout(200); await pg.screenshot(path=f"/tmp/lb1_{nm}.png"); await pg.click("[data-act=libAlt]"); await pg.wait_for_timeout(600); ok("the roofs, same tokens",await ev("()=>[M().lib,IMG[M().img].ok,Object.keys(M().tok).length]"),["village-roofs",True,2])
            ok("not queued for the account",await ev("()=>st.maps.filter(m=>m.lib).every(m=>!m.up&&!m.solo)")); await pg.wait_for_timeout(500); await pg.reload(); await pg.wait_for_timeout(1500); ok("kept after reload",await ev("()=>[st.maps.length,M().lib,!!IMG[M().img].ok,M().env.w.length]"),[12,"village-roofs",True,36]); ok("state small enough",await ev("()=>JSON.stringify(st).length<200000")); ok("no error",errs,[]); print(await ev("()=>JSON.stringify(st).length")); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
