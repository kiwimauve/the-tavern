import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:400],"" if a==b else ("expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h in (("comp",1300,1000),("phone",390,844)):
            cx=await br.new_context(viewport={"width":w,"height":h}); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300])); await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(900); await pg.click("[data-soc=view][data-v=social]")
            if nm=="comp":
                for k,v in (await ev("()=>Object.fromEntries(Object.keys(RACE).map(k=>[k,Array.from({length:14},(_,i)=>rndName(k,i%2===1))]))")).items(): print("  ",k+":",", ".join(v))
                ok("5000 names per race: well formed, varied",await ev("()=>Object.keys(RACE).map(k=>{const S=new Set();let bad=0,ex=0;for(let i=0;i<5000;i++){const x=rndName(k,i%2);S.add(x);if(!/^[A-Z][a-z]{2,}( [A-Za-z][A-Za-z -]+)?$/.test(x)||/(.)\\1\\1/i.test(x)||x.length>32||/undefined/.test(x)||/nig[aeg]|fag|cunt|cum|anus|tits|dick|cock|rape|slut|kike|coon|gook|penis|shit|fuck|piss|nazi|whore/i.test(x)){bad++;ex=x}}return [k,bad,S.size>300,ex]}).filter(x=>x[1]||!x[2])"),[])
            await pg.click("[data-soc=rnd]"); await pg.select_option("#rnJ","Innkeeper"); await pg.select_option("#rnR","Dwarf"); await pg.screenshot(path=f"/tmp/rn1_{nm}.png"); await pg.click("[data-soc=rnGo]"); n=await ev("()=>npcNow()"); ok("dwarf innkeeper",[n["race"],n["job"],n["ab"],bool(n["name"] and n["want"] and n["fear"] and n["role"] and n["know"][0]["t"])],["Dwarf","Innkeeper",[11,10,12,11,13,14],True]); ok("stat block",await ev("()=>{const m=BYNAME[npcKey.get(sc.id)];return [m.t,m.sen]}"),["Medium Humanoid (Dwarf), Neutral","Darkvision 120 ft.; Passive Perception 11"]); await ev("()=>{$('toast').hidden=true}"); await pg.screenshot(path=f"/tmp/rn2_{nm}.png")
            await pg.click("[data-soc=rnN]"); b=await ev("()=>npcNow().name"); ok("another name, same race",[b!=n["name"],await ev("()=>npcNow().race")],[True,"Dwarf"]); await pg.click("#toast [data-soc=undo]"); ok("undo",await ev("()=>npcNow().name"),n["name"])
            await pg.select_option("#snRace","Gnome"); ok("race changed: Small",await ev("()=>BYNAME[npcKey.get(sc.id)].t"),"Small Humanoid (Gnome), Neutral")
            await ev("()=>{sc.id=null;socDraw()}"); await pg.click("[data-soc=rnd]"); ok("last choice kept",[await pg.input_value("#rnJ"),await pg.input_value("#rnR")],["Innkeeper","Dwarf"]); await pg.select_option("#rnJ","Guard"); await pg.select_option("#rnR","Goliath"); await pg.click("[data-soc=rnGo]"); ok("official block with the race",await ev("()=>{const m=BYNAME[npcKey.get(sc.id)];return [m.ac,m.t,attacksOf(m).length]}"),["16","Medium Humanoid (Goliath), Neutral",1])
            await ev("()=>{sc.rn=['',''];for(let i=0;i<60;i++){SOC.rnd();SOC.rnGo()}}"); ok("sixty surprises: all complete, no name twice",await ev("()=>{const L=npcs();return [L.length,new Set(L.map(n=>n.name)).size,L.every(n=>n.race&&n.job&&attacksOf(BYNAME[npcKey.get(n.id)]).length)]}"),[62,62,True])
            await pg.click("[data-soc=fight]"); ok("joins the fight",await ev("()=>{const c=E().list.at(-1);return c.max>0&&!!BYNAME[c.ref]}")); ok("fits",await ev("()=>document.documentElement.scrollWidth<=innerWidth")); ok("errors",errs,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
