import asyncio
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/combat-tracker/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,mob in (("comp",1300,1000,False),("phone",390,844,True)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
            await pg.goto(U); await pg.wait_for_timeout(1000)
            await ev("()=>{D.roster=[{id:'r1',name:'Mektor',ac:18,max:24,initB:1},{id:'r2',name:'Aria',ac:14,max:20,initB:2}];E().list=[];ACT.partyAll();addMonster('Ogre',1);E().list.forEach((c,i)=>c.init=20-i);render();save();window.C=n=>E().list.find(c=>c.name===n);window.set=(o)=>{Object.assign(C('Mektor'),{hp:24,temp:0,conc:false},o);delete C('Mektor').dead;render()}}")
            async def hit(n,k="dmg",who="Mektor"):
                i=await ev("n=>C(n).id",who); await pg.fill(f'[data-hpin="{i}"]',str(n)); await pg.click(f'[data-act={k}][data-v="{i}"]'); await pg.wait_for_timeout(60); return await ev("n=>[C(n).hp,!!C(n).dead]",who)
            ok("47 damage on 24/24: 23 left over, alive",await hit(47),[0,False]); await ev("()=>set({})"); ok("48 damage: 24 left over, dead",await hit(48),[0,True])
            ok("said in the log and the toast",await ev("()=>[log[0].det.includes('Instant death! 24 damage left over'),document.getElementById('toast').textContent.includes('Instant death')]"),[True,True]); await pg.evaluate("()=>document.getElementById('health').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(100); await pg.screenshot(path=f"/tmp/de1_{nm}.png")
            ok("tile and card say Dead",[await ev("()=>document.querySelector('#health .ht.dead').textContent.includes('Dead')"),await pg.locator("[data-act=undead]").count()],[True,1])
            await ev("()=>set({temp:10})"); ok("Temporary HP absorb first: 57 leaves 23",await hit(57),[0,False]); await ev("()=>set({temp:10})"); ok("58 leaves 24: dead",await hit(58),[0,True])
            await ev("()=>set({hp:0})"); ok("already at 0: 23 more = a failed death save",[await hit(23),await ev("()=>log[0].det.includes('1 death save failure')")],[[0,False],True]); ok("already at 0: 24 more kills",await hit(24),[0,True])
            await pg.click("[data-act=undead]"); ok("Not dead: alive at 0",await ev("()=>[C('Mektor').hp,!!C('Mektor').dead]"),[0,False])
            await ev("()=>set({hp:5})"); await hit(40); ok("healing brings back",[await hit(1,"heal"),await ev("()=>log[0].label")],[[1,False],"Mektor is back to life"])
            ok("a monster never needs it",await hit(500,who="Ogre"),[0,False]); await ev("()=>{C('Ogre').hp=68;render()}")
            await ev("()=>set({hp:3})"); x=await ev("()=>{const x=TRK.hp(C('Mektor').id,60,'dmg'),a=!!TRK.state().list.find(c=>c.name==='Mektor').dead;TRK.hpUndo(x);return [a,C('Mektor').hp,!!C('Mektor').dead]}"); ok("from the Game Table, then undo",x,[True,3,False])
            # turn window of the ogre: warning before the click, death and undo
            await ev("()=>{set({hp:4});E().round=1;E().turn=2;ACT.turnWin(C('Ogre').id);const l=log[0];rec=0}"); 
            await ev("()=>{const m=E().list.find(c=>c.kind==='mon');log.unshift({id:++logId,label:'Ogre: Greatclub',det:'',total:22,cls:'',t:Date.now(),r:{dmg:{sum:40,parts:[{type:'Bludgeoning',sum:40}]}},who:m.id});}")
            ok("warned before the click",await ev("()=>dlRow(C('Mektor'),40,'Bludgeoning','deal','1|'+C('Mektor').id,null).includes('would die at once')&&!dlRow(C('Aria'),20,'','deal','x',null).includes('would die')"))
            await ev("()=>{ACT.turnClose&&ACT.turnClose();render()}"); await hit(40); await ev("()=>{E().round=1;E().turn=2;render();ACT.next();render()}"); ok("the dead lose their turn",await ev("()=>order()[E().turn].name"),"Aria")
            await ev("()=>{const t=document.getElementById('turnDlg');t.hidden=true;ACT.partyFull();render()}"); ok("party to full HP brings back",await ev("()=>[C('Mektor').hp,!!C('Mektor').dead]"),[24,False]); await ev("()=>{ACT.partyFullUndo();render()}"); ok("and undo",await ev("()=>[C('Mektor').hp,!!C('Mektor').dead]"),[0,True])
            await ev("()=>save()"); await pg.wait_for_timeout(900); await pg.reload(); await pg.wait_for_timeout(1000); ok("kept after reload",await ev("()=>!!E().list.find(c=>c.name==='Mektor').dead")); ok("no error, no sideways scroll",[errs,await ev("()=>document.documentElement.scrollWidth<=innerWidth")],[[],True])
            # Game Table with its own tokens
            t=await cx.new_page(); terr=[]; t.on("pageerror",lambda e:terr.append(str(e)[:300])); await t.goto("http://localhost:8765/tools/game-table/"); await t.wait_for_timeout(1500); await t.evaluate("()=>{newMap({name:'x',w:1400,h:700,cols:14,bg:'#555'});addOwn({name:'Bob',kind:'pc',hp:10,max:10},1);addOwn({name:'Zed',kind:'pc',hp:10,max:10},1)}")
            g=lambda:t.evaluate("()=>{const b=M().own[0];return [b.hp,!!b.dead]}"); await t.evaluate("()=>hp(M().own[0].id,19,'dmg')"); ok("table: 19 on 10/10, alive",await g(),[0,False]); await t.evaluate("()=>hp(M().own[0].id,10,'dmg')"); ok("table: 10 more at 0, dead",await g(),[0,True]); await t.evaluate("()=>{sel=M().own[0].id;drawUi()}"); ok("Not dead on the card",await t.locator("[data-act=undead]").count(),1); await t.wait_for_timeout(100); await t.screenshot(path=f"/tmp/de2_{nm}.png"); await t.evaluate("()=>undo()"); ok("table undo",await g(),[0,False]); ok("table: no error",terr,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
