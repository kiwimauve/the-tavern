import asyncio
from playwright.async_api import async_playwright
B="http://localhost:8765/tools/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for w,h in ((1300,1000),(390,844)):
            cx=await br.new_context(viewport={"width":w,"height":h}); D=await cx.new_page(); d=D.evaluate; errs=[]; D.on("pageerror",lambda e:errs.append(str(e)[:300])); await D.goto(B+"combat-tracker/"); await D.wait_for_timeout(900)
            await d("()=>{D.popup=false;addMonster('Goblin Warrior',1);TRK.addPc({name:'Borin',max:40,ac:18});E().list.forEach((c,i)=>c.init=20-i);render();save()}"); g="E().list[0]"; C=lambda:d("()=>CONDS.filter(k=>"+g+".cond[k]).map(k=>[k,FXL.cLeft("+g+",k)])"); nx=lambda:d("()=>{document.querySelector('#nextBtn').click()}")
            await nx(); await nx()  # Borin's turn
            await D.locator(".cb").first.locator("[data-act=cond]").first.click(); await D.click("[data-act=cdLen][data-v='1']"); await D.click("#condGrid [data-v=Stunned]"); await D.click("[data-act=cdLen][data-v='0']"); await D.click("#condGrid [data-v=Prone]"); await D.fill("#cdN","4"); await D.click("#condGrid [data-v=Poisoned]"); await D.click("#condGrid [data-v=Exhaustion]")
            ok(f"{w}: rounds chosen first",sorted(await C()),[["Exhaustion",0],["Poisoned",4],["Prone",0],["Stunned",1]]); await D.wait_for_timeout(100); await D.screenshot(path=f"/tmp/cr_{w}.png"); ok("fits",await d("()=>document.documentElement.scrollWidth<=innerWidth"))
            await D.click("[data-act=cdMinus][data-v=Poisoned]"); await D.click("[data-act=cdPlus][data-v=Prone]"); ok("changed afterwards",sorted(await C())[1:3],[["Poisoned",3],["Prone",1]]); await D.click("[data-act=cdMinus][data-v=Prone]"); ok("back to no limit",dict(await C())["Prone"],0); await D.click("[data-act=condClose]"); ok("on the card","Poisoned · 3 rounds" in await D.locator(".cb").first.inner_text())
            await nx(); ok("goblin's turn starts: still Stunned",dict(await C()).get("Stunned"),1); await D.locator(".cb").first.locator("[data-act=cond]").first.click(); await D.click("[data-act=cdLen][data-v='1']"); await D.click("#condGrid [data-v=Blinded]"); await D.click("[data-act=condClose]")
            await nx(); ok("its turn ends: Stunned over, Poisoned 2, Blinded given this turn stays",[sorted(await C()),"Stunned (Goblin Warrior)" in await D.locator("#toast").inner_text()],[[["Blinded",1],["Exhaustion",0],["Poisoned",2],["Prone",0]],True]); await nx(); await nx(); ok("next one",sorted(await C()),[["Exhaustion",0],["Poisoned",1],["Prone",0]])
            await d("()=>{"+g+".cond={};render();TRK.cond("+g+".id,'Poisoned')}"); ok("removed elsewhere, then given again: no old count",await C(),[["Poisoned",0]]); await D.wait_for_timeout(400); await D.reload(); await D.wait_for_timeout(800); ok("errors",errs,[])
            if w>1000:
                M=await cx.new_page(); m=M.evaluate; M.on("pageerror",lambda e:errs.append("table "+str(e)[:300])); await M.goto(B+"game-table/"); await M.wait_for_timeout(1500); await M.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await M.wait_for_timeout(700); await M.click("[data-act=placeAll]"); await m("()=>{sel=creatures().find(c=>c.name==='Borin').id;drawUi()}")
                await M.click("[data-act=conds]"); await M.click("#card [data-act=cdLen][data-v='2']"); await M.click("#card [data-act=cond][data-v=Restrained]"); await M.screenshot(path="/tmp/cr_t.png"); await M.click("[data-act=conds]"); await D.wait_for_timeout(700); ok("from the Game Table, in the tracker too",["Restrained · 2 rounds" in await M.locator("#card").inner_text(),await d("()=>FXL.cLeft(E().list[1],'Restrained')")],[True,2])
                await M.fill("#hpN","1"); ok("card still works",await M.input_value("#hpN"),"1")
                await m("()=>{st.link=false;trkDrop();addOwn({name:'Bandit',kind:'mon',hp:9,max:9,init:5},1);addOwn({name:'Dog',kind:'npc',hp:5,max:5,init:3},1);nextTurn();cond(M().own[1].id,'Prone',1);nextTurn()}"); ok("table alone: counted",await m("()=>FXL.cLeft(M().own[1],'Prone')"),1); await m("()=>nextTurn()"); ok("   over at the end of its turn",[await m("()=>!!M().own[1].cond.Prone"),"Prone (Dog)" in await M.locator("#toast").inner_text()],[False,True]); ok("errors, table",errs,[])
            await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
