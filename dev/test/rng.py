import asyncio,json
from playwright.async_api import async_playwright
MK="""o=>{ACT.turnEndFight&&ACT.turnEndFight();S=normalize(blank());S.example=false;S.name='R';S.classes=o.cls.map(c=>({cls:c[0],sub:c[2]||'',level:c[1],hdUsed:0}));S.abil={str:14,dex:18,con:14,int:10,wis:16,cha:16};S.hpMax=60;S.hp=60;Object.assign(S.classCh,o.ch||{});
 S.attacks=o.atk.map(a=>Object.assign(NEW.attacks(),{name:a[0],dmg:a[1],abil:a[2]||'dex',type:'piercing'},a[3]||{}));S.items=(o.items||[]).map((x,i)=>({id:'i'+i,name:x[0],qty:x[1],loc:'worn'}));
 (o.feats||[]).forEach(f=>{const k='extra:'+f;S.extraFeats.push(k);S.featPick[k]={id:f,ch:{}}});mode='norm';fxReset();renderLists();refresh();document.getElementById('toast').hidden=true}"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"expected",b))
        async def page(w,h):
            cx=await br.new_context(viewport={"width":w,"height":h},has_touch=w<1000,is_mobile=w<1000); pg=await cx.new_page(); pg.errs=[]; pg.on("pageerror",lambda e:pg.errs.append(str(e)[:300])); pg.on("console",lambda m:pg.errs.append(m.text[:200]) if m.type=="error" and "ERR_" not in m.text and "Failed to load" not in m.text else None)
            await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(1500); await pg.evaluate("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(3500); return pg
        pg=await page(1200,1000); ev=pg.evaluate
        F=[["fighter",8]]
        async def mk(**o): await ev(MK,o)
        async def tgt(**s): await ev("s=>{rngReset();if(Object.keys(s).length)Object.assign(rngSt(),s);refresh()}",s)
        async def e(i=0): return await ev("i=>{const e=rngEv(S.attacks[i]);return [e.net,e.stop?'stop':'',e.cov,e.crit]}",i)
        B=[["Longbow","1d8"],["Shortbow","1d6"],["Hand Crossbow","1d6"],["Dagger","1d4"],["Spear","1d8","str"],["Longsword","1d8","str"],["Halberd","1d10","str"]]
        await mk(cls=F,atk=B); N=["norm","",0,False]; D=["dis","",0,False]; ST=["norm","stop",0,False]
        ok("nothing set: nothing changes",[await e(i) for i in range(7)],[N]*7)
        for ft,ex in ((5,[D,D,D,N,N,N,N]),(20,[N]*7),(30,[N,N,N,D,D,N,N]),(60,[N,N,D,D,D,N,N]),(100,[N,D,D,ST,ST,N,N]),(400,[D,ST,ST,ST,ST,N,N]),(601,[ST]*5+[N,N])):
            await tgt(ft=ft); ok(f"distance {ft} ft",[await e(i) for i in range(7)],ex)
        await tgt(near=True); ok("enemy close, no distance: ranged weapons only",[(await e(i))[0] for i in range(7)],["dis","dis","dis","norm","norm","norm","norm"])
        await tgt(ft=20,near=True); ok("enemy close, target 20 ft: thrown too",[(await e(i))[0] for i in range(7)],["dis"]*5+["norm"]*2)
        await tgt(ft=5,prone=True); ok("Prone within 5 ft",[(await e(i))[0] for i in range(7)],["norm"]*3+["adv"]*4)
        await tgt(ft=20,prone=True); ok("Prone 20 ft",[(await e(i))[0] for i in range(5)],["dis"]*5)
        await tgt(ft=10,prone=True); ok("Prone 10 ft, Halberd at reach 10: Disadvantage",(await e(6))[0],"dis")
        await tgt(ft=5,para=True); ok("Paralyzed within 5 ft: Advantage + critical",[await e(i) for i in range(7)],[["adv","",0,True]]*7)
        await tgt(ft=60,para=True); ok("Paralyzed 60 ft: Advantage, no critical",await e(0),["adv","",0,False])
        await tgt(cov=5); ok("3/4 cover",await e(0),["norm","",5,False]); await tgt(cov=9); ok("total cover",await e(0),ST)
        await mk(cls=F,atk=B,feats=["sharpshooter"]); await tgt(ft=400,cov=5,near=True); ok("Sharpshooter: long, cover and close ignored",await e(0),N)
        await tgt(ft=40,cov=2); ok("Sharpshooter, thrown dagger at long range: Disadvantage, cover ignored",await e(3),D)
        await mk(cls=F,atk=B,feats=["xbowexp"]); await tgt(ft=5); ok("Crossbow Expert: crossbow only",[(await e(0))[0],(await e(2))[0]],["dis","norm"])
        await mk(cls=[["warlock",5]],atk=[["Eldritch Blast","1d10","cha"]],ch={"c:warlock:inv0":"spear"}); print("      spear:",await ev("()=>rngEv(S.attacks[0]).n"))
        SP=[["Eldritch Blast","1d10","cha"],["Fire Bolt","1d10","cha"],["Shocking Grasp","1d8","cha"],["Produce Flame","1d8","cha"]]
        await mk(cls=[["warlock",5]],atk=SP); ok("spell ranges",await ev("()=>S.attacks.map(a=>{const e=rngEv(a);return [e.k,e.n]})"),[["spell",120],["spell",120],["mspell",5],["spell",60]])
        await tgt(ft=5,near=True); ok("spells in melee",[(await e(i))[0] for i in range(4)],["dis","dis","norm","dis"])
        await mk(cls=[["warlock",5]],atk=SP,feats=["spellsniper"]); await tgt(ft=170,near=True,cov=5); ok("Spell Sniper: +60 ft, cover and close ignored",await e(1),N)
        # rolls
        await mk(cls=F,atk=B,feats=["st_thrown","st_archery"],items=[["Dagger",2],["Spear",1]]); await ev("()=>{let n=0;Math.random=()=>[.7,.2][n++%2]}")
        T=lambda:ev("()=>log[0].det"); btn=lambda i:ev("i=>[document.getElementById('atk-'+i).textContent,document.getElementById('dmg-'+i).textContent]",i)
        ok("buttons at start",[await btn(3),await btn(4)],[["Attack +7","Damage 1d4 +4"],["Attack +5","Damage 1d8 +2"]])
        C=lambda i,k:pg.locator(f'#rng-{i} [data-v="{i}|{k}"]').click()
        ok("throw buttons",await pg.locator("#rng-3 .seg button").all_inner_texts(),["Melee","Throw 20 ft","Throw 60 ft"]); ok("bow buttons",await pg.locator("#rng-0 .seg button").all_inner_texts(),["5 ft","150 ft","600 ft"])
        await C(3,"n"); await C(4,"l"); ok("thrown: +2 style; Spear 1d6 and Disadvantage",[await btn(3),await btn(4)],[["Attack +7","Damage 1d4 +6"],["Attack +5 · Dis.","Damage 1d6 +4"]])
        await pg.click("#atk-4"); print("     ",await T()); ok("roll with Disadvantage",("disadvantage: 15 and 5" in await T(),"Disadvantage: long range" in await T(),await ev("()=>mode")),(True,True,"norm"))
        ok("spear thrown: none in hand",(await pg.locator("#rng-4").inner_text()).split("\n")[-2:] if False else ("0 of 1 in hand" in await pg.locator("#rng-4").inner_text(),"None in hand" in await pg.locator("#rng-4").inner_text()),(True,True))
        n0=await ev("()=>log.length"); await pg.click("#atk-4"); ok("no weapon: asks first",[await ev("()=>document.getElementById('askT').textContent"),await ev("()=>log.length")-n0],["None in hand",0]); await pg.click('#askDlg [data-v="p"]'); ok("picked up"," 1 of 1" in " "+await pg.locator("#rng-4 .rngQ").inner_text(),True)
        await pg.click("#atk-3"); await pg.click("#atk-3"); ok("two daggers thrown",await ev("()=>S.items[0].out"),2); await pg.click("#rng-3 .rngQ button"); print("     ",(await pg.locator("#askDlg").inner_text()).replace("\n"," | ")); await pg.click('#askDlg [data-v="1"]'); ok("one picked up",await pg.locator("#rng-3 .rngQ b").inner_text(),"1"); await pg.click("#rng-3 .rngQ button"); await pg.click('#askDlg [data-v="lost"]'); ok("lost: inventory goes down",await ev("()=>[S.items[0].qty,S.items[0].out]"),[1,0])
        await C(3,"c"); await pg.click("#atk-3"); ok("melee: nothing thrown",[await ev("()=>num(S.items[0].out)"),await btn(3)],[0,["Attack +7","Damage 1d4 +4"]])
        await C(3,"c"); ok("second tap clears it",await ev("()=>S.attacks[3].bd===undefined"),True)
        await tgt(ft=700); await pg.click("#atk-0"); ok("out of range asks",await ev("()=>document.getElementById('askT').textContent"),"Out of range"); await pg.click('#askDlg [data-v="y"]'); ok("roll anyway works",(await ev("()=>log[0].label")),"Attack: Longbow")
        await tgt(ft=5,para=True); await pg.click("#dmg-5"); ok("damage is critical within 5 ft",(await ev("()=>log[0].label")),"Critical damage: Longsword")
        # advantage button cancels
        await tgt(ft=400); await pg.click('.bar [data-act="mode"][data-v="adv"]'); await pg.click("#atk-0"); ok("Advantage cancels long range",(await T()).startswith("d20: "),True)
        # sneak attack
        await mk(cls=[["rogue",5]],atk=[["Shortbow","1d6"]]); await ev("()=>{(S.riders=S.riders||{})['c:rogue:sa']=true;refresh()}"); await tgt(ft=100); await pg.click("#dmg-0"); print("     ",await T()); ok("no Sneak Attack with Disadvantage","not added with this attack: Sneak Attack (Disadvantage)" in await T(),True); await tgt(ft=60); await pg.click("#dmg-0"); ok("Sneak Attack at normal range","3d6" in await T(),True)
        await ev("()=>{ACT.initYes('now');refresh()}"); await tgt(ft=100); await ev("()=>{document.querySelector('#turnPanel [data-act=turnBonus][data-v=aim]').click()}"); await ev("()=>ACT.turnAtk('0')"); ok("Steady Aim: applied, cancels long range",("Advantage: Steady Aim" in await T(),(await T()).startswith("d20: ")),(True,True)); await ev("()=>{S.riders['c:rogue:sa']=true;ACT.dmgRoll('0')}"); ok("  Sneak Attack allowed then","3d6" in await T(),True); await ev("()=>ACT.turnAtk('0')") ; await ev("()=>ACT.atk('0')"); ok("  only one attack",(await T()).startswith("disadvantage"),True)
        # beasts, unarmed, returning, custom range
        await mk(cls=F,atk=[["Dagger","1d4","dex",{"ret":True}],["Zorg gun","1d8","dex",{"grip":"r","rng":"40/90"}],["Boomerang","1d4","dex",{"grip":"t","rng":"60/120"}]],items=[["Dagger",1]]); await C(0,"n"); await pg.click("#atk-0"); ok("returning weapon isn't counted",await ev("()=>num(S.items[0].out)"),0); await tgt(ft=80); ok("typed range",[(await e(1))[0],(await e(2))[0]],["dis","dis"]); await ev("()=>{ACT.turnReset();ACT.turnStart();ACT.turnAtk('ua')}"); ok("unarmed ok",(await ev("()=>log[0].label"))[:7],"Attack:")
        await ev("()=>{rngSt().ft=80}"); ok("save keeps it",await ev("()=>{const x=normalize(JSON.parse(JSON.stringify(S)));return x.rng.ft}"),80); await ev("()=>ACT.turnReset()"); ok("end of the fight clears it",await ev("()=>S.rng===undefined"),True)
        ok("no error",pg.errs,[]); await pg.context.close()
        for nm,w,h in (("phone",390,844),("tablet",820,1180)):
            pg=await page(w,h); ev=pg.evaluate; await ev(MK,{"cls":F,"atk":B,"items":[["Dagger",3]]}); await ev("()=>{S.attacks[3].bd='n';S.items[0].out=1;refresh();document.getElementById('rngBar').scrollIntoView()}"); await pg.wait_for_timeout(200); await pg.screenshot(path=f"/tmp/rg1_{nm}.png")
            await pg.locator("#rngBar button").click(); await pg.fill("#rngFt","60"); await pg.locator('[data-act="rngCov"][data-v="2"]').click(); await pg.locator('[data-rng="near"]').check(); await pg.wait_for_timeout(150); await pg.screenshot(path=f"/tmp/rg2_{nm}.png")
            ok(nm+": typing keeps the field, result live",[await pg.input_value("#rngFt"),await ev("()=>[S.rng.ft,S.rng.cov,S.rng.near]")],["60",[60,2,True]]); await pg.locator('#rngDlg .btn-accent').click()
            await ev("()=>{ACT.turnReset();S.attacks[3].bd='l';ACT.turnStart();refresh()}"); await pg.wait_for_timeout(400); await pg.screenshot(path=f"/tmp/rg3_{nm}.png")
            await pg.locator('#turnPanel [data-act="rngB"][data-v="3|n"]').click(); await pg.wait_for_timeout(100); ok(nm+": turn helper buttons",[await ev("()=>S.attacks[3].bd"),await pg.locator('#turnPanel [data-v="3|n"]').get_attribute("aria-pressed")],["n","true"]); await pg.locator('#turnPanel [data-act="turnAtk"][data-v="3"]').click(); ok(nm+": thrown from the turn helper",await ev("()=>S.items[0].out"),2)
            ok(nm+": fits",await ev("()=>document.documentElement.scrollWidth<=innerWidth"),True); ok(nm+": no error",pg.errs,[]); await pg.context.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
