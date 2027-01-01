# deux fenetres ecrivent le meme combat au meme moment : rien ne se perd. python3 twowin.py [adresse]
import asyncio,sys
from playwright.async_api import async_playwright
B=sys.argv[1] if len(sys.argv)>1 else "http://localhost:8765/"; R=[]
def ok(n,v,e=True): R.append(v==e); print("ok " if v==e else "KO ",n,"" if v==e else (v,"expected",e))
OTHER="""(f,dt)=>{const old=localStorage.getItem(KEY),o=JSON.parse(old);f(o,o.encs[o.cur]);o.updated=Date.now()+dt;const nw=JSON.stringify(o);localStorage.setItem(KEY,nw);dispatchEvent(new StorageEvent('storage',{key:KEY,oldValue:old,newValue:nw}))}"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); cx=await br.new_context(viewport={"width":1300,"height":850}); pg=await cx.new_page(); er=[]; pg.on("pageerror",lambda e:er.append(str(e)[:200])); d=pg.evaluate
        async def fresh():
            await d("()=>{localStorage.clear()}"); await pg.reload(); await pg.wait_for_timeout(700); await d("()=>{D.popup=false;addMonster('Goblin Warrior',2);addMonster('Wolf',1);E().list.forEach((c,i)=>c.init=20-i);ACT.next();ACT.next();render();save()}"); await pg.wait_for_timeout(120); await d("()=>{window.oth="+OTHER+"}")
        await pg.goto(B+"tools/combat-tracker/"); await pg.wait_for_timeout(700)
        await fresh(); await d("()=>{ACT.endCombat();render();save();oth((o,e)=>{e.list[0].cond={Blinded:true}},5)}"); await pg.wait_for_timeout(200)
        ok("End pressed while the other window saves: the fight stays ended, the condition arrives",await d("()=>[E().round,E().turn,!!E().list[0].cond.Blinded]"),[0,-1,True]); ok("   and it is saved",await d("()=>{const o=JSON.parse(localStorage.getItem(KEY)),e=o.encs[o.cur];return [e.round,!!e.list[0].cond.Blinded]}"),[0,True])
        await fresh(); await d("()=>{E().list[1].hp=3;render();save();oth((o,e)=>{e.list[0].hp=4;e.list.push({...e.list[2],id:'nw1',name:'Late Wolf'})},5)}"); await pg.wait_for_timeout(200)
        ok("damage in both windows, a creature added in the other",await d("()=>[E().list.find(c=>c.name.endsWith('1')).hp,E().list.find(c=>c.name.endsWith('2')).hp,E().list.length]"),[4,3,4])
        await fresh(); await d("()=>{window.kid=E().list[2].id;E().list.splice(2,1);render();save();oth((o,e)=>{e.list[2].hp=1},5)}"); await pg.wait_for_timeout(200); ok("a creature removed here does not come back",await d("()=>E().list.some(c=>c.id===kid)"),False)
        await fresh(); await d("()=>{const old=localStorage.getItem(KEY),o=JSON.parse(old);o.encs[o.cur].list[0].hp=2;o.updated=Date.now();E().list[1].hp=5;saveNow();D.updated=o.updated+1;dispatchEvent(new StorageEvent('storage',{key:KEY,oldValue:old,newValue:JSON.stringify(o)}))}"); await pg.wait_for_timeout(200)
        ok("the other window saved just before us: its change is kept too",await d("()=>[E().list[0].hp,E().list[1].hp]"),[2,5])
        await fresh(); await d("()=>oth((o,e)=>{e.list[0].hp=6;e.round=5},5)"); await pg.wait_for_timeout(100); ok("nothing waiting here: the other window's fight is taken as it is",await d("()=>[E().list[0].hp,E().round,saveT]"),[6,5,0])
        # two real windows at once
        await fresh(); q=await cx.new_page(); q.on("pageerror",lambda e:er.append(str(e)[:200])); await q.goto(B+"tools/combat-tracker/"); await q.wait_for_timeout(900); bad=[]
        for i in range(40):
            await asyncio.gather(d("n=>{E().list[0].hp=n;E().note1=n;render();save()}",i+1),q.evaluate("n=>{E().list[1].hp=n;render();save()}",i+1)); await asyncio.sleep(.25)
            a,b=[await z.evaluate("()=>[E().list[0].hp,E().list[1].hp]") for z in (pg,q)]
            if a!=[i+1,i+1] or b!=a: bad.append((i,a,b))
        ok("40 changes at the same moment in two real windows: none lost, both windows agree",bad[:4],[]); ok("no error",er,[]); print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
