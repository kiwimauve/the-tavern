import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a,"" if a==b else ("expected",b))
        for nm,w,h,m in (("phone",390,844,True),("tablet",820,1180,True),("computer",1400,950,False)):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=m,has_touch=m); pg=await cx.new_page(); errs=[]; ev=pg.evaluate; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
            await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(1000); B=pg.locator("#clrBtn"); ok(nm+": empty: button off",await B.is_disabled())
            await ev("()=>{const n=(a,b)=>{document.getElementById('pcName').value=a;document.getElementById('pcHp').value=b;ACT.pcAdd()};n('Rangey',28);n('Mektor',60);addMonster('Goblin Warrior',2);E().list.forEach((c,i)=>c.init=20-i);E().list[0].hp=9;render();$('popOn').checked=false;ACT.next();ACT.next();$('turnDlg').hidden=true;render();save()}")
            await ev("()=>{const c=E();D.encs.zz={...blankEnc('Other'),id:'zz',list:JSON.parse(JSON.stringify(c.list))}}"); s=lambda:ev("()=>[E().round,E().turn,E().list.map(c=>[c.name,c.hp,c.init])]"); b=await s(); ok("   set up",[b[0],b[1],len(b[2])],[1,1,4]); await pg.wait_for_timeout(150)
            await B.scroll_into_view_if_needed(); await pg.screenshot(path=f"/tmp/ca_{nm}.png"); ok("   no sideways scroll",await ev("()=>document.documentElement.scrollWidth<=innerWidth"))
            await B.click(); ok("   all gone, party and other fight kept",[await s(),await ev("()=>[D.roster.length,D.encs.zz.list.length]"),await B.is_disabled()],[[0,-1,[]],[2,4],True]); await pg.wait_for_timeout(150); await pg.screenshot(path=f"/tmp/ca2_{nm}.png")
            await pg.click('#toast [data-act=clearUndo]'); ok("   Undo",await s(),b)
            await B.click(); await pg.click('#toast [data-act=closeToast]'); await ev("()=>ACT.partyAdd(D.roster[0].id)"); await ev("()=>{addMonster('Lich',1);render()}"); ok("   Undo button gone once the list is in use",await pg.locator('#clist [data-act=clearUndo]').count(),0)
            await ev("()=>{ACT.clearUndo();render()}"); ok("   late undo: nobody twice, the new one stays",sorted(x[0] for x in (await s())[2]),["Goblin Warrior 1","Goblin Warrior 2","Lich","Mektor","Rangey"])
            await B.click(); await pg.click('#toast [data-act=closeToast]'); await pg.click('#clist [data-act=clearUndo]'); ok("   Undo from the empty list",len((await s())[2]),5)
            await B.click(); await pg.wait_for_timeout(600); await pg.reload(); await pg.wait_for_timeout(1000); ok("   saved",[await s(),errs],[[0,-1,[]],[]]); await cx.close()
        # with the Game Table
        cx=await br.new_context(viewport={"width":1300,"height":800}); pg=await cx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300])); await pg.goto("http://localhost:8765/tools/game-table/"); await pg.wait_for_timeout(1200); await pg.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await pg.wait_for_timeout(600)
        await pg.evaluate("()=>{TRK.addPc({name:'Aria',max:22,hp:22,ac:15});TRK.addPc({name:'Borin',max:30,hp:30,ac:18});pull();const L=creatures();L.forEach((c,i)=>M().tok[c.id]={x:3+i,y:3});drawUi();save()}")
        async with pg.expect_popup() as i: await pg.click("#trkBtn")
        w=await i.value; await pg.wait_for_function("()=>twOn()"); n=lambda:pg.evaluate("()=>creatures().filter(c=>M().tok[c.id]).map(c=>[c.name,M().tok[c.id].x])"); await w.click("#clrBtn"); await pg.wait_for_timeout(300); ok("table: tokens gone too",await n(),[]); await w.click("#toast [data-act=clearUndo]"); await pg.wait_for_timeout(300); ok("table: back at their place",await n(),[["Aria",3],["Borin",4]]); ok("errors",errs,[])
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
