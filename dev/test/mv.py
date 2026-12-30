import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await (await br.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True)).new_page(); ev=pg.evaluate; R=[];errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"attendu",b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500); await ev("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(4000)
        async def mk(forms): await ev("f=>{S=normalize(blank());S.example=false;S.name='Dru';S.classes=[{cls:'druid',sub:'Circle of the Moon',level:9,hdUsed:0}];S.abil={str:8,dex:14,con:14,int:10,wis:18,cha:12};S.hpMax=60;S.hp=60;S.speed=30;S.forms=f;S.effects=[];S.conditions={};S.shape=null;fxReset();renderLists();refresh()}",forms)
        mv=lambda:pg.inner_text("#turnPanel .mv b"); ch=lambda s:ev("s=>[...document.querySelectorAll(s+' .mvs>*')].map(x=>x.textContent+(x.getAttribute('aria-pressed')==='true'?'*':''))",s)
        await mk(["Owl","Reef Shark","Giant Spider","Brown Bear"]); await ev("()=>document.querySelector('[data-tab=shape]').click()"); await pg.wait_for_timeout(200)
        ok("formes connues: vitesses",await ev("()=>[...document.querySelectorAll('#wsBoxes .box.filled .mvs')].map(x=>[...x.children].map(y=>y.textContent).join(', '))"),["Walk 5 ft, Fly 60 ft","Walk 5 ft, Swim 30 ft","Walk 30 ft, Climb 30 ft","Walk 40 ft, Climb 30 ft"])
        ok("liste: chaque creature a ses vitesses",await ev("()=>[...document.querySelectorAll('#wsList .bRow')].filter(x=>!x.querySelector('.mvs>span')).length"),0); await pg.screenshot(path="/tmp/mv1.png",full_page=True)
        await ev("()=>{ACT.initYes('now');refresh()}"); ok("tour, forme normale",await mv(),"30 / 30 ft"); ok("  pas de choix",await ch("#turnPanel"),[])
        await ev("()=>{ACT.turnMove('10');ACT.wsGo('Owl')}"); await pg.wait_for_timeout(200); ok("10 ft puis chouette: vole",[await mv(),await ch("#turnPanel")],["50 / 60 ft",["Walk 5 ft","Fly 60 ft*"]]); ok("page Play",await ch("#shapeBar"),["Walk 5 ft","Fly 60 ft"]); await pg.locator("#turnPanel .mvu").scroll_into_view_if_needed(); await pg.wait_for_timeout(200); await pg.screenshot(path="/tmp/mv2.png")
        b=lambda t:pg.locator("#turnPanel .mvs button",has_text=t).first.click(); await b("Walk"); await pg.wait_for_timeout(100); ok("a pied",await mv(),"0 / 5 ft"); await b("Fly"); await pg.wait_for_timeout(100); ok("retour en vol",await mv(),"50 / 60 ft")
        d=pg.locator('#turnPanel button',has_text="Dash").first; await d.click(); await pg.wait_for_timeout(100); ok("Dash en vol",await mv(),"110 / 120 ft"); await b("Walk"); await pg.wait_for_timeout(100); ok("  a pied apres Dash",await mv(),"0 / 10 ft"); await b("Fly"); await pg.wait_for_timeout(300)
        await ev("()=>{ACT.turnEnd();ACT.turnStart();refresh()}"); await pg.wait_for_timeout(150); ok("tour suivant: garde le vol",await mv(),"60 / 60 ft")
        await ev("()=>{ACT.wsLeave()}"); await pg.wait_for_timeout(150); ok("quitte la forme: 30",[await mv(),await ch("#turnPanel")],["30 / 30 ft",[]]); await ev("()=>ACT.turnEndFight()")
        await mk(["Owl"]); await ev("()=>{S.conditions={grappled:true};ACT.wsGo('Owl');ACT.initYes('now');refresh()}"); await pg.wait_for_timeout(150); ok("Grappled: 0",await mv(),"0 / 0 ft"); await ev("()=>ACT.turnEndFight()")
        await mk(["Giant Spider"]); await ev("()=>{ACT.wsGo('Giant Spider');ACT.initYes('now');refresh()}"); await pg.wait_for_timeout(150); ok("araignee: marche par defaut",await ch("#turnPanel"),["Walk 30 ft*","Climb 30 ft"]); await ev("()=>ACT.turnEndFight()")
        print(sum(R),"/",len(R),errs); await br.close()
asyncio.run(main())
