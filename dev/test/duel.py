import asyncio
from playwright.async_api import async_playwright
MK="""([o])=>{ACT.turnEndFight&&ACT.turnEndFight();S=normalize(blank());S.example=false;S.name='R';S.classes=o.cls.map(c=>({cls:c[0],sub:c[2]||'',level:c[1],hdUsed:0}));S.abil=Object.assign({str:14,dex:18,con:14,int:10,wis:16,cha:16},o.abil||{});S.hpMax=60;S.hp=20;
 if(o.sp){S.species=o.sp;S.speciesFor=o.sp;S.speciesEd=o.ed||'2024';S.speciesSub=o.sub||''}Object.assign(S.classCh,o.ch||{});
 S.attacks=(o.atk||[]).map(a=>Object.assign(NEW.attacks(),{name:a[0],dmg:a[1],abil:a[2]||'dex',type:a[3]||'piercing'},a[4]||{}));S.items=o.items||[];
 (o.feats||[]).forEach(f=>{const k='extra:'+f;S.extraFeats.push(k);S.featPick[k]={id:f,ch:{}}});if(o.sty!==undefined)S.sty=o.sty;if(o.eff)S.effects=o.eff.map((e,i)=>Object.assign({id:'e'+i,on:true,du:'min',q:10,left:100,fx:{}},e));fxReset();renderLists();refresh();document.getElementById('toast').hidden=true}"""
BOWS=[["Longbow","1d8"],["Shortbow","1d6"],["Light Crossbow","1d8"],["Heavy Crossbow","1d10"],["Hand Crossbow","1d6"],["Sling","1d4","dex","bludgeoning"],["Dart","1d4"],["Blowgun","1"],["Musket","1d12"],["Pistol","1d10"]]
THR=[["Dagger","1d4"],["Javelin","1d6","str"],["Handaxe","1d6","str","slashing"],["Spear","1d6","str"],["Trident","1d8","str"],["Light Hammer","1d4","str","bludgeoning"]]
MEL=[["Greatsword","2d6","str","slashing"],["Rapier","1d8"],["Longsword","1d8","str","slashing"]]
ALL=BOWS+THR+MEL; NB,NT,NM=len(BOWS),len(THR),len(MEL)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await br.new_page(viewport={"width":1500,"height":1000}); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:300])); pg.on("console",lambda m:m.type=="error" and "Failed to load" not in m.text and errs.append(m.text[:300])); R=[]
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"attendu",b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500)
        await pg.evaluate("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(4000)
        mk=lambda **o:pg.evaluate(MK,[o]); rnd=lambda *v:pg.evaluate("v=>{window._m=window._m||Math.random;let i=0;Math.random=()=>v[Math.min(i++,v.length-1)]}",list(v))
        async def dmg(i,tick=(),act="dmgRoll"): 
            return await pg.evaluate("([i,t,a])=>{t.forEach(k=>S.riders[k]=true);fxReset();ACT[a](String(i));fxReset();refresh();return [log[0].total,log[0].det]}",[i,list(tick),act])
        atk=lambda i:pg.evaluate("i=>atkBonus(S.attacks[i])",i)
        F=[["fighter",5]]; await rnd(0.0); A=ALL+[["Longsword","1d10","str","slashing"],["Truc bizarre","1d8","str"],["Fire Bolt","1d10","int","fire"]]
        has=lambda r:"(Dueling)" in r[1]
        await mk(cls=F,atk=A); b=[(await dmg(i))[0] for i in range(len(A))]
        await mk(cls=F,atk=A,feats=["st_dueling"]); r=[await dmg(i) for i in range(len(A))]; ok("Dueling +2: melee a une main (et lancees), rien d'autre",[A[i][0]+" "+A[i][1] for i in range(len(A)) if r[i][0]-b[i]==2],[a[0]+" "+a[1] for a in THR]+["Rapier 1d8","Longsword 1d8"]); ok("  les autres identiques",[r[i][0]-b[i] for i in range(len(A)) if not has(r[i])],[0]*(len(A)-8)); print("     ",r[NB+NT+1][1]," | ",await pg.inner_text("#riders"))
        ok("critique: +2 pas double",(await dmg(NB+NT+1,[],"critRoll"))[0],2+4+2)
        await pg.locator("#riders input").first.uncheck(); ok("decoche",has(await dmg(NB+NT+1)),False)
        SH={"name":"Shield","qty":1,"loc":"worn","slot":"off","arm":{"k":"S","ac":2}}; DG=lambda n:{"name":n,"qty":1,"loc":"worn","slot":"off"}
        for it,e in ((SH,True),(DG("Dagger"),False),(DG("Longbow"),True),(DG("Holy symbol"),True),(DG("Dague"),False)): await mk(cls=F,atk=A,feats=["st_dueling"],items=[it]); ok("autre main: "+it["name"],has(await dmg(NB+NT+1)),e)
        print("     ",await pg.inner_text("#riders")); await pg.locator("#riders input").first.check(); ok("  on peut forcer",has(await dmg(NB+NT+1)),True)
        await mk(cls=F,atk=[["Shortsword","1d6"],["Dagger","1d4"]],feats=["st_dueling"]); await pg.evaluate("()=>{ACT.initYes('now');fxReset();refresh();ACT.turnAtk('0');fxReset();refresh()}"); ok("tour: attaque normale",has(await dmg(0)),True); await pg.evaluate("()=>{ACT.turnAtk('0');fxReset();ACT.turnBonus('twf');fxReset();ACT.turnAtk('1');fxReset();refresh()}"); ok("tour: deuxieme arme, pas de Dueling",has(await dmg(1)),False); await pg.evaluate("()=>ACT.turnEndFight()")
        await mk(cls=F,atk=[["Longsword","1d8","str","slashing",{"grip":"m2"}],["Truc","1d8","str","slashing",{"grip":"m1"}]],feats=["st_dueling"]); ok("Weapon type choisi a la main",(has(await dmg(0)),has(await dmg(1))),(False,True))
        await mk(cls=F,atk=[["Dagger","1d4","dex","piercing",{"grip":"t"}]],feats=["st_dueling","st_thrown"]); ok("avec Thrown Weapon Fighting: +2 +2",(await dmg(0))[0],1+4+4)
        SW=await pg.evaluate("()=>Object.keys(SUBS.bard.list).find(n=>/Swords/.test(n))"); await mk(cls=[["bard",3,SW]],atk=A,ch={"c:bard:swst":"duel"}); r=await dmg(NB+NT+1); ok("Bard College of Swords, une seule fois",(r[0],r[1].count("Dueling")),(1+4+2,1))
        await mk(cls=F,atk=A); ok("sans le style: rien",await pg.evaluate("()=>classMech().riders.length"),0)
        print(sum(R),"/",len(R),errs); await br.close()
asyncio.run(main())
