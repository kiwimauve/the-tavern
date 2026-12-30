import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await (await br.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True)).new_page(); ev=pg.evaluate; R=[];errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"attendu",b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500); await ev("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(4000)
        M="Circle of the Moon"
        for sub,L,tmp,w in (("",8,0,8),(M,8,0,24),(M,2,0,2),(M,3,0,9),(M,20,0,60),(M,8,30,30),("Circle of the Land",10,4,10)):
            await ev("([s,L,t])=>{S=normalize(blank());S.example=false;S.name='Dru';S.classes=[{cls:'druid',sub:s,level:L,hdUsed:0}];S.abil={str:8,dex:14,con:14,int:10,wis:18,cha:12};S.hpMax=60;S.hp=50;S.hpTemp=t;S.forms=['Wolf'];fxReset();renderLists();refresh();document.querySelector('[data-tab=shape]').click()}",[sub,L,tmp]); await pg.wait_for_timeout(150)
            t=(await pg.inner_text(".wsHp")).replace("\n"," | "); 
            if sub==M and L==8 and not tmp: print("    ",t); await pg.screenshot(path="/tmp/w1.png")
            ok(f"{sub or 'druide'} {L}, temp {tmp}: annonce",f"50 / 60 +{w}" in t,True); await ev("()=>{ACT.wsGo('Wolf')}"); await pg.wait_for_timeout(150); ok("  applique",await ev("()=>[S.hp,S.hpTemp]"),[50,w]); ok("  affiche dans la forme",(await pg.inner_text(".sbHp")).replace("\n"," "),f"50 / 60 HP +{w} temporary")
            if sub==M and L==8 and not tmp:
                await ev("()=>document.getElementById('toast').hidden=true"); await pg.screenshot(path="/tmp/w2.png")
                async def hit(n): await ev("n=>{document.getElementById('hpAmt').value=n}",str(n)); await pg.locator('[data-act="dmg"]:visible').first.click(); await pg.wait_for_timeout(120)
                await hit(30); ok("  30 degats: temporaires d'abord, affichage a jour",[await ev("()=>[S.hp,S.hpTemp]"),(await pg.inner_text(".sbHp")).strip()],[[44,0],"44 / 60 HP"]); await ev("()=>{ACT.wsLeave()}"); ok("  quitter garde les PV",await ev("()=>[S.hp,S.hpTemp]"),[44,0])
                await ev("()=>{ACT.wsGo('Wolf')}"); await pg.wait_for_timeout(100); await hit(200); ok("  0 PV: la forme finit",await ev("()=>[S.hp,!!S.shape]"),[0,False])
        print(sum(R),"/",len(R),errs); await br.close()
asyncio.run(main())
