import asyncio
from playwright.async_api import async_playwright
B="http://localhost:8765/"; IMG="/home/claude/test/assets/cave 24x16.png"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,str(a)[:200],"" if a==b else ("expected",b),flush=True)
        cx=await br.new_context(viewport={"width":1300,"height":900}); D=await cx.new_page(); errs=[]; D.on("pageerror",lambda e:errs.append(str(e)[:300])); d=D.evaluate
        await D.goto(B+"tools/combat-tracker/"); await D.wait_for_timeout(1000)
        await d("()=>{addMonster('Goblin Warrior',2);TRK.addPc({name:'Borin',max:40,ac:18});E().list.push({id:'cc',kind:'custom',name:'Cart driver',init:3,initB:0,ac:10,hp:4,max:4,temp:0,cond:{},note:''});render();save()}")
        has=lambda n:d("n=>!!document.querySelector(`.cb[data-cid=\"${E().list.find(c=>c.name===n).id}\"] .tpA.has`)",n); pick=lambda n:D.locator('.cb',has=D.locator(f'input[value="{n}"]')).locator(".tpA").click()
        await pick("Goblin Warrior 1"); await D.wait_for_timeout(600); await D.screenshot(path="/tmp/tp1.png"); ok("window, ready-made pictures",[await D.locator(".tpM").is_visible(),await D.locator(".tpG button").count()>80,"every Goblin Warrior" in await D.locator(".tpM").inner_text()],[True,True,True]); await D.locator(".tpG button").nth(1).click(); await D.wait_for_timeout(300)
        ok("the two goblins, not the others",[await has(n) for n in ("Goblin Warrior 1","Goblin Warrior 2","Borin","Cart driver")],[True,True,False,False])
        await d("()=>{E().list.find(c=>c.name==='Goblin Warrior 2').name='Snagga';render();save()}"); ok("renamed: still the goblin's picture",await has("Snagga")); await pick("Snagga"); await D.locator(".tpG button").nth(5).click(); await D.wait_for_timeout(300); ok("   then its own",await d("()=>[TokenPic.get('snagga')!==TokenPic.get('goblin warrior'),!!TokenPic.get('snagga')]"),[True,True])
        await pick("Cart driver"); await D.set_input_files(".tpM input[type=file]",IMG); await D.wait_for_timeout(400); ok("custom creature, own file",[await has("Cart driver"),await D.locator(".tpM").is_visible()],[True,False]); await D.screenshot(path="/tmp/tp2.png")
        # stat block
        await d("()=>{sel=null;preview='Lich';render()}"); await D.click("#sb [data-act=picM]:not(.tpA)"); await D.locator(".tpG button").nth(2).click(); await D.wait_for_timeout(300); ok("from the stat block, before it is in the fight",await D.locator("#sb .tpA.has").count(),1)
        # NPC
        await D.click('[data-soc=view][data-v=social]'); await D.click('[data-soc=new]'); await D.locator("button[data-soc=pic]").last.click(); ok("NPC without a name: told","Name first" in await D.locator("#toast").inner_text()); await D.fill("#snName","Marta"); await D.fill("#snRole","Innkeeper"); await D.evaluate("()=>document.activeElement.blur()"); await D.locator("button[data-soc=pic]").last.click(); await D.locator(".tpG button").nth(9).click(); await D.wait_for_timeout(300); ok("NPC has a picture",await D.locator("#soc .tpA.has img").count(),1); await D.screenshot(path="/tmp/tp3.png")
        await D.fill("#snName","Marta Bree"); await D.evaluate("()=>document.activeElement.blur()"); await D.wait_for_timeout(300); ok("renamed: the picture follows",await d("()=>[!!TokenPic.get('marta bree'),!!TokenPic.get('marta')]"),[True,False])
        await d("()=>{npcNow().ref='Commoner';SOC.fight()}"); ok("in the fight with a stat block: her own picture",await has("Marta Bree"))
        await D.reload(); await D.wait_for_timeout(1000); ok("kept",[await has("Marta Bree"),await has("Goblin Warrior 1")],[True,True])
        # Game Table, opened after
        M=await cx.new_page(); M.on("pageerror",lambda e:errs.append("table "+str(e)[:300])); m=M.evaluate; await M.goto(B+"tools/game-table/"); await M.wait_for_timeout(1500); await M.set_input_files("#empty [data-file=new]",IMG); await M.wait_for_timeout(700); await M.click("[data-act=placeAll]"); K="n=>picOf(creatures().find(c=>c.name===n))"
        ok("tokens have them",[await m(K,n) for n in ("Goblin Warrior 1","Snagga","Cart driver","Marta Bree","Borin")],["p:goblin warrior","p:snagga","p:cart driver","p:marta bree",""]); ok("   real pictures",await m("()=>['goblin warrior','snagga','marta bree','lich'].every(k=>/^data:image/.test(pics[k]))")); await M.click("[data-act=showAll]"); await M.wait_for_timeout(600); await M.screenshot(path="/tmp/tp4.png")
        # live both ways
        await pick("Borin"); await D.locator(".tpG button").nth(3).click(); await M.wait_for_timeout(700); ok("changed in the tracker: on the map at once",await m(K,"Borin"),"p:borin")
        await m("()=>{sel=creatures().find(c=>c.name==='Borin').id;drawUi();ACT.more()}"); await M.click("#dlg [data-act=pic]"); await M.click(".tpM [data-tp=del]"); await D.wait_for_timeout(900); ok("removed on the map: gone in the tracker",[await m(K,"Borin"),await has("Borin")],["",False])
        # names hidden from the players
        s=await m("()=>{st.names=false;const s=JSON.stringify(scene());st.names=true;return [/snagga|goblin/i.test(s),/p:#/.test(s),Object.keys(small).some(k=>k.startsWith('p:#')&&/^data/.test(small[k]))]}"); ok("hidden names are not in the picture keys",s,[False,True,True])
        # + Token
        await m("()=>{const n=TRK;sel=null;ACT.add()}"); ok("NPC proposed",await M.locator("#dlg [data-act=addNpc]").count(),0); await M.click("#dlg [data-act=addK][data-v=npc]"); await M.fill("#nName","Old Tom"); await M.click("[data-act=addPic]"); await M.locator(".tpG button").nth(7).click(); await M.wait_for_timeout(300); ok("name kept",await M.input_value("#nName"),"Old Tom"); await M.screenshot(path="/tmp/tp5.png"); await M.click("[data-act=addGo]"); await M.wait_for_timeout(700); ok("new token with its picture",await m(K,"Old Tom"),"p:old tom")
        await M.reload(); await M.wait_for_timeout(1500); ok("kept after a reload",[await m(K,"Old Tom"),await m("()=>!!pics.snagga")],["p:old tom",True])
        ph=await br.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True); P=await ph.new_page(); P.on("pageerror",lambda e:errs.append("phone "+str(e)[:300])); await P.goto(B+"tools/combat-tracker/"); await P.wait_for_timeout(900); await P.evaluate("()=>{addMonster('Lich',1);render()}"); await P.locator(".cb .tpA").click(); await P.wait_for_timeout(500); ok("phone: fits",await P.evaluate("()=>document.documentElement.scrollWidth<=innerWidth")); await P.screenshot(path="/tmp/tp6.png")
        ok("errors",errs,[]); print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
