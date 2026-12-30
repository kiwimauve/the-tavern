import asyncio
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/combat-tracker/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,mob in (("comp",1300,1000,False),("phone",390,844,True)):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300])); print(nm)
            await pg.goto(U); await pg.wait_for_timeout(1000)
            await ev("()=>{D.roster=[{id:'r1',name:'Mektor',ac:18,max:40,initB:1},{id:'r2',name:'Aria',ac:14,max:24,initB:2}];ACT.partyAll();render();save()}")
            await pg.click("[data-soc=view][data-v=social]"); ok("social view",[await pg.locator("#soc").is_visible(),await pg.locator("#fight").is_visible(),await pg.locator("#encSel").is_visible()],[True,False,False]); await pg.screenshot(path=f"/tmp/so0_{nm}.png")
            await pg.click("[data-soc=new]"); await pg.fill("#snName","Old Marta"); await pg.fill("#snRole","Innkeeper"); await pg.fill("#snPlace","Dragon's Peak Tavern"); await pg.fill("#snWant","Her stolen barrels back")
            await pg.click(".att [data-v=f]"); ok("typing then a click: both kept",await ev("()=>[npcNow().name,npcNow().want,npcNow().att]"),["Old Marta","Her stolen barrels back","f"])
            await pg.select_option("#scTo","Aria"); await pg.click(".att [data-v=h]"); ok("attitude toward one player",await ev("()=>[npcNow().att,npcNow().to]"),["f",{"aria":"h"}])
            await pg.fill("#scKn","The cellar has a tunnel"); await pg.press("#scKn","Enter"); await pg.wait_for_timeout(50); await pg.click("[data-snk='0']"); ok("secret told",await ev("()=>npcNow().know"),[{"t":"The cellar has a tunnel","d":True}])
            t=await pg.inner_text(".infl .say"); ok("Mektor: Advantage",[t if "Mektor rolls Charisma (Persuasion) with Advantage" not in t else True,await pg.input_value("#scDc")],[True,"15"])
            await pg.select_option("#scBy","Aria"); ok("Aria: Disadvantage","with Disadvantage" in await pg.inner_text(".infl .say"))
            await pg.fill("#scAsk","Lend us the cellar key"); await pg.fill("#scTot","12"); ok("failure shown at once",await pg.inner_text("#scRes"),"Failure"); await pg.click("[data-soc=rec]"); ok("written, 24 h",await ev("()=>[npcNow().log[0].ok,npcNow().log[0].ask,npcNow().wait]"),[False,"Lend us the cellar key",[{"sk":"per","by":"Aria"}]]); ok("warned","already failed this way" in await pg.inner_text(".infl"))
            await pg.click("[data-soc=sk][data-v=inti]"); ok("another way is open","already failed" in await pg.inner_text(".infl"),False); await pg.fill("#scTot","19"); await pg.press("#scTot","Enter"); ok("success",await ev("()=>npcNow().log[1].ok"))
            await ev("()=>{sc.abt=true;socDraw()}"); await pg.fill("#snRef","Lich"); await pg.click("h2 >> text=Influence"); await pg.wait_for_timeout(450); ok("DC from the stat block's Intelligence",[await pg.input_value("#scDc"),await ev("()=>BYNAME.Lich.ab[3][0]")],["21",21])
            await pg.click("[data-soc=will][data-v=no]"); await pg.click("[data-soc=rec]"); await pg.fill("#scNote","Asked about the red dragon"); await pg.press("#scNote","Enter"); await pg.wait_for_timeout(100); ok("history",await pg.locator(".slog li").count(),4); await pg.screenshot(path=f"/tmp/so1_{nm}.png",full_page=True)
            await pg.click("[data-soc=day]"); ok("a day passes",await ev("()=>npcNow().wait.length"),0); await pg.locator("[data-soc=ldel]").first.click(); await pg.click("[data-soc=undo]"); ok("undo a removed note",await pg.locator(".slog li").count(),4)
            await pg.fill("#snRef",""); await pg.wait_for_timeout(50); await pg.click("[data-soc=back]"); ok("back to the list",[await ev("()=>sc.id"),await pg.locator(".npc").count()],[None,1]) ; await pg.click(".npc")
            await pg.wait_for_timeout(500); await pg.reload(); await pg.wait_for_timeout(1000); ok("kept after reload, same view",await ev("()=>[sc.on,D.npcs.length,D.npcs[0].log.length]"),[True,1,4]); await pg.click(".npc")
            await pg.click("[data-soc=fight]"); ok("joins the fight",await ev("()=>[sc.on,E().list.at(-1).name,E().list.at(-1).kind]"),[False,"Old Marta","custom"])
            await pg.click("[data-soc=view][data-v=social]"); await pg.click("[data-soc=del]") if await pg.locator("[data-soc=del]").count() else None; ok("deleted",await ev("()=>D.npcs.length"),0); await pg.click("[data-soc=undo]"); ok("undo",await ev("()=>D.npcs.length"),1)
            ok("no sideways scroll, no error",[await ev("()=>document.documentElement.scrollWidth<=innerWidth"),errs],[True,[]])
            if not mob:
                await ev("()=>{E().list=E().list.filter(c=>c.name!=='Old Marta');render();save()}"); await pg.wait_for_timeout(500); t=await cx.new_page(); await t.goto("http://localhost:8765/tools/game-table/"); await t.wait_for_timeout(1500); await t.evaluate("()=>newMap({name:'x',w:1400,h:700,cols:20,bg:'#555'})"); await t.click("[data-act=add]"); await t.click("[data-act=addNpc]"); ok("NPC of the tracker on the map",await t.evaluate("()=>M().own.map(c=>[c.name,c.kind])"),[["Old Marta","npc"]])
            await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
