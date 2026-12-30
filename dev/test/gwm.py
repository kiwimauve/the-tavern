import asyncio
from playwright.async_api import async_playwright
MK="""([feats,atk,L])=>{S=normalize(blank());S.example=false;S.name='G';S.classes=[{cls:'fighter',sub:'',level:L||8,hdUsed:0}];S.abil={str:18,dex:14,con:14,int:10,wis:10,cha:10};S.hpMax=60;S.hp=60;S.attacks=atk.map(a=>Object.assign(NEW.attacks(),{name:a[0],dmg:a[1],grip:a[2]||'',type:'slashing'},a[3]||{}));fxReset();
 const sl=featSlots();feats.forEach(f=>{const st=FEATS[f].cat==='style';const x=sl.find(s=>!S.featPick[s.key]&&(st?/style/i.test(JSON.stringify(s)):!/style|origin/i.test(JSON.stringify(s))));if(x)S.featPick[x.key]={id:f,ch:{}};else{const k='extra:'+f;S.extraFeats.push(k);S.featPick[k]={id:f,ch:{}}}});fxReset();renderLists();refresh();return featPicks().map(x=>x.pk.id)}"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await br.new_page(viewport={"width":1500,"height":1000}); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200])); R=[]
        def ok(n,a,b): R.append(a==b); print("ok " if a==b else "KO ",n,a if a==b else (a,b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500)
        await pg.evaluate("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(4000)
        rnd=lambda v:pg.evaluate("v=>{window._m=window._m||Math.random;Math.random=()=>v}",v)
        async def dmg(i,act="dmgRoll"): await pg.evaluate("([i,a])=>{fxReset();ACT[a](String(i));fxReset();refresh()}",[i,act]); return await pg.evaluate("()=>[log[0].total,log[0].det]")
        W=[["Greatsword","2d6"],["+1 Greataxe of Doom","1d12"],["Longsword","1d8"],["Longsword","1d10"],["Longbow","1d8"],["Quarterstaff","1d8"],["Dagger","1d4"],["Épée géante","2d6"],["Épée géante","2d6","h2"]]
        PB=3;ST=4
        await rnd(0.0) # all dice = 1
        print(await pg.evaluate(MK,[[],W])); ok("sans don: 1+1+4",(await dmg(0))[0],6)
        print(await pg.evaluate(MK,[["gwm"],W]))
        for i,(b,hv) in enumerate([(2,1),(1,1),(1,0),(1,0),(1,1),(1,0),(1,0),(2,0),(2,1)]): ok("GWM "+W[i][0]+" "+W[i][1],(await dmg(i))[0],b+ST+(PB if hv else 0))
        print("  ",await dmg(0)); ok("GWM critique: des doubles, pas le +PB",(await dmg(0,"critRoll"))[0],4+ST+PB)
        print("  ",await pg.inner_text("#riders")," | ",await pg.inner_text("#mas-0"))
        await pg.locator('#riders input').first.uncheck(); ok("decoche",(await dmg(0))[0],2+ST); await pg.locator('#riders input').first.check()
        # turn helper
        await pg.evaluate("()=>{ACT.initYes('now');fxReset();refresh()}")
        await pg.evaluate("()=>{ACT.turnAtk('0');fxReset();refresh()}"); ok("tour: action Attack",(await dmg(0))[0],2+ST+PB)
        await pg.evaluate("()=>{ACT.turnAtk('0');fxReset();refresh();ACT.turnBonus('gwm');fxReset();refresh();ACT.turnAtk('0');fxReset();refresh()}"); ok("tour: Hew (action bonus) sans +PB",(await dmg(0))[0],2+ST)
        await pg.evaluate("()=>{ACT.turnEndFight();fxReset();refresh()}"); ok("apres le combat",(await dmg(0))[0],2+ST+PB)
        # style
        print(await pg.evaluate(MK,[["st_gwf"],W]))
        for i,(n,two) in enumerate([(2,1),(1,1),(1,0),(1,1),(1,0),(1,1),(1,0),(2,0),(2,1)]): ok("GWF "+W[i][0]+" "+W[i][1],(await dmg(i))[0],n*(3 if two else 1)+ST)
        print("  ",await dmg(0)); ok("GWF critique",(await dmg(0,"critRoll"))[0],12+ST)
        await rnd(0.99); ok("GWF des hauts inchanges",(await dmg(0))[0],12+ST); await rnd(0.0)
        print(await pg.evaluate(MK,[["gwm","st_gwf"],W])); ok("les deux",(await dmg(0))[0],6+ST+PB); ok("les deux, niveau 17 (+6)",0,0); await pg.evaluate(MK,[["gwm","st_gwf"],W,17]); ok("  PB 6",(await dmg(0))[0],6+ST+6)
        await pg.evaluate(MK,[["gwm","st_gwf"],W]); await pg.locator("#attacks .atkEd").nth(0).click(); await pg.locator("#attacks").screenshot(path="/tmp/gw.png")
        # apres un jet GWF, les autres des restent normaux
        await dmg(0); ok("DIEMIN remis",await pg.evaluate("()=>rollExpr('2d6',1).total"),2)
        print(sum(R),"/",len(R),errs); await br.close()
asyncio.run(main())
