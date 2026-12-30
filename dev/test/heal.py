import asyncio
from playwright.async_api import async_playwright
MK="""([o])=>{ACT.turnEndFight&&ACT.turnEndFight();S=normalize(blank());S.example=false;S.name='H';S.classes=o.cls.map(c=>({cls:c[0],sub:c[2]||'',level:c[1],hdUsed:0}));S.abil={str:14,dex:16,con:14,int:10,wis:16,cha:16};S.hpMax=60;S.hp=o.hp===undefined?20:o.hp;
 if(o.sp){S.species=o.sp;S.speciesFor=o.sp;S.speciesEd=o.ed||'2024';S.speciesSub=''}fxReset();renderLists();refresh();document.getElementById('toast').hidden=true;const d=document.getElementById('askDlg');if(d)d.hidden=true}"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); cx=await br.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True); pg=await cx.new_page(); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:300])); pg.on("console",lambda m:m.type=="error" and "Failed to load" not in m.text and errs.append(m.text[:300])); R=[]
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"attendu",b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500)
        await pg.evaluate("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(4000)
        mk=lambda **o:pg.evaluate(MK,[o]); await pg.evaluate("()=>{Math.random=()=>0.5}")
        st=lambda k:pg.evaluate("k=>[S.hp,S.hpTemp,num(S.featUse[k])]",k); toast=lambda:pg.evaluate("()=>document.getElementById('toast').hidden?'':document.getElementById('toast').textContent")
        async def tap(k): 
            b=pg.locator(f'.useBtn[data-v="key|{k}"]').first; await b.scroll_into_view_if_needed(); await b.tap(); await pg.wait_for_timeout(120)
        K="cls:fighter:sw"
        await mk(cls=[["fighter",5]]); b=pg.locator(f'.useBtn[data-v="key|{K}"]').first; print("   bouton:",await b.inner_text(),await b.get_attribute("title"))
        await tap(K); ok("Second Wind hors combat: 6 + 5",await st(K),[31,0,1]); print("    ",await toast()); await pg.screenshot(path="/tmp/h1.png")
        await pg.locator("#toast button",has_text="Undo").tap(); ok("Undo",await st(K),[20,0,0])
        for _ in range(3): await tap(K)
        await tap(K); ok("vide: la fenetre s'ouvre, rien ne change",(await pg.is_visible("#askDlg"),await st(K)),(True,[53,0,3])); await pg.locator("#askDlg button",has_text="Refill").tap(); ok("remis plein",(await st(K))[2],0)
        await mk(cls=[["fighter",5]],hp=58); await tap(K); ok("jamais plus que le maximum",(await st(K))[0],60)
        await mk(cls=[["fighter",5]],hp=0); await tap(K); ok("0 PV: refuse, rien depense",await st(K),[0,0,0]); print("    ",await toast())
        # in the turn helper
        await mk(cls=[["fighter",5]]); await pg.evaluate("()=>{ACT.initYes('now');fxReset();refresh()}")
        h=pg.locator('#turnPanel button',has_text="Second Wind").first; await h.scroll_into_view_if_needed(); await h.tap(); await pg.wait_for_timeout(150); ok("aide de tour: soin applique, jet montre",await st(K),[31,0,1]); print("    ",await toast()); ok("  action bonus depensee",await pg.evaluate("()=>/Bonus Action already used/.test(document.getElementById('turnPanel').textContent)"),True)
        await pg.evaluate("k=>{ACT.useOne('key|'+k);refresh()}",K); ok("compteur pendant le tour, action bonus deja prise: refuse",await st(K),[31,0,1]); print("    ",await toast())
        await pg.evaluate("()=>{ACT.turnEndFight()}")
        # others
        await mk(cls=[["monk",6,"Warrior of the Open Hand"]]); await tap("cls:monk:whole"); ok("Wholeness of Body d8+3",await st("cls:monk:whole"),[28,0,1])
        await mk(cls=[["ranger",10,"Hunter"]]); await tap("cls:ranger:tireless"); ok("Tireless: PV temporaires d8+3",await st("cls:ranger:tireless"),[20,8,1])
        await mk(cls=[["fighter",5]],sp="Orc"); await tap("sp:rush"); ok("Adrenaline Rush",await st("sp:rush"),[20,3,1])
        await tap("sp:endure"); ok("Relentless Endurance refuse au-dessus de 0",await st("sp:endure"),[20,3,0]); await mk(cls=[["fighter",5]],sp="Orc",hp=0); await tap("sp:endure"); ok("Relentless Endurance a 0 PV",await st("sp:endure"),[1,0,1])
        await mk(cls=[["fighter",5]],sp="Aasimar"); await tap("sp:hands"); ok("Healing Hands: 3d4, pas encore applique",await st("sp:hands"),[20,0,1]); print("    ",await toast()); await pg.locator("#toast button",has_text="Heal me").tap(); ok("  Heal me",(await st("sp:hands"))[0],29)
        await mk(cls=[["paladin",5]]); await pg.screenshot(path="/tmp/h2.png"); b=pg.locator('#resources button',has_text="Heal").first; await b.scroll_into_view_if_needed(); await pg.locator("#resources").screenshot(path="/tmp/h3.png"); await b.tap(); await pg.locator("#askDlg button",has_text="10 HP").first.tap(); await pg.locator("#toast button",has_text="Heal me").tap(); ok("Lay on Hands hors combat",await st("cls:paladin:loh"),[30,0,10])
        await mk(cls=[["warlock",5,"Celestial Patron"]]); await pg.evaluate("()=>{ACT.useOne('key|cls:warlock:heal')}"); await pg.locator("#askDlg button",has_text="2d6").first.tap(); await pg.locator("#toast button",has_text="Heal me").tap(); ok("Healing Light 2d6",await st("cls:warlock:heal"),[28,0,2])
        await mk(cls=[["barbarian",5,"Path of the Zealot"]]); await pg.evaluate("()=>{ACT.useOne('key|cls:barbarian:wog')}"); await pg.locator("#askDlg button",has_text="2d12").first.tap(); ok("Warrior of the Gods 2d12",await st("cls:barbarian:wog"),[34,0,2])
        await mk(cls=[["barbarian",5]]); await tap("cls:barbarian:rage"); ok("les autres compteurs ne changent pas",await st("cls:barbarian:rage"),[20,0,1])
        print(sum(R),"/",len(R),errs); await br.close()
asyncio.run(main())
