import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a,"" if a==b else ("expected",b))
        for nm,w,h,m in (("phone",390,844,True),("small",360,740,True),("tablet",820,1180,True),("comp",1300,1000,False)):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=m,has_touch=m); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
            await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(1100); print(nm)
            # an older save: players without the value
            await ev("()=>{D.roster=[{id:'r1',name:'Old Friend',ac:15,max:30,initB:1}];E().list=[];ACT.partyAdd('r1');addMonster('Aboleth',1);addMonster('Goblin Warrior',2);render()}")
            await pg.fill("#pcName","Mektor"); await pg.fill("#pcPp","15"); await pg.click("[data-act=pcAdd]"); await pg.wait_for_timeout(100)
            tiles=lambda:ev("()=>Object.fromEntries([...document.querySelectorAll('#health .ht')].map(t=>[t.querySelector('.hn').textContent,t.querySelector('.hp2')?t.querySelector('.hp2').textContent:'']))")
            t=await tiles(); ok("tiles",[t["Mektor"],t["Old Friend"],t["Aboleth"]],["👁 15","","👁 20"])
            ok("party keeps it",await ev("()=>D.roster.find(r=>r.name==='Mektor').pp"),15); ok("shown in the party",await ev("()=>document.getElementById('party').textContent.includes('👁 15')"))
            await pg.locator('[data-cid]',has=pg.locator('input[value="Old Friend"]')).locator('[data-cf=pp]').fill("12"); t=await tiles(); ok("typed on the card",[t["Old Friend"],await ev("()=>D.roster[0].pp")],["👁 12",12])
            await ev("()=>{const c=E().list.find(c=>c.name==='Mektor');c.cond={Poisoned:true};render()}"); t=await tiles(); ok("Poisoned: -5",[t["Mektor"],await ev("()=>[...document.querySelectorAll('.ppX')].map(x=>x.textContent).join('')")],["👁 10","→ 10"])
            await ev("()=>{const c=E().list.find(c=>c.name==='Mektor');c.cond={Exhaustion:true};c.exh=2;render()}"); t=await tiles(); ok("Exhaustion 2: -4",t["Mektor"],"👁 11")
            await ev("()=>{const c=E().list.find(c=>c.name==='Mektor');c.cond={};D.encs.z=blankEnc('Z');D.encs.z.id='z';D.cur='z';ACT.partyAll();render()}"); t=await tiles(); ok("next encounter",t,{"Mektor":"👁 15","Old Friend":"👁 12"})
            await ev("()=>{addMonster('Aboleth',1);render();scrollTo(0,0);document.getElementById('health').scrollIntoView({block:'center'})}"); await pg.wait_for_timeout(200); await pg.screenshot(path=f"/tmp/ppt_{nm}.png")
            await ev("()=>document.getElementById('pcName').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(150); await pg.screenshot(path=f"/tmp/ppf_{nm}.png")
            await ev("()=>{const c=E().list.find(c=>c.kind==='mon');ACT.turnWin(c.id)}"); ok("turn window",await ev("()=>document.getElementById('turnBox').textContent.includes('Passive Perception 20')"))
            ok("no sideways scroll, no errors",[await ev("()=>document.documentElement.scrollWidth<=innerWidth"),errs],[True,[]]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
