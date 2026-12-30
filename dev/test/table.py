import asyncio,sys
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/game-table/"
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b))
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        cx=await br.new_context(viewport={"width":1300,"height":850}); pg=await cx.new_page(); errs=[]; ev=pg.evaluate
        cx.on("page",lambda q:q.on("pageerror",lambda e:errs.append("PV "+str(e)[:300]))); pg.on("pageerror",lambda e:errs.append(str(e)[:400])); pg.on("console",lambda m:errs.append(m.text[:300]) if m.type=="error" and "ERR_" not in m.text and "Failed" not in m.text else None)
        await pg.goto(U); await pg.wait_for_timeout(1500); await pg.screenshot(path="/tmp/gt0.png")
        ok("empty screen",await pg.locator("#empty").is_visible())
        await pg.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await pg.wait_for_timeout(700)
        ok("map added, grid read from the name",await ev("()=>{const m=M();return [m.name,Math.round(m.w/m.g.s*100)/100,Math.round(m.h/m.g.s*100)/100]}"),["cave 24x16",24,16])
        f=pg.frame_locator("#trk iframe"); fr=[x for x in pg.frames if "combat-tracker" in x.url][0]
        ok("tracker linked",await ev("()=>!!TRK&&trk.list.length"),0)
        await fr.evaluate("()=>{D.roster=[{id:'r1',name:'Mektor',ac:18,max:40,initB:1,pp:15}];ACT.partyAdd('r1');addMonster('Goblin Warrior',3);addMonster('Ogre',1);addMonster('Wolf',1);E().list.forEach((c,i)=>c.init=20-i);render();save()}"); await pg.wait_for_timeout(200)
        ok("strip shows the fight",await ev("()=>[...document.querySelectorAll('.oc b')].map(x=>x.textContent)"),["+ Mektor","+ Goblin Warrior 1","+ Goblin Warrior 2","+ Goblin Warrior 3","+ Ogre","+ Wolf"])
        await pg.click("[data-act=placeAll]"); await pg.wait_for_timeout(300)
        t=await ev("()=>{const m=M();return creatures().map(c=>({n:c.name,...m.tok[c.id],s:szOf(c)}))}")
        ok("all placed, no overlap",await ev("()=>{const m=M(),S=new Set();let n=0;creatures().forEach(c=>{const t=m.tok[c.id],z=szOf(c);for(let i=0;i<z;i++)for(let j=0;j<z;j++){S.add((t.x+i)+','+(t.y+j));n++}});return S.size===n}")); ok("monsters hidden, player not",[bool(x.get("h")) for x in t],[False]+[True]*5); ok("ogre is Large",t[4]["s"],2)
        await pg.screenshot(path="/tmp/gt1.png")
        XY=lambda name,dx=0,dy=0: ev("([n,dx,dy])=>{const c=creatures().find(c=>c.name===n),t=M().tok[c.id],z=szOf(c),r=cv.getBoundingClientRect(),[x,y]=scr(t.x+z/2+dx,t.y+z/2+dy);return [x+r.left,y+r.top]}",[name,dx,dy])
        async def dragT(name,dx,dy,shot=None):
            a=await XY(name); b=await XY(name,dx,dy); await pg.mouse.move(*a); await pg.mouse.down(); await pg.mouse.move((a[0]+b[0])/2,(a[1]+b[1])/2,steps=4); await pg.mouse.move(*b,steps=4)
            tx=await ev("()=>meas&&meas.txt"); 
            if shot: await pg.screenshot(path=shot)
            await pg.mouse.up(); return tx
        p0=await ev("()=>({...M().tok[creatures()[0].id]})"); tx=await dragT("Mektor",3,-2,"/tmp/gt2.png"); p1=await ev("()=>({...M().tok[creatures()[0].id]})"); ok("dragged 3 right 2 up, 15 ft",[p1["x"]-p0["x"],p1["y"]-p0["y"],tx],[3,-2,"15 ft"])
        await pg.click("[data-act=undo]"); ok("undo",await ev("()=>({...M().tok[creatures()[0].id]})"),p0)
        # turn
        await pg.click("[data-act=next]"); await pg.wait_for_timeout(200); ok("start",[await ev("()=>[trk.round,getC(trk.cur).name]"),await fr.evaluate("()=>E().round")],[[1,"Mektor"],1])
        await pg.click("[data-act=next]"); await pg.wait_for_timeout(200); ok("next, selected on the map",await ev("()=>getC(sel).name"),"Goblin Warrior 1")
        tx=await dragT("Goblin Warrior 1",2,0); tx2=await dragT("Goblin Warrior 1",0,5); ok("movement adds up during its turn",[tx,tx2],["10 ft · 10 of 30 this turn","25 ft · 35 of 30 this turn"])
        # HP both ways
        a=await XY("Goblin Warrior 1"); await ev("()=>{sel=null;drawUi()}"); await pg.mouse.click(*a); await pg.wait_for_timeout(100); ok("tap selects",await ev("()=>sel&&getC(sel).name"),"Goblin Warrior 1")
        await pg.fill("#hpN","4"); await pg.click("[data-act=hp][data-v=dmg]"); await pg.wait_for_timeout(200); ok("damage goes to the tracker",await fr.evaluate("()=>E().list.find(c=>c.name==='Goblin Warrior 1').hp"),6); ok("and shows here",await ev("()=>getC(sel).hp"),6)
        await pg.screenshot(path="/tmp/gt3.png"); await pg.click("[data-act=hpUndo]"); await pg.wait_for_timeout(100); ok("undo damage",await ev("()=>getC(sel).hp"),10)
        await pg.click("[data-act=conds]"); await pg.click("[data-act=cond][data-v=Prone]"); await pg.wait_for_timeout(100); ok("condition in the tracker",await fr.evaluate("()=>E().list.find(c=>c.name==='Goblin Warrior 1').cond"),{"Prone":True}); await pg.click("[data-act=conds]")
        await fr.evaluate("()=>{const c=E().list.find(c=>c.name==='Ogre');hpChange(c,40,'dmg');render();save()}"); await pg.wait_for_timeout(200); ok("a change in the tracker shows here",await ev("()=>creatures().find(c=>c.name==='Ogre').hp"),28)
        # players window
        await ev("()=>{sel=null;drawUi()}"); await pg.click("[data-act=players]"); 
        async with cx.expect_page() as pi: await pg.click("[data-act=pOpen]")
        pv=await pi.value; await pv.set_viewport_size({"width":1100,"height":740}); await pv.wait_for_timeout(2600)
        ok("players: only the player's token",await pv.evaluate("()=>pS.tokens.map(t=>t.name)"),["Mektor"]); ok("players: nothing secret sent",await pv.evaluate("()=>/Goblin|Ogre|Wolf/.test(JSON.stringify(pS))"),False)
        await pg.click("[data-act=showAll]"); await pg.wait_for_timeout(300); ok("shown",await pv.evaluate("()=>pS.tokens.length"),6); ok("no monster HP sent",await pv.evaluate("()=>pS.tokens.filter(t=>t.kind==='mon'&&(t.hpv||'hp' in t)).length"),0)
        await pv.screenshot(path="/tmp/pv1.png")
        # fog
        await pg.click("[data-act=tool][data-v=fog]"); await pg.click("#opt [data-act=fAll]"); await pg.wait_for_timeout(300)
        ok("fog hides monsters from the players",await pv.evaluate("()=>pS.tokens.map(t=>t.name)"),["Mektor"]); await pv.screenshot(path="/tmp/pv2.png")
        await pg.click("[data-act=fParty]"); await pg.wait_for_timeout(300); n=await pv.evaluate("()=>pS.tokens.length"); print("   seen after party reveal",n)
        await pg.click("[data-act=fB][data-v='1']"); a=await ev("()=>{const r=cv.getBoundingClientRect(),[x,y]=scr(10,2),[u,v]=scr(22,7);return [x+r.left,y+r.top,u+r.left,v+r.top]}"); await pg.mouse.move(a[0],a[1]); await pg.mouse.down(); await pg.mouse.move(a[2],a[3],steps=5); await pg.mouse.up(); await pg.wait_for_timeout(300)
        ok("room revealed",await ev("()=>[fogAt(11,3),fogAt(21,6),fogAt(23,15)]"),[False,False,True]); await pg.screenshot(path="/tmp/gt4.png"); await pv.screenshot(path="/tmp/pv3.png")
        await pg.click("[data-act=undo]"); await pg.wait_for_timeout(300); ok("fog undo",await ev("()=>fogAt(21,6)")); 
        # area
        await ev("()=>{const m=M(),g=creatures().filter(c=>c.kind==='mon');m.tok[creatures().find(c=>c.kind==='pc').id].x=2;g.forEach((c,i)=>{m.tok[c.id].x=12+i*2;m.tok[c.id].y=3});m.fogOn=false;save();fit()}")
        await pg.click("[data-act=tool][data-v=area]"); await pg.click("[data-act=aFt][data-v='15']"); q=await ev("()=>{const r=cv.getBoundingClientRect(),[x,y]=scr(14,4);return [x+r.left,y+r.top]}"); await pg.mouse.click(*q); await pg.wait_for_timeout(150)
        ok("sphere catches",await ev("()=>inIt(M().areas[0]).map(c=>c.name)"),["Goblin Warrior 1","Goblin Warrior 2","Goblin Warrior 3"]); await pg.screenshot(path="/tmp/gt5.png")
        await pg.fill("#aDmg","9"); await pg.locator("[data-act=aHit]").nth(1).click(); await pg.wait_for_timeout(100); ok("half damage",await ev("()=>creatures().find(c=>c.name==='Goblin Warrior 1').hp"),6)
        
        async with pg.expect_popup() as pi: await pg.click("[data-act=aSave]")
        w=await pi.value; await pg.wait_for_function("()=>twOn()&&!twPend"); await pg.wait_for_timeout(400); ok("saves window with those three",await w.evaluate("()=>[!document.getElementById('svDlg').hidden,sv.pick.size]"),[True,3]); await pg.screenshot(path="/tmp/gt6.png")
        await w.close(run_before_unload=True); await pg.wait_for_timeout(1500); fr=[x for x in pg.frames if "combat-tracker" in x.url][0]
        ok("20 ft sphere = 52 squares, 15 ft cone, 15 ft cube = 9",await ev("()=>[cellsOf({k:'sphere',x:10,y:10,ft:20}).length,cellsOf({k:'cone',x:10,y:10,a:0,ft:15}).length,cellsOf({k:'cube',x:10.5,y:10.5,ft:15}).length,cellsOf({k:'line',x:10,y:10.5,a:0,ft:30}).length]"),[52,4,9,6])
        # measure + diagonals
        ok("distances",await ev("()=>{const a=[feet(4,3),feet(4,4)];st.diag='10';a.push(feet(4,4),feet(5,2));st.diag='5';return a}"),[20,20,30,30])
        # grid box
        await pg.click("[data-act=tool][data-v=grid]"); await ev("()=>gridCols(20)"); await pg.click("[data-act=gBox][data-v='5']"); q=await ev("()=>{const r=cv.getBoundingClientRect(),z=cam.z,f=(x,y)=>[(x*70-cam.x)*z+r.left,(y*70-cam.y)*z+r.top];return [...f(10,2),...f(15,7)]}"); await pg.mouse.move(q[0],q[1]); await pg.mouse.down(); await pg.mouse.move(q[2],q[3],steps=4); await pg.mouse.up(); g=await ev("()=>M().g"); ok("grid drawn over 5 × 5 squares",[abs(g["s"]-70)<.6,min(g["ox"],70-g["ox"])<1.5,min(g["oy"],70-g["oy"])<1.5],[True]*3); await pg.screenshot(path="/tmp/gt7.png")
        # reload
        await pg.wait_for_timeout(600); await pg.reload(); await pg.wait_for_timeout(2000); ok("kept after reload",await ev("()=>[st.maps.length,Object.keys(M().tok).length,M().areas.length,!!mapImg(M()),trk.list.length]"),[1,6,1,True,6])
        # tracker tab beside
        t2=await cx.new_page(); await t2.goto("http://localhost:8765/tools/combat-tracker/"); await t2.wait_for_timeout(1000); await t2.evaluate("()=>{const c=E().list.find(c=>c.name==='Mektor');hpChange(c,7,'dmg');render();save()}"); await pg.wait_for_timeout(900); ok("a tracker in another tab updates the table",await ev("()=>creatures().find(c=>c.name==='Mektor').hp"),33)
        ok("the tracker alone still has its dock",await t2.locator("#tavernDock").is_visible()); await t2.close()
        print("errors",errs); ok("no errors",errs,[]); await cx.close()
        # ---- alone, without the tracker
        cx=await br.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:400]))
        await pg.goto(U); await pg.wait_for_timeout(1200); await pg.screenshot(path="/tmp/ph0.png")
        await pg.click("[data-act=opts]"); await pg.click("#oLink"); await pg.wait_for_timeout(100); await pg.screenshot(path="/tmp/ph1.png"); await pg.click("[data-act=close]"); ok("alone: no tracker loaded",[await pg.locator("iframe").count(),await pg.locator("#trkBtn").is_visible()],[0,False])
        await pg.click("#empty [data-act=blank]"); await pg.click("[data-act=blankGo]"); await pg.wait_for_timeout(200)
        await pg.click("[data-act=add]"); await pg.click("[data-act=addK][data-v=pc]"); await pg.fill("#nName","Aria"); await pg.fill("#nHp","22"); await pg.fill("#nIn","12"); await pg.screenshot(path="/tmp/ph2.png"); await pg.click("[data-act=addGo]")
        await pg.click("[data-act=add]"); await pg.click("[data-act=addK][data-v=mon]"); await pg.fill("#nName","Bandit"); await pg.fill("#nHp","11"); await pg.fill("#nIn","15"); await pg.fill("#nN","2"); await pg.click("[data-act=addGo]"); await pg.wait_for_timeout(150)
        ok("alone: tokens in order",await ev("()=>creatures().map(c=>[c.name,c.hp])"),[["Bandit 1",11],["Bandit 2",11],["Aria",22]])
        await pg.click("[data-act=next]"); ok("alone: turns",await ev("()=>[turnNow().r,getC(turnNow().id).name]"),[1,"Bandit 1"]); await pg.wait_for_timeout(150); await pg.screenshot(path="/tmp/ph3.png")
        await pg.fill("#hpN","20"); await pg.click("[data-act=hp][data-v=dmg]"); ok("alone: damage",await ev("()=>getC(sel).hp"),0); await pg.click("[data-act=hpUndo]"); ok("alone: undo",await ev("()=>creatures()[0].hp"),11)
        for _ in range(3): await pg.click("[data-act=next]")
        ok("alone: round 2",await ev("()=>turnNow().r"),2)
        await pg.click("[data-act=tool][data-v=area]"); await pg.wait_for_timeout(100); await pg.screenshot(path="/tmp/ph4.png"); await pg.click("[data-act=tool][data-v=fog]"); await pg.click("#opt [data-act=fAll]"); await pg.wait_for_timeout(150); await pg.screenshot(path="/tmp/ph5.png")
        await pg.click("[data-act=players]"); await pg.click("#dlg [data-act=here]"); await pg.wait_for_timeout(300); await pg.screenshot(path="/tmp/ph6.png"); ok("view here hides the tools",await pg.locator("#tools").is_visible(),False); await pg.click("#pBar [data-act=here]"); ok("back",await pg.locator("#tools").is_visible())
        ok("no sideways scroll",await ev("()=>document.documentElement.scrollWidth<=innerWidth")); ok("no errors (phone)",errs,[])
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
