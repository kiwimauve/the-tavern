import asyncio
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/game-table/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,mob in (("phone",412,840,True),("tab",1180,820,True)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:400]))
            await pg.goto(U); await pg.wait_for_timeout(1800)
            ft=[f for f in pg.frames if "combat-tracker" in f.url][0]
            await ft.evaluate("()=>{D.roster=[{id:'r1',name:'Mektor',ac:18,max:24,initB:1},{id:'r2',name:'Aria',ac:14,max:20,initB:2}];ACT.partyAll();addMonster('Ogre',1);const a=D.cur;const e=blankEnc('Ambush');D.encs[e.id]=e;D.cur=e.id;ACT.partyAll();addMonster('Lich',1);D.cur=a;render();save();window.encB=e.id;window.encA=a}"); await pg.wait_for_timeout(300)
            await ev("()=>libAdd('cave')"); await pg.wait_for_timeout(900); await ev("()=>{creatures().filter(c=>c.kind==='pc').forEach(c=>place(c,...pcSpot()));const o=creatures().find(c=>c.name==='Ogre');place(o,8,22);M().tok[o.id].h=false;save();drawUi()}"); await pg.wait_for_timeout(300)
            v=await cx.new_page(); verr=[]; v.on("pageerror",lambda e:verr.append(str(e)[:300])); await v.goto(U+"?view=players"); await v.wait_for_timeout(2500)
            see=lambda: v.evaluate("()=>pS&&[pS.map.lib||pS.map.id,pS.tokens.map(t=>t.name||t.id).length]"); s0=await see(); ok("players on the cave",s0[0],"cave")
            f0=await v.evaluate("()=>{fogScan();let n=0;for(let i=3;i<fogBits.length;i+=4)if(fogBits[i]>120)n++;return n}"); dump=await v.evaluate("()=>JSON.stringify(pS)")
            # the DM opens and prepares another map with another encounter
            await pg.click("#mapBtn"); await pg.click("#dlgP [data-act=lib]"); await pg.wait_for_timeout(300); await pg.click("[data-act=libAdd][data-v=castle]"); await pg.wait_for_timeout(900)
            ok("the DM is told",[await pg.locator("#prep").is_visible(),"Cave" in await pg.inner_text("#prep")],[True,True]); await pg.select_option("#encPick",label="Ambush (3)"); await pg.wait_for_timeout(150)
            await ev("()=>{const l=creatures().find(c=>c.name==='Lich');place(l,18,10);creatures().filter(c=>c.kind==='pc').forEach(c=>place(c,...pcSpot()));EL(M(),'n').push({id:'n1',x:18,y:12,l:'1',txt:'Secret plan'});M().fogOn=true;fogAll(true);save();drawUi()}"); await pg.wait_for_timeout(600)
            print("   fog",f0,await v.evaluate("()=>{fogScan();let n=0;for(let i=3;i<fogBits.length;i+=4)if(fogBits[i]>120)n++;return [n,fogC.width*fogC.height,pFog===pS.map.id]}"),await ev("()=>inLive(()=>{let n=0;for(let i=3;i<fogBits.length;i+=4)if(fogBits[i]>120)n++;return n})")); ok("the players see nothing of it",[await v.evaluate("()=>JSON.stringify(pS)")==dump,await v.evaluate("()=>{fogScan();let n=0;for(let i=3;i<fogBits.length;i+=4)if(fogBits[i]>120)n++;return n}")==f0],[True,True]); await pg.screenshot(path=f"/tmp/pr1_{nm}.png")
            # the live fight goes on, from the tracker of the live encounter
            await ft.evaluate("()=>{const c=D.encs[encA].list.find(c=>c.name==='Mektor');TRK.set(c.id,{hp:7})}"); await pg.wait_for_timeout(300); ok("Hit Points of the live fight still follow",await v.evaluate("()=>pS.tokens.some(t=>t.hpv&&t.hpv[0]===7)")); ok("the castle keeps its own",await ev("()=>creatures().find(c=>c.name==='Mektor').hp"),24)
            # players' view on this device
            await ev("()=>setHere(true)"); await pg.wait_for_timeout(250); ok("players' view here: the cave",[await ev("()=>pS.map.lib"),await pg.locator("#prep").is_visible()],["cave",False]); await pg.screenshot(path=f"/tmp/pr2_{nm}.png"); await ev("()=>setHere(false)"); ok("back to the castle",await ev("()=>[M().lib,trk.name,!!fogBits,fogFor===st.cur]"),["castle","Ambush",True,True])
            await pg.click("#mapBtn"); await pg.wait_for_timeout(150); ok("list: which one they see",await ev("()=>[...document.querySelectorAll('.mapRow')].map(r=>r.innerText.includes('players see it'))"),[True,False]); await pg.screenshot(path=f"/tmp/pr3_{nm}.png"); await pg.click("[data-act=close]")
            # both pages reloaded
            await pg.wait_for_timeout(500); await pg.reload(); await pg.wait_for_timeout(2200); await v.reload(); await v.wait_for_timeout(2500); ok("after a reload: same thing",[await ev("()=>[M().lib,liveM().lib]"),await v.evaluate("()=>pS.map.lib"),await v.evaluate("()=>{fogScan();let n=0;for(let i=3;i<fogBits.length;i+=4)if(fogBits[i]>120)n++;return n}")==f0],[["castle","cave"],"cave",True])
            # back to the live map: its encounter comes back
            await pg.click("#prep [data-act=mapOpen]"); await pg.wait_for_timeout(500); ok("Back: the cave and its encounter",await ev("()=>[M().lib,trk.name,prepping(),creatures().filter(c=>M().tok[c.id]).length]"),["cave","First encounter",False,3])
            await ev("()=>openMap(st.maps.find(m=>m.lib==='castle').id)"); await pg.wait_for_timeout(400); ok("and the castle with its own",await ev("()=>[trk.name,creatures().filter(c=>M().tok[c.id]).length]"),["Ambush",3])
            await pg.click("[data-act=showLive]"); await pg.wait_for_timeout(700); ok("Show to players",[await v.evaluate("()=>pS.map.lib"),await pg.locator("#prep").is_visible(),await v.evaluate("()=>/Secret plan|\"n\":\\[/.test(JSON.stringify(pS))")],["castle",False,False])
            # the live map is deleted while preparing: nothing leaks
            await ev("()=>openMap(st.maps.find(m=>m.lib==='cave').id)"); await pg.wait_for_timeout(200); await ev("()=>{const id=st.maps.find(m=>m.lib==='castle').id;ACT.mapDel(id);ACT.mapDel(id);close_()}"); await pg.wait_for_timeout(400); ok("live map deleted: the players see no map",[await v.evaluate("()=>pS"),"no map" in await pg.inner_text("#prep")],[None,True]); await pg.click("[data-act=showLive]"); await pg.wait_for_timeout(400); ok("shown again",await v.evaluate("()=>pS.map.lib"),"cave")
            ok("no error",[errs,verr],[[],[]]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
