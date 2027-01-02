# the DM ends a fight by hand while creatures are still standing: tracker, turn window, Game Table (linked, and with its own tokens)
import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else (a,"expected",b),flush=True)
B="http://localhost:8765/tools/"
SET="()=>{const e=E();e.list=[{id:'p',name:'Aria',kind:'pc',ac:14,hp:9,max:20,init:15,cond:{Prone:true}},{id:'a',name:'Goblin',kind:'mon',ref:BEST.find(m=>/Goblin/.test(m.n)).n,ac:15,hp:7,max:10,init:12,cond:{},xatk:[{n:'Rock',b:3,t:'1d4'}]},{id:'b',name:'Wolf',kind:'mon',ref:'Wolf',ac:12,hp:0,max:11,init:8,cond:{}}];e.round=0;e.turn=-1;render();save()}"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h in (("computer",1400,950),("tablet",820,1180)):
            print(nm); E=[]; cx=await br.new_context(viewport={"width":w,"height":h}); pg=await cx.new_page(); ev=pg.evaluate; pg.on("pageerror",lambda e:E.append(str(e)[:300])); await pg.goto(B+"combat-tracker/"); await pg.wait_for_timeout(900); await ev(SET)
            vis=lambda s:pg.locator(s).first.is_visible(); ok("no fight: no button",await vis("#endBtn"),False); await ev("()=>{D.popup=false;$('popOn').checked=false}"); await pg.click("#nextBtn"); await pg.click("#nextBtn"); ok("fight on: the button shows",[await ev("()=>[E().round,order()[E().turn].name]"),await vis("#endBtn")],[[1,"Goblin"],True]); await pg.screenshot(path=f"/tmp/ef1_{nm}.png")
            await pg.click("#endBtn"); t=await pg.inner_text("#toast"); ok("ended with a goblin standing",[await ev("()=>[E().round,E().list.length,E().list.map(c=>c.hp),!!E().list[0].cond.Prone]"),"1 creature still standing" in t],[[0,3,[9,7,0],True],True]); ok("   start button is back",[await pg.inner_text("#nextBtn"),await vis("#endBtn")],["Start combat",False])
            await pg.click("[data-act=endUndo]"); ok("Undo: same round, same turn, custom attack back",await ev("()=>[E().round,order()[E().turn].name,E().list.find(c=>c.id==='a').xatk.length]"),[1,"Goblin",1])
            await ev("()=>{D.popup=true}"); await pg.click("#nextBtn"); await pg.wait_for_timeout(150); ok("turn window: End fight",await vis("#turnBox [data-act=endCombat]")); await pg.screenshot(path=f"/tmp/ef2_{nm}.png"); await pg.click("#turnBox [data-act=endCombat]"); ok("   closes and ends",[await vis("#turnDlg"),await ev("()=>E().round")],[False,0]); await pg.wait_for_timeout(500); await pg.reload(); await pg.wait_for_timeout(900); ok("   still over after a reload",await ev("()=>[E().round,E().list.length]"),[0,3]); ok("no sideways scroll",await ev("()=>document.documentElement.scrollWidth<=innerWidth"))
            # Game Table, linked
            g=await cx.new_page(); gv=g.evaluate; g.on("pageerror",lambda e:E.append("table "+str(e)[:300])); await g.goto(B+"game-table/"); await g.wait_for_timeout(1500); await gv("()=>newMap({name:'X',w:1400,h:1000,cols:20,bg:'#555'})"); await g.wait_for_timeout(600); await gv("()=>{trkOpen&&0}") if 0 else None
            lk=await gv("()=>linked()"); ok("table: uses the tracker's fight",lk); ok("   no fight: no button",await g.locator("#strip [data-act=endFight]").count(),0); await g.click("#strip [data-act=next]"); await g.wait_for_timeout(500); ok("   fight on",[await gv("()=>turnNow().r"),await g.locator("#strip [data-act=endFight]").count()],[1,1]); await g.screenshot(path=f"/tmp/ef3_{nm}.png"); cur=await gv("()=>turnNow().id")
            await g.click("#strip [data-act=endFight]"); await g.wait_for_timeout(400); ok("   ended, tokens kept",[await gv("()=>turnNow().r"),await gv("()=>creatures().length"),"Fight over" in await g.inner_text("#toast")],[0,3,True]); await g.click("#toast [data-act=endFightU]"); await g.wait_for_timeout(400); ok("   Undo",await gv("()=>[turnNow().r,turnNow().id]"),[1,cur])
            # its own tokens
            await gv("()=>{st.link=false;save();addOwn({name:'Bo',kind:'pc',hp:5,max:5,init:9},1);addOwn({name:'Orc',kind:'mon',hp:5,max:5,init:3},1);save();drawUi()}"); await g.click("#strip [data-act=next]"); await g.click("#strip [data-act=next]"); q=await gv("()=>turnNow()"); await g.click("#strip [data-act=endFight]"); ok("own tokens: ended",[await gv("()=>turnNow().r"),"1 creature still standing" in await g.inner_text("#toast")],[0,True]); await g.click("#toast [data-act=endFightU]"); ok("   Undo",await gv("()=>turnNow()"),q); ok("no sideways scroll",await gv("()=>document.documentElement.scrollWidth<=innerWidth"))
            ok("errors",E,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
