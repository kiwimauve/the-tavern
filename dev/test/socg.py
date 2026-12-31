import asyncio,json,subprocess,time
SRC=open('/home/claude/test/multi.py').read(); exec(SRC[:SRC.index('\nasync def main')])
async def main():
    sv=subprocess.Popen(["node","/home/claude/test/fakefire.js",RULES],stdout=subprocess.PIPE); sv.stdout.readline()
    try:
      async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,mob in (("comp",1300,900,False),("phone",390,844,True)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob); await cx.add_init_script(FAKE%json.dumps("dm"+nm)); D=await cx.new_page(); errs=[]; D.on("pageerror",lambda e:errs.append(str(e)[:400])); d=D.evaluate
            await D.goto(B+"tools/combat-tracker/"); await D.wait_for_timeout(1200)
            names="()=>[...document.querySelectorAll('#soc .npc b')].map(b=>b.textContent).sort()"; facn="()=>[...document.querySelectorAll('#soc .fcard h2')].map(b=>b.textContent).filter(t=>t!=='No faction').sort()"; tab=lambda t:D.click(f"[data-soc=tab][data-v={t}]"); social=lambda:D.click("[data-soc=view][data-v=social]"); fit=lambda:d("()=>document.documentElement.scrollWidth<=innerWidth")
            async def npc(n):
                if await D.locator("[data-soc=back]").is_visible(): await D.click("[data-soc=back]")
                await D.click("[data-soc=new]"); await D.fill("#snName",n); await D.press("#snName","Tab"); await D.wait_for_timeout(400)
            async def start(n):
                await D.click("[data-soc=view][data-v=fight]"); 
                if not await D.locator("#pgD").evaluate("e=>e.open"): await D.click("#pgD summary")
                if await D.locator("#pgSel").count(): await D.select_option("#pgSel","+")
                await D.fill("#pgN",n); await D.click("[data-pg=start]"); await wait(D,f"()=>D.game&&D.game.n==={json.dumps(n)}&&!!D.game.code"); await D.wait_for_timeout(300)
            async def back():
                if await D.locator("[data-soc=back]").is_visible() and mob: await D.click("[data-soc=back]")
            # no game, then one game: nothing changes
            await social(); await npc("Marta"); ok("no game: no Game menu",[await D.locator("#scG").count(),await D.locator("#snG").count(),await d("()=>npcs()[0].g===undefined")],[0,0,True])
            await start("Friday"); await social(); await back(); ok("one game: the same page, no menu",[await d(names),await D.locator("#scG").count()],[["Marta"],0])
            await d("()=>{const f=facNew('Iron Circle');npcs()[0].fac=f.id;npcs()[0].rank='Captain';socSave()}"); await npc("Tom"); await back()
            # second game: empty Social page
            await start("Sunday"); await social(); ok("second game: its Social page is empty",[await d(names),await D.input_value("#scG")==await d("()=>D.game.g")],[[],True]); await tab("fac"); ok("   no faction either",await d(facn),[]); await tab("npc"); ok("no sideways scroll",await fit())
            await npc("Ivo"); await d("()=>{facNew('Moon Court');socSave()}"); await back(); ok("an NPC of Sunday",await d(names),["Ivo"])
            await D.select_option("#scG",label="Friday"); await D.wait_for_timeout(400); ok("menu on the Social page: back to Friday",[await d("()=>D.game.n"),await d(names),await d("()=>sc.on")],["Friday",["Marta","Tom"],True]); await D.screenshot(path=f"/tmp/sg1_{nm}.png"); await tab("fac"); ok("   its factions",await d(facn),["Iron Circle"])
            ok("   the card of Friday's faction has its member","Marta" in await D.inner_text(".fcard")); await tab("npc"); ok("Game Table and faction menu see only this game",[await d("()=>TRK.npcs().map(n=>n.name).sort()"),await d("()=>FC().map(f=>f.name)")],[["Marta","Tom"],["Iron Circle"]])
            # the same faction name can exist in both games
            await tab("fac"); await D.fill("#facN","Moon Court"); await D.press("#facN","Enter"); await D.wait_for_timeout(200); ok("the same name in two games is two factions",[await d(facn),await d("()=>facs().length")],[["Iron Circle","Moon Court"],3]); await tab("npc")
            # move one NPC, with Undo
            open_=lambda n:d("n=>{sc.id=null;SOC.open(NP().find(x=>x.name===n).id)}",n)
            async def sel(n,l):
                await open_(n); await D.wait_for_timeout(150)
                if not await D.locator("#scAbt").evaluate("e=>e.open"): await D.click("#scAbt summary")
                await D.wait_for_timeout(150); await D.screenshot(path=f"/tmp/sg2_{nm}.png"); await D.select_option("#snG",label=l); await D.wait_for_timeout(250)
            await sel("Marta","Sunday"); ok("Marta moved to Sunday",[await d(names),"Marta" in await D.inner_text("#toast"),await D.locator(".socC").count()],[["Tom"],True,0]); await D.click("#toast [data-soc=undo]"); await D.wait_for_timeout(200); await back(); ok("   Undo",await d(names),["Marta","Tom"])
            await sel("Marta","Sunday"); await d("()=>{const x=D.games[0];pgUse(x)}"); await D.wait_for_timeout(400); ok("   in Sunday, without the faction of Friday",[await d(names),await d("()=>{const n=NP().find(n=>n.name==='Marta');return [facOf(n),!!n.fac]}")],[["Ivo","Marta"],[None,True]]); await sel("Marta","Friday"); await D.select_option("#scG",label="Friday"); await D.wait_for_timeout(400); ok("   back in Friday: Captain of the Iron Circle again",await d("()=>{const n=NP().find(n=>n.name==='Marta');return [facOf(n).name,n.rank]}"),["Iron Circle","Captain"])
            await sel("Tom","All my games"); await back(); await D.select_option("#scG",label="Sunday"); await D.wait_for_timeout(400); ok("Tom is in all games",await d(names),["Ivo","Tom"]); await D.select_option("#scG",label="Friday"); await D.wait_for_timeout(400); ok("   in Friday too, no question asked",[await d(names),await D.locator(".socR").count()],[["Marta","Tom"],0])
            # move a faction with its members
            await tab("fac"); await D.locator("[data-soc=fed]").first.click(); await D.select_option("#sfG",label="Sunday"); await D.wait_for_timeout(300); ok("faction moved with its member",[await d(facn),await d("()=>npcs().find(n=>n.name==='Marta').g===D.games[0].g"),"1 member" in await D.inner_text("#toast")],[["Moon Court"],True,True]); await D.click("#toast [data-soc=undo]"); await D.wait_for_timeout(200); ok("   Undo brings both back",[await d(facn),await d("()=>NP().map(n=>n.name).sort()")],[["Iron Circle","Moon Court"],["Marta","Tom"]]); await tab("npc")
            # fights keep their stat blocks
            await open_("Marta"); await D.click("[data-soc=fight]"); await D.wait_for_timeout(300); await social(); await back(); await D.select_option("#scG",label="Sunday"); await D.wait_for_timeout(400); ok("in a fight of Friday, its block still works from Sunday",await d("()=>{const c=Object.values(D.encs).flatMap(e=>e.list).find(c=>c.name==='Marta');return !!BYNAME[c.ref]}"))
            await D.reload(); await D.wait_for_timeout(1500); ok("kept after a reload",[await d("()=>D.game.n"),await d("()=>NP().map(n=>n.name).sort()")],["Sunday",["Ivo","Tom"]])
            # end Sunday: its people wait
            await D.click("[data-soc=view][data-v=fight]"); 
            if not await D.locator("#pgD").evaluate("e=>e.open"): await D.click("#pgD summary")
            await D.click("[data-pg=end]"); await D.click("[data-pg=end]"); await wait(D,"()=>D.game&&D.game.n==='Friday'"); await D.wait_for_timeout(400); await social(); ok("Sunday is over: Friday isn't mixed with it",[await d(names),await D.locator("#scG").count()],[["Marta","Tom"],0]); t=await D.inner_text(".socR"); ok("   what it leaves is offered","1 NPC and 1 faction from “Sunday”, which is over." in t,True); await D.screenshot(path=f"/tmp/sg3_{nm}.png"); ok("no sideways scroll",await fit())
            await D.click("[data-soc=oldG]"); await D.wait_for_timeout(200); ok("   brought to Friday",[await d(names),await D.locator(".socR").count()],[["Ivo","Marta","Tom"],0]); await D.click("#toast [data-soc=undo]"); await D.wait_for_timeout(200); ok("   Undo",await d(names),["Marta","Tom"])
            await D.click("[data-soc=view][data-v=fight]"); await D.click("[data-pg=end]"); await D.click("[data-pg=end]"); await wait(D,"()=>!D.game"); await social(); ok("last game over: everybody is there",await d(names),["Ivo","Marta","Tom"])
            # saved with 1.26 (several games, nothing marked)
            await d("()=>{D.game={g:'a',n:'Friday',code:'AAAAAA',at:1};D.games=[{g:'b',n:'Sunday',code:'BBBBBB'}];delete D.socG;delete D.gOld;[...npcs(),...facs()].forEach(x=>delete x.g);sc.id=null;socDraw()}"); ok("old save with two games: nobody disappears, one question",[await d(names),"3 NPCs and 3 factions from before" in await D.inner_text(".socR")],[["Ivo","Marta","Tom"],True]); await D.screenshot(path=f"/tmp/sg4_{nm}.png")
            await D.click("[data-soc=allG][data-v='1']"); await D.wait_for_timeout(200); ok("   only in Friday",await d("()=>[NP().length,D.game.g,npcs().every(n=>n.g==='a'),document.querySelectorAll('.socR').length]"),[3,"a",True,0])
            ok("errors",errs,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
    finally: sv.kill()
asyncio.run(main())
