import asyncio
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/game-table/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,mob in (("comp",1300,850,False),("phone",390,844,True)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:400]))
            await pg.goto(U); await pg.wait_for_timeout(1000); await pg.click("[data-act=opts]"); await pg.click("#oLink"); await pg.click("[data-act=close]")
            await ev("()=>{newMap({name:'x',w:1400,h:840,cols:20,bg:'#6d6353'});addOwn({name:'Aria',kind:'pc',hp:30,max:30},1);addOwn({name:'Bob',kind:'pc',hp:20,max:20},1);const m=M();m.own[0].pp=16;m.own[1].pp=10;m.tok[m.own[0].id]={x:1,y:3};m.tok[m.own[1].id]={x:1,y:6};sel=null;m.g.show=true;save();drawUi();fit()}"); await pg.wait_for_timeout(200)
            S=lambda x,y: ev("([x,y])=>{const r=cv.getBoundingClientRect(),[a,b]=scr(x,y);return [a+r.left,b+r.top]}",[x,y])
            async def drag(x,y,u,v):
                a=await S(x,y); b=await S(u,v); await pg.mouse.move(*a); await pg.mouse.down(); await pg.mouse.move((a[0]+b[0])/2,(a[1]+b[1])/2,steps=3); await pg.mouse.move(*b,steps=3); await pg.mouse.up()
            async def tap(x,y): a=await S(x,y); await pg.mouse.click(*a); await pg.wait_for_timeout(40)
            tool=lambda v: pg.click(f"[data-act=tool][data-v={v}]"); mode=lambda v: pg.click(f"[data-act=sM][data-v={v}]")
            await tool("scene"); await pg.wait_for_timeout(80); await pg.screenshot(path=f"/tmp/st0_{nm}.png")
            await mode("rough"); await drag(3.5,3.5,5.5,3.5); ok("three squares of difficult terrain",await ev("()=>M().env.r"),["3,3","4,3","5,3"]); await drag(5.5,3.5,5.6,3.6); ok("start on one to erase",await ev("()=>M().env.r"),["3,3","4,3"])
            ok("cost: 6 squares, 2 difficult",await ev("()=>[moveFt(getC(M().own[0].id),{x:1,y:3},{x:7,y:3}),moveFt(getC(M().own[0].id),{x:1,y:5},{x:7,y:5})]"),[40,30])
            await ev("()=>{M().tok[M().own[0].id].nr=true}"); ok("flying: no extra",await ev("()=>moveFt(getC(M().own[0].id),{x:1,y:3},{x:7,y:3})"),30); await ev("()=>{delete M().tok[M().own[0].id].nr}")
            await tool("measure"); a=await S(1.5,3.5); b=await S(6.5,3.5); await pg.mouse.move(*a); await pg.mouse.down(); await pg.mouse.move(*b,steps=4); ok("measure",await ev("()=>meas.txt"),"25 ft · 35 ft on foot"); await pg.mouse.up()
            # traps
            await tool("scene"); await mode("trap"); await tap(8.5,3.5); ok("pit placed, 10 ft, hidden",await ev("()=>{const t=M().env.t[0];return [t.n,t.x,t.y,t.w,t.h,t.st,t.dmg,t.fs,t.fd,t.cond]}"),["Hidden Pit",8,3,2,2,"hid","1d6","Investigation",15,"Prone"]); await pg.wait_for_timeout(80); await pg.screenshot(path=f"/tmp/st1_{nm}.png")
            ok("players know nothing of it",await ev("()=>/Pit|trap/i.test(JSON.stringify(scene()).replace('\"traps\":[]',''))"),False)
            await pg.click("[data-act=desel]"); await pg.select_option("#sTk","roof"); await pg.select_option("#sTl","1"); await drag(12.5,6.5,14.5,8.5); ok("roof, levels 5-10, drawn 3 x 3",await ev("()=>{const t=M().env.t[1];return [t.x,t.y,t.w,t.h,t.sv,t.dc,t.dmg,t.half]}"),[12,6,3,3,"DEX",15,"4d10",True])
            t=await pg.inner_text("#card"); ok("passive Perception against DC 11",["Aria 16 notices" in t,"Bob 10 notices" in t,"Bob 10" in t],[True,False,True]); await pg.click("[data-act=desel]")
            await tool("move"); await drag(1.5,3.5,8.5,3.5) if False else await drag(1.5,3.5,9.5,3.5); await pg.wait_for_timeout(80)
            ok("Aria steps on the pit: the DM is told",["Aria steps on it" in await pg.inner_text("#card"),await ev("()=>M().env.t[0].st")],[True,"hid"]); await pg.screenshot(path=f"/tmp/st2_{nm}.png")
            await pg.click("[data-act=trGo]"); ok("gone off, players see the hole",await ev("()=>[M().env.t[0].st,scene().env.traps.map(t=>[t.n,t.st,t.hole]),trapIn(M().env.t[0]).map(c=>c.name)]"),["sprung",[["Hidden Pit","sprung",True]],["Aria"]])
            await pg.click("[data-act=trHit]"); q=await ev("()=>[M().own[0].hp,num(document.getElementById('trD').value),!!M().own[0].cond.Prone]"); ok("damage rolled and taken, Prone",[q[0]==30-q[1],1<=q[1]<=6,q[2]],[True,True,True]); await pg.wait_for_timeout(80); await pg.screenshot(path=f"/tmp/st3_{nm}.png"); await pg.click("#card [data-act=desel]")
            # roof with saves
            await ev("()=>{const m=M();m.tok[m.own[1].id]={x:10,y:7};m.tok[m.own[0].id]={x:11,y:7};save()}"); await drag(11.5,7.5,13.5,7.5); await pg.wait_for_timeout(60); await pg.click("[data-act=trGo]"); ok("the rubble is difficult terrain",await ev("()=>M().env.r.length"),11)
            await pg.select_option("#trAdd",label="Bob"); await pg.fill("#trD","15"); await pg.click("[data-act=trHit][data-v$='|s']"); hp=await ev("()=>M().own.map(c=>c.hp)"); await pg.locator("[data-act=trHit][data-v$='|f']").first.click(); hp2=await ev("()=>M().own.map(c=>c.hp)"); ok("half when saved (7), full when failed (15)",sorted([q[0]-hp2[0],20-hp2[1]]),[7,15]); await pg.click("#card [data-act=desel]")
            await ev("()=>fit()"); await pg.wait_for_timeout(80)
            # objects
            await tool("scene"); await mode("obj"); await tap(3.5,8.5); await pg.fill("#ef_txt","50 gp and a silver key"); await pg.click("#card [data-act=oLk]"); ok("typed then a click: text kept, locked",await ev("()=>[M().env.o[0].txt,M().env.o[0].lock]"),["50 gp and a silver key",True]); await pg.wait_for_timeout(330)
            ok("the text stays with the DM",await ev("()=>[/silver/.test(JSON.stringify(scene())),scene().env.objs[0].k]"),[False,"chest"]); await pg.screenshot(path=f"/tmp/st4_{nm}.png")
            await pg.click("#card [data-act=oLk]"); await pg.click("#card [data-act=desel]"); await mode("trap"); await pg.select_option("#sTl","0"); await pg.select_option("#sTk","needle"); await tap(3.5,8.5); await pg.click("#card [data-act=desel]"); await tool("move"); await tap(3.5,8.5); await pg.click("[data-act=oGo]"); await pg.wait_for_timeout(60)
            ok("opening the trapped chest warns the DM",["opens the chest" in await pg.inner_text("#card"),await ev("()=>[M().env.o[0].open,/silver/.test(JSON.stringify(scene()))]")],[True,[True,True]]); await pg.click("[data-act=trNo]"); await pg.click("#card [data-act=desel]")
            # lever + door
            await tool("scene"); await mode("door"); await tap(16.95,3.5); await pg.click("#card [data-act=dS]"); await pg.click("#card [data-act=desel]"); await mode("obj"); await pg.select_option("#sOk","lever"); await tap(18.5,8.5); await pg.click("[data-act=oLinkD]"); await tap(17,3.5); await pg.wait_for_timeout(60); ok("lever linked",await ev("()=>M().env.o[1].link[0]===M().env.d[0].id")); await pg.click("[data-act=oGo]"); ok("the lever opens the secret door",await ev("()=>[M().env.d[0].open,M().env.d[0].secret]"),[True,False]); await pg.click("#card [data-act=desel]")
            # notes
            await tool("scene"); await mode("note"); await tap(6.5,9.5); await pg.click("#ef_txt"); await pg.keyboard.type("Zorg waits behind the door",delay=4); await ev("()=>drawUi()"); await pg.keyboard.type("!"); ok("note typed, cursor kept, never sent",await ev("()=>[M().env.n[0].txt,M().env.n[0].l,/Zorg/.test(JSON.stringify(scene()))]"),["Zorg waits behind the door!","1",False]); await pg.click("#card [data-act=desel]")
            await pg.wait_for_timeout(330); ok("undo what was typed",await ev("()=>{undo();return M().env.n[0].txt}"),""); await ev("()=>{M().env.n[0].txt='Zorg';save()}")
            await pg.screenshot(path=f"/tmp/st5_{nm}.png")
            # erase, undo, regrid
            n=await ev("()=>M().env.r.length"); await mode("erase"); await tap(3.5,3.5); ok("erase a square, then undo",[await ev("()=>M().env.r.length"),await ev("()=>{undo();return M().env.r.length}")],[n-1,n])
            ok("finer grid keeps the place",await ev("()=>{gridCols(40);const t=M().env.t[0],o=M().env.o[0];return [t.x,t.y,t.w,t.h,o.x,o.w,M().env.r.length]}"),[16,6,4,4,6,2,44]); await ev("()=>{gridCols(20)}"); ok("and back",await ev("()=>{const t=M().env.t[0];return [t.x,t.w,M().env.r.length]}"),[8,2,11])
            # area as difficult terrain
            await ev("()=>{const m=M();m.areas.push({id:'q',k:'cube',ft:20,x:10,y:3,a:0,c:'#48a'});sel=null;selArea='q';tool='move';drawUi()}"); await pg.click("[data-act=aRough]"); ok("an area counts as difficult terrain",await ev("()=>roughSet(M()).has('9,2')"))
            await ev("()=>{sel=selArea=null;setHere(true)}"); await pg.wait_for_timeout(250); await pg.screenshot(path=f"/tmp/st6_{nm}.png"); await ev("()=>setHere(false)")
            await pg.wait_for_timeout(500); await pg.reload(); await pg.wait_for_timeout(1000); ok("kept after reload",await ev("()=>['r','t','o','n'].map(k=>M().env[k].length)"),[11,3,2,1]); ok("no error",errs,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
