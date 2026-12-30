import asyncio
from playwright.async_api import async_playwright
MK="""()=>{ACT.turnReset();S=normalize(blank());S.example=false;S.name='C';S.classes=[{cls:'rogue',sub:'',level:5,hdUsed:0}];S.abil={str:12,dex:16,con:14,int:10,wis:12,cha:10};S.hpMax=40;S.hp=40;S.tools=[{name:'Lute',abil:'cha',lvl:1}];S.attacks=['Longbow','Dagger'].map(n=>Object.assign(NEW.attacks(),{name:n,abil:'dex',dmg:'1d8',type:'piercing'}));mode='norm';fxReset();renderLists();refresh()}"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else a,"" if a==b else ("expected",b))
        for nm,w,h,m in (("phone",390,844,True),("tablet",820,1180,True),("computer",1300,950,False)):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=m,has_touch=m); pg=await cx.new_page(); errs=[]; ev=pg.evaluate
            pg.on("pageerror",lambda e:errs.append(str(e)[:300])); pg.on("console",lambda m:errs.append(m.text[:300]) if m.type=="error" and "ERR_" not in m.text and "Failed" not in m.text else None)
            await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(1500)
            async def c(*k): await ev(MK); await ev("k=>{k.forEach(x=>ACT.cond(x));refresh();let n=0;window._r=window._r||Math.random;Math.random=()=>[.7,.2][n++%2]}",list(k))
            async def roll(js): 
                await ev("js=>{const n=log.length;eval(js);refresh()}",js); d=await ev("()=>[log[0].det,String(log[0].total)]"); return "fail" if d[1]=="Fail" else d[0].split(":")[0]
            async def allr(): return [await roll(x) for x in ("ACT.atk('0')","ACT.check('str')","ACT.skill('stealth')","ACT.toolRoll('0')","ACT.saveRoll('dex')","ACT.saveRoll('str')","ACT.saveRoll('wis')")]
            d,D,A,F="d20","disadvantage","advantage","fail"
            for k,e in {(): [d]*7,("poisoned",):[D]*4+[d]*3,("frightened",):[D]*4+[d]*3,("prone",):[D]+[d]*6,("blinded",):[D]+[d]*6,("grappled",):[D]+[d]*6,("restrained",):[D]+[d]*3+[D,d,d],("invisible",):[A]+[d]*6,("invisible","poisoned"):[d]+[D]*3+[d]*3,("charmed",):[d]*7,("deafened",):[d]*7}.items():
                await c(*k); ok(nm+": "+("+".join(k) or "no condition"),await allr(),e)
            for k in ("paralyzed","petrified","stunned","unconscious"):
                await c(k); ok(nm+": "+k+": STR and DEX saves fail, WIS rolls",[await roll(x) for x in ("ACT.saveRoll('dex')","ACT.saveRoll('str')","ACT.saveRoll('wis')")],[F,F,d]); n=await ev("()=>log.length"); await ev("()=>{ACT.atk('0')}"); ok("   attack: asks first",[await ev("()=>document.getElementById('askT').textContent"),await ev("()=>log.length")-n],["You can't act",0]); await ev("()=>ACT.askClose()")
            await c("incapacitated"); ok(nm+": incapacitated: saves still rolled",[await roll("ACT.saveRoll('dex')"),await roll("ACT.saveRoll('str')")],[d,d])
            # mode, exceptions, initiative, passive
            await c("poisoned"); await ev("()=>{mode='adv'}"); ok(nm+": Advantage cancels Poisoned",[await roll("ACT.skill('stealth')"),await roll("ACT.atk('0')"),await ev("()=>mode")],[d,d,"adv"]); await c("poisoned"); ok("   mode comes back after a roll",[await roll("ACT.skill('stealth')"),await ev("()=>mode")],[D,"norm"]); ok("   Passive Perception -5",await ev("()=>document.getElementById('passive').textContent"),"6")
            await ev("()=>{ACT.init()}"); ok("   initiative with Disadvantage",await ev("()=>log.some(l=>/^Initiative/.test(l.label)&&/^disadvantage/.test(l.det))")); await c("invisible","poisoned"); await ev("()=>{log.length=0;ACT.init()}"); ok("   Invisible and Poisoned cancel out",await ev("()=>/^d20/.test(log.find(l=>/^Initiative/.test(l.label)).det)"))
            await ev("()=>document.querySelectorAll('.modal').forEach(m=>m.hidden=true)"); await pg.wait_for_timeout(900); await ev("()=>document.querySelectorAll('.modal').forEach(m=>m.hidden=true)")
            await c("frightened","grappled","invisible"); await ev("()=>ACT.goto('play|#conds')"); await pg.wait_for_timeout(250); ok(nm+": the link unfolds the section",await pg.locator("#conds").is_visible()); await pg.locator('[data-condx="hid"]').check(); await pg.locator('[data-condx="grap"]').check(); ok(nm+": exceptions ticked",[await roll("ACT.atk('0')"),await roll("ACT.skill('stealth')")],[A,d]); await pg.locator('[data-condx="seen"]').check(); ok("   target can see me",await roll("ACT.atk('0')"),d); await ev("()=>{ACT.cond('frightened');ACT.cond('frightened');refresh()}"); ok("   a new Frightened starts fresh",await pg.locator('[data-condx="hid"]').is_checked(),False)
            await c("poisoned","restrained"); await pg.locator('[data-condx="on"]').uncheck(); ok(nm+": switched off",await allr(),[d]*7); await pg.locator('[data-condx="on"]').check(); ok("   and on again",(await allr())[:2],[D,D])
            await ev("()=>{(S.riders=S.riders||{})['c:rogue:sa']=true;ACT.dmgRoll('0')}"); ok("   no Sneak Attack with Disadvantage","Sneak Attack (Disadvantage)" in await ev("()=>log[0].det")); print("     ",await ev("()=>document.getElementById('condFx').innerText.replace(/\\n+/g,' | ')"))
            ok("   range and condition together",await ev("()=>{S.attacks[0].bd='l';refresh();return document.getElementById('rng-0').querySelector('.rngS').textContent}"),"Disadvantage: long range, Poisoned, Restrained")
            await ev("()=>{document.getElementById('toast').hidden=true;document.getElementById('conds').scrollIntoView({block:'start'});scrollBy(0,-170)}"); await pg.wait_for_timeout(200); await pg.screenshot(path=f"/tmp/cd_{nm}.png"); await ev("()=>{document.getElementById('condTagA').scrollIntoView({block:'center'})}"); await pg.screenshot(path=f"/tmp/ce_{nm}.png")
            await pg.locator("#condTagA .golink").first.click(); await pg.wait_for_timeout(250); ok(nm+": the note leads to the conditions",await ev("()=>{const r=document.getElementById('conds').getBoundingClientRect();return r.top>0&&r.top<innerHeight}"))
            await ev("()=>{ACT.cond('poisoned');ACT.cond('restrained');refresh()}"); ok(nm+": nothing shown without a condition",await ev("()=>['condFx','condTagA','condTagS'].map(i=>document.getElementById(i).hidden)"),[True]*3)
            await ev("()=>{ACT.cond('unconscious');refresh()}"); ok("   Unconscious also makes you Prone",await ev("()=>!!S.conditions.prone")); ok(nm+": fits",await ev("()=>document.documentElement.scrollWidth<=innerWidth")); ok(nm+": no error",errs,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
