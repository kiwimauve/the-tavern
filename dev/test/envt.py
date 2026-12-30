import asyncio
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/game-table/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        cx=await br.new_context(viewport={"width":1300,"height":850}); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:400])); cx.on("page",lambda q:q.on("pageerror",lambda e:errs.append("PV "+str(e)[:300])))
        await pg.goto(U); await pg.wait_for_timeout(1200); await pg.click("[data-act=opts]"); await pg.click("#oLink"); await pg.click("[data-act=close]")
        await pg.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await pg.wait_for_timeout(500)
        S=lambda x,y: ev("([x,y])=>{const r=cv.getBoundingClientRect(),[a,b]=scr(x,y);return [a+r.left,b+r.top]}",[x,y])
        async def drag(x,y,u,v):
            a=await S(x,y); b=await S(u,v); await pg.mouse.move(*a); await pg.mouse.down(); await pg.mouse.move((a[0]+b[0])/2,(a[1]+b[1])/2,steps=3); await pg.mouse.move(*b,steps=3); await pg.mouse.up()
        async def tap(x,y): a=await S(x,y); await pg.mouse.click(*a)
        await pg.click("[data-act=tool][data-v=scene]"); await pg.wait_for_timeout(100); await pg.screenshot(path="/tmp/ev0.png")
        await pg.click("[data-act=sM][data-v=wall]"); await pg.click("[data-act=sR][data-v='1']"); await drag(1,1,8,7); await drag(10,2,22,7); ok("two rooms, 8 walls",await ev("()=>M().env.w.length"),8)
        await pg.click("[data-act=sR][data-v='']"); await drag(8,3,10,3.1); await drag(8,4,10,4); ok("lines follow the grid",await ev("()=>M().env.w.slice(-2).map(w=>[w.a,w.b])"),[[[8,3],[10,3]],[[8,4],[10,4]]])
        await pg.click("[data-act=sM][data-v=door]"); await tap(8.1,3.5); ok("door by a tap, on the edge",await ev("()=>[M().env.d[0].a,M().env.d[0].b,selE.t]"),[[8,3],[8,4],"d"]); await pg.wait_for_timeout(100); await pg.screenshot(path="/tmp/ev1.png")
        await pg.click("[data-act=desel]"); await tap(9.95,3.5); await pg.click("[data-act=desel]"); ok("second door",await ev("()=>M().env.d.length"),2)
        ok("the wall is cut where the door is",await ev("()=>envSegs(M()).filter(s=>s[0]===8&&s[2]===8).map(s=>[Math.min(s[1],s[3]),Math.max(s[1],s[3])]).sort((a,b)=>a[0]-b[0])"),[[1,3],[3,4],[4,7]])
        # tokens
        await ev("()=>{addOwn({name:'Aria',kind:'pc',hp:20,max:20},1);addOwn({name:'Orc',kind:'mon',hp:15,max:15},1);const m=M(),[a,o]=m.own;m.tok[a.id]={x:3,y:3};m.tok[o.id]={x:15,y:4};sel=null;save();drawUi()}")
        ok("no fog, no dark: orc shown",await ev("()=>scene().tokens.length"),2)
        await pg.click("[data-act=tool][data-v=scene]"); await pg.click("#sAuto"); await pg.wait_for_timeout(300)
        ok("auto: own room revealed, other room not",await ev("()=>[fogAt(2,2),fogAt(7.5,6.5),fogAt(9,3.5),fogAt(15,4)]"),[False,False,True,True]); ok("orc unknown to the players",await ev("()=>[scene().tokens.map(t=>t.name),/Orc/.test(JSON.stringify(scene()))]"),[["Aria"],False])
        ok("players: only the door they can see, no wall sent",await ev("()=>{const s=scene();return [s.env.doors.length,JSON.stringify(s).includes('\"w\":[')]}"),[1,False])
        await pg.click("[data-act=tool][data-v=move]"); await tap(8,3.5); await pg.wait_for_timeout(200); ok("a tap opens the door, the corridor shows",await ev("()=>[M().env.d[0].open,fogAt(9,3.5),fogAt(12,3.5)]"),[True,False,True])
        await ev("()=>{selE=null;M().env.d[1].lock=true;save();drawUi()}"); await tap(10,3.5); ok("locked door stays closed",await ev("()=>[!!M().env.d[1].open,document.getElementById('toast').innerText.includes('locked'),scene().env.doors.find(d=>d.id===M().env.d[1].id).lk]"),[False,True,True]); await pg.wait_for_timeout(150); await pg.screenshot(path="/tmp/ev2.png")
        await pg.click("[data-act=dL]"); await pg.click("[data-act=dO]"); await pg.wait_for_timeout(200); ok("unlocked, opened: the party sees through both doors",await ev("()=>[fogAt(12,3.5),fogAt(12,6.8),scene().tokens.length]"),[False,True,1])
        await ev("()=>{M().tok[M().own[0].id]={x:9,y:3};save()}"); await pg.wait_for_timeout(150); ok("in the doorway: orc seen",await ev("()=>scene().tokens.length"),2)
        await ev("()=>{M().tok[M().own[0].id]={x:3,y:5};save()}"); await pg.wait_for_timeout(150); ok("back in the first room: orc hidden, map stays known",await ev("()=>[scene().tokens.length,fogAt(15,4)]"),[1,False])
        # secret door
        await ev("()=>{const d=M().env.d[1];d.open=false;d.secret=true;save()}"); ok("secret door never sent",await ev("()=>scene().env.doors.length"),1); await pg.click("[data-act=desel]") if await pg.locator("#card [data-act=desel]").is_visible() else None
        await tap(10,3.5); ok("a tap on it doesn't open it",await ev("()=>[!!M().env.d[1].open,selE.t]"),[False,"d"]); await pg.click("[data-act=dS]"); ok("found",await ev("()=>scene().env.doors.length"),2); await pg.click("[data-act=desel]")
        # darkness
        await pg.click("[data-act=tool][data-v=scene]"); await pg.click("[data-act=sA][data-v=dark]"); await ev("()=>{const m=M();m.tok[m.own[0].id]={x:3,y:3};m.tok[m.own[1].id]={x:6,y:3};save()}"); await pg.wait_for_timeout(150)
        ok("dark, no light: orc 3 squares away not seen",await ev("()=>scene().tokens.length"),1)
        await ev("()=>{st.dv={aria:60};save()}"); ok("with Darkvision 60 ft: seen",await ev("()=>scene().tokens.length"),2); await ev("()=>{st.dv={};save()}")
        await pg.click("[data-act=sM][data-v=light]"); await pg.select_option("#sLk","torch"); await tap(6,5); await pg.wait_for_timeout(200); ok("torch placed",await ev("()=>[M().env.l[0].b,M().env.l[0].d,selE.t]"),[20,40,"l"]); ok("torch lights the orc",await ev("()=>scene().tokens.length"),2); await pg.wait_for_timeout(100); await pg.screenshot(path="/tmp/ev3.png")
        await pg.click("[data-act=lO]"); ok("off: dark again",await ev("()=>scene().tokens.length"),1); await pg.click("[data-act=lO]")
        await ev("()=>{M().env.d[0].open=false;save()}"); ok("light stops at the closed door",await ev("()=>{const p=visPoly(M(),6,5,8);let x=0;for(let i=0;i<p.length;i+=2)if(p[i+1]>3&&p[i+1]<4)x=Math.max(x,p[i]);return x<=8.01}")); 
        # carried torch
        await ev("()=>{selE=null;M().env.l=[];sel=M().own[0].id;save();drawUi()}"); await pg.click("[data-act=more]"); await pg.select_option("#oLight","torch"); await pg.wait_for_timeout(100); await pg.screenshot(path="/tmp/ev4.png"); await pg.click("[data-act=close]"); ok("a carried torch lights the orc",await ev("()=>scene().tokens.length"),2)
        await ev("()=>{const m=M();m.env.d[0].open=true;m.env.d[1].open=true;m.tok[m.own[0].id].x=9;m.tok[m.own[1].id]={x:13,y:3};m.env.l=[{id:'f',x:19,y:5,b:20,d:40,c:'#ff8433',k:'fire'}];sel=null;setTool('move');save();drawUi()}"); await pg.wait_for_timeout(300); await pg.screenshot(path="/tmp/ev5.png")
        async with cx.expect_page() as pi: await ev("()=>ACT.pOpen()")
        pv=await pi.value; await pv.set_viewport_size({"width":1100,"height":760}); await pv.wait_for_timeout(2200); await pv.screenshot(path="/tmp/ev6.png"); ok("players' window gets lights and doors",await pv.evaluate("()=>[pS.env.amb,pS.env.lights.length,pS.env.doors.length]"),["dark",2,2])
        # erase, undo, regrid, reload
        await pg.click("[data-act=tool][data-v=scene]"); await pg.click("[data-act=sM][data-v=erase]"); n=await ev("()=>M().env.w.length"); await tap(4,1); ok("erase one wall",await ev("()=>M().env.w.length"),n-1); await pg.click("[data-act=undo]"); ok("undo",await ev("()=>M().env.w.length"),n)
        px=await ev("()=>{const m=M(),w=m.env.w[0];return m.g.ox+w.b[0]*m.g.s}"); await ev("()=>gridCols(30)"); ok("walls stay on the picture when the grid changes",await ev("()=>{const m=M(),w=m.env.w[0];return Math.round(m.g.ox+w.b[0]*m.g.s)}"),round(px)); await pg.click("[data-act=undo]") if False else None
        await pg.wait_for_timeout(700); await pg.reload(); await pg.wait_for_timeout(1200); ok("kept after reload",await ev("()=>[M().env.w.length,M().env.d.length,M().env.amb]"),[n,2,"dark"])
        t=await ev("()=>{const m=newMap({name:'Big',w:7000,h:5000,cols:100,bg:'#555'}),e=ENV(m);for(let i=0;i<260;i++){const x=Math.floor(Math.random()*98),y=Math.floor(Math.random()*68);e.w.push({id:'w'+i,a:[x,y],b:Math.random()<.5?[x+2,y]:[x,y+2]})}e.amb='dark';e.auto=true;m.fogOn=true;for(let i=0;i<12;i++)e.l.push({id:'l'+i,x:i*8+3,y:30,b:20,d:40,c:'#fff'});for(let i=0;i<5;i++)addOwn({name:'P'+i,kind:'pc',hp:9,max:9},1);const t=performance.now();segC.k='';visK='';visNow(m);const a=performance.now()-t;const u=performance.now();draw();return [Math.round(a),Math.round(performance.now()-u),JSON.stringify(scene()).length]}"); print("   big map: sight ms, draw ms, scene size",t); ok("fast enough",t[0]<500)
        ok("errors",errs,[]); await cx.close()
        cx=await br.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True); pg=await cx.new_page(); await pg.goto(U); await pg.wait_for_timeout(1000); await pg.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await pg.wait_for_timeout(400); await pg.click("[data-act=tool][data-v=scene]"); await pg.wait_for_timeout(200); await pg.screenshot(path="/tmp/ev7.png"); await pg.click("[data-act=sM][data-v=light]"); q=await pg.evaluate("()=>{const r=cv.getBoundingClientRect(),[a,b]=scr(5,4);return [a+r.left,b+r.top]}"); await pg.mouse.click(*q); await pg.wait_for_timeout(200); await pg.screenshot(path="/tmp/ev8.png"); ok("phone: no sideways scroll",await pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth"))
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
