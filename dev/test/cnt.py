import asyncio
from playwright.async_api import async_playwright
MK="""([cls,sub,L,sp,sb,res])=>{S=normalize(blank());S.example=false;S.name='T';S.classes=[{cls,sub,level:L,hdUsed:0}];S.abil={str:16,dex:12,con:16,int:10,wis:14,cha:16};S.hpMax=60;S.hp=50;S.species=sp;S.speciesFor=sp;S.speciesEd='2024';S.speciesSub=sb;S.resources=res||[];fxReset();renderLists();refresh();document.getElementById('toast').hidden=true}"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b): R.append(a==b); print("ok " if a==b else "KO ",n,a if a==b else (a,b))
        for nm,vw in (("tel",{"width":390,"height":844}),("ordi",{"width":1500,"height":1000}),("tab",{"width":1024,"height":768})):
            cx=await br.new_context(viewport=vw,has_touch=nm!="ordi"); pg=await cx.new_page(); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
            await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500); print("==",nm,await pg.evaluate("()=>document.documentElement.className"))
            await pg.evaluate(MK,["barbarian","Path of the Berserker",5,"Goliath","Stone Giant",[{"name":"Wand of Secrets","max":3,"used":0,"reset":"long"}]])
            B=lambda sel,t:pg.locator(sel,has_text=t)
            rage=B("#resources .resU","Rage").first; use=rage.locator(".useBtn"); 
            tx=lambda l:l.inner_text()
            on=lambda l:l.locator("i.on").count()
            ok("rage depart",(await tx(use),await on(use)),("3/3",3)); ok("un seul bouton",await rage.locator("button").count(),1)
            await use.click(); await use.click(); ok("2 clics",(await tx(use),await on(use),await pg.evaluate("()=>S.featUse['cls:barbarian:rage']")),("1/3",1,2))
            tb=await pg.locator("#toast").bounding_box(); ub=await use.bounding_box(); ok("message pas sur le bouton",tb["y"]>=ub["y"]+ub["height"] or tb["y"]+tb["height"]<=ub["y"],True)
            await pg.locator("#toast button",has_text="Undo").click(); ok("undo",await tx(use),"2/3")
            await use.click(); await use.click(); ok("zero, pas de fenetre encore",(await tx(use),await pg.locator("#askDlg:not([hidden])").count()),("0/3",0))
            await use.click(); ok("fenetre",await pg.is_visible("#askDlg"),True); print("  ",(await tx(pg.locator("#askDlg"))).replace("\n"," | ")); await pg.screenshot(path=f"/tmp/cn_{nm}d.png")
            await pg.locator("#askDlg button",has_text="Leave it").click(); ok("laisse a 0",(await tx(use),await pg.is_visible("#askDlg")),("0/3",False))
            await use.click(); await pg.locator("#askDlg button",has_text="Refill").click(); ok("remis plein",(await tx(use),await pg.is_visible("#askDlg")),("3/3",False))
            for _ in range(3): await use.click()
            await pg.evaluate("()=>{ACT.short();fxReset();refresh();document.getElementById('toast').hidden=true}"); ok("short rest +1",await tx(use),"1/3")
            await pg.evaluate("()=>{ACT.long();fxReset();refresh();document.getElementById('toast').hidden=true}"); ok("long rest",await tx(use),"3/3")
            sp=B("#racePanel .rpRow","Stone's Endurance").locator(".useBtn"); await sp.click(); ok("espece",await tx(sp),"2/3")
            ow=pg.locator("#resources .res .useBtn").first
            for _ in range(3): await ow.click()
            ok("ressource a toi a zero",(await tx(ow),await pg.evaluate("()=>S.resources[0].used")),("0/3",3)); await ow.click(); ok("fenetre aussi",await pg.is_visible("#askDlg"),True); await pg.keyboard.press("Escape")
            await pg.reload(); await pg.wait_for_timeout(2500); ok("garde apres rechargement",await pg.evaluate("()=>[S.resources[0].used,S.featUse['sp:giant'],document.querySelectorAll('.useBtn').length>2]"),[3,1,True])
            ok("plus de petites cases separees",await pg.evaluate("()=>document.querySelectorAll('#resources .sq,#racePanel .sq').length"),0)
            sz=await use.bounding_box(); print("  taille",round(sz["width"]),round(sz["height"])); ok("debordement",await pg.evaluate("()=>[...document.querySelectorAll('#resources .item,#racePanel .rpRow')].filter(e=>e.scrollWidth>e.clientWidth+1).length"),0)
            a=pg.locator("#resources").locator("xpath=.."); await a.screenshot(path=f"/tmp/cn_{nm}1.png"); await pg.locator("#racePanel").screenshot(path=f"/tmp/cn_{nm}2.png")
            await pg.evaluate(MK,["paladin","Oath of Devotion",6,"Dragonborn","Gold",[]]); await a.screenshot(path=f"/tmp/cn_{nm}3.png"); ok("Lay on Hands reste une case a taper",await pg.locator("#resources [data-pool]").count(),1)
            await pg.evaluate(MK,["monk","",7,"Dwarf","",[]]); f=B("#resources .resU","Focus").locator(".useBtn"); await f.click(); ok("focus",await tx(f),"6/7"); await pg.evaluate(MK,["monk","",20,"Dwarf","",[]]); ok("20 points sans debordement",await pg.evaluate("()=>[...document.querySelectorAll('#resources .item')].filter(e=>e.scrollWidth>e.clientWidth+1).length"),0); await a.screenshot(path=f"/tmp/cn_{nm}4.png")
            print("  erreurs",errs); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
