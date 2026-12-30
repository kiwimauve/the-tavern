import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await (await br.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True)).new_page(); ev=pg.evaluate; R=[];errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"attendu",b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500); await ev("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(4000)
        async def mk(tmp=0):
            await ev("t=>{S=normalize(blank());S.example=false;S.name='Dru';S.classes=[{cls:'druid',sub:'Circle of the Moon',level:8,hdUsed:0}];S.abil={str:8,dex:14,con:14,int:10,wis:18,cha:12};S.hpMax=60;S.hp=50;S.hpTemp=t;S.forms=['Wolf','Owl'];fxReset();renderLists();refresh();document.querySelector('[data-tab=shape]').click()}",tmp); await pg.wait_for_timeout(200)
        st=lambda:ev("()=>[S.hp,S.hpTemp]"); go=lambda n:ev("n=>{ACT.wsGo(n)}",n); lv=lambda:ev("()=>{ACT.wsLeave()}")
        async def hit(n): await ev("n=>{document.querySelector('[data-tab=play]').click();document.getElementById('hpAmt').value=n;ACT.dmg();refresh()}",str(n))
        async def off(): 
            await pg.locator("#wsTmpK").scroll_into_view_if_needed(); await pg.locator("#wsTmpK").click(); await pg.wait_for_timeout(100)
        await mk(); ok("cochee par defaut",await pg.is_checked("#wsTmpK"),True); await go("Wolf"); await hit(4); await lv(); ok("cochee: garde 20",await st(),[50,20])
        await mk(); await off(); ok("decochee",await pg.is_checked("#wsTmpK"),False); await ev("()=>document.getElementById('toast').hidden=true"); await pg.screenshot(path="/tmp/tk.png"); await go("Wolf"); ok("  transforme: 24",await st(),[50,24]); await hit(4); await lv(); ok("  quitte: perdus",await st(),[50,0]); print("    ",(await pg.inner_text("#toast")).replace("\n"," | "))
        await mk(30); await off(); await go("Wolf"); await lv(); ok("30 d'une autre source: gardes",await st(),[50,30])
        await mk(5); await off(); await go("Wolf"); await lv(); ok("5 avant, remplaces par 24, puis perdus",await st(),[50,0])
        await mk(); await off(); await go("Wolf"); await hit(4); await go("Owl"); ok("d'une forme a l'autre: 24",await st(),[50,24]); await lv(); ok("  puis perdus",await st(),[50,0])
        await mk(); await off(); await go("Wolf"); await ev("()=>{S.effects=S.effects.filter(e=>!/^Wild Shape/.test(e.name));fxReset();refresh()}"); ok("duree finie: perdus",[await st(),await ev("()=>S.shape")],[[50,0],None])
        await mk(); await off(); await go("Wolf"); await hit(100); ok("0 PV",await st(),[0,0])
        await mk(); await off(); await ev("()=>{save()}"); await pg.wait_for_timeout(1500); await pg.reload(); await pg.wait_for_timeout(3000); ok("garde apres rechargement",await ev("()=>S.wsTmpLose"),True)
        print(sum(R),"/",len(R),errs); await br.close()
asyncio.run(main())
