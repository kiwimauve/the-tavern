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
        F=[["fighter",5]]; PB=3
        await rnd(0.0)
        # 1. base
        await mk(cls=F,atk=ALL); ok("base: +7 a l'arc, 1+4",(await atk(0),(await dmg(0))[0]),(7,5)); ok("toutes les armes reconnues",await pg.evaluate("()=>S.attacks.filter(a=>!atkProps(a).known).map(a=>a.name)"),[])
        ok("noms francais",await pg.evaluate("()=>['Arc long','Arc','Arbalète lourde','Arbalète de poing','Dague +1','Javeline','Épée à deux mains','Hachette','Fronde du berger','Arc de feu elfique'].map(n=>(atkWeapon({name:n})||{}).n)"),["Longbow","Shortbow","Heavy Crossbow","Hand Crossbow","Dagger","Javelin","Greatsword","Handaxe","Sling","Shortbow"])
        # 2. Archery
        base=[await atk(i) for i in range(len(ALL))]; await mk(cls=F,atk=ALL,feats=["st_archery"]); d=[await atk(i)-base[i] for i in range(len(ALL))]; ok("Archery +2: armes Ranged seulement (Dart oui, dague lancee non)",d,[2]*NB+[0]*(NT+NM)); ok("Archery ne change pas les degats",(await dmg(0))[0],5)
        # 3. Thrown
        await mk(cls=F,atk=ALL,feats=["st_thrown"]); ok("Thrown: Dart automatique",(await dmg(6))[0],1+4+2); ok("Thrown: dague au corps a corps",(await dmg(10))[0],5); await pg.evaluate("()=>{S.attacks[10].bd='n';refresh()}"); ok("Thrown: dague lancee (bouton Throw)",(await dmg(10))[0],7); ok("Thrown: arc, rien",(await dmg(0))[0],5)
        await mk(cls=F,atk=[["Dagger","1d4","dex","piercing",{"grip":"t"}]],feats=["st_thrown"]); ok("Thrown: type d'arme 'lancee'",(await dmg(0))[0],7)
        # 4. GWM
        await mk(cls=F,atk=ALL,feats=["gwm"]); ok("GWM: Longbow, Heavy Crossbow, Greatsword",[i for i in range(len(ALL)) if "Great Weapon" in (await dmg(i))[1]],[0,3,NB+NT])
        # 5. Piercer
        await mk(cls=F,atk=ALL,feats=["piercer"]); ok("Piercer critique arc: 3 des",(await dmg(0,[],"critRoll")),[3+4,"2d8 [1, 1] + 1d8 [1] (Piercer) +4 piercing"]); ok("Piercer critique fronde (contondant): 2 des",(await dmg(5,[],"critRoll"))[0],2+4)
        await rnd(0.0,0.99); r=await dmg(0,["f:piercer"]); ok("Piercer relance 1 -> 8",r[0],12); print("     ",r[1]); ok("  une fois par tour, se decoche",await pg.evaluate("()=>!!S.riders['f:piercer']"),False)
        await rnd(0.99); r=await dmg(0,["f:piercer"]); ok("Piercer garde un 8",(r[0],await pg.evaluate("()=>S.riders['f:piercer']")),(12,True))
        # 6. Savage
        await mk(cls=F,atk=ALL,feats=["savage"]); await rnd(0.0,0.99,0.0); r=await dmg(0,["f:savage"]); ok("Savage Attacker: 1 ou 8 -> 8",r[0],12); print("     ",r[1])
        await rnd(0.0)
        # 7. notes
        await mk(cls=F,atk=ALL,feats=["sharpshooter","xbowexp"]); n=await pg.evaluate("()=>S.attacks.map(a=>gwNotes(a).join(' | '))"); ok("Sharpshooter: armes Ranged",[i for i,x in enumerate(n) if "Sharpshooter" in x],list(range(NB))); ok("Crossbow Expert: arbaletes",[i for i,x in enumerate(n) if "Crossbow Expert" in x],[2,3,4]); print("     ",n[3])
        await mk(cls=F,atk=ALL,abil={"dex":12,"str":10}); ok("Heavy et DEX 12: averti",await pg.evaluate("()=>[0,1,3].map(i=>/Heavy: Disadvantage/.test(document.querySelectorAll('#attacks .atkT')[i].textContent))"),[True,False,True])
        # 8. Light extra attack in the turn helper
        for f,n,e in (([],"sans style",1),(["st_twf"],"TWF",5),(["xbowexp"],"Crossbow Expert",5)):
            await mk(cls=F,atk=[["Shortsword","1d6"],["Hand Crossbow","1d6"]],feats=f); await pg.evaluate("()=>{ACT.initYes('now');fxReset();refresh();ACT.turnAtk('0');fxReset();ACT.turnAtk('0');fxReset();ACT.turnBonus('twf');fxReset();ACT.turnAtk('1');fxReset();refresh()}"); ok("2e attaque arbalete de poing, "+n,(await dmg(1))[0],e)
        await pg.evaluate("()=>{ACT.turnEndFight()}")
        # 9. Rage
        await mk(cls=[["barbarian",5,"Path of the Zealot"]],atk=ALL); r=await dmg(0,["c:barbarian:raging"]); ok("Rage: rien a l'arc",r[0],5); print("     ",r[1]); ok("Rage: javeline lancee (STR) +2",(await dmg(NB+1,["c:barbarian:raging"]))[0],1+2+2); ok("Divine Fury: aussi a l'arc",(await dmg(0,["c:barbarian:raging","c:barbarian:fury"]))[0],5+1+2)
        await mk(cls=[["barbarian",5]],atk=ALL,eff=[{"name":"Rage","fx":{"dmg":2}}]); ok("effet Rage: arc 5, javeline 5, pas en double",((await dmg(0))[0],(await dmg(NB+1))[0],(await dmg(NB+1,["c:barbarian:raging"]))[0]),(5,5,5))
        # 10. Paladin
        await mk(cls=[["paladin",11,"Oath of Devotion"]],atk=ALL); ok("Radiant Strikes: melee et armes de melee lancees, pas l'arc",[i for i in range(len(ALL)) if "Radiant" in (await dmg(i))[1]],list(range(NB,len(ALL))))
        await mk(cls=[["paladin",5,"Oath of Devotion"]],atk=ALL,eff=[{"name":"Sacred Weapon","fx":{"atk":3}}]); ok("Sacred Weapon: pas l'arc",(await atk(0),await atk(NB)),(7,10))
        # 11. Rogue
        await mk(cls=[["rogue",5]],atk=ALL); ok("Sneak Attack: Ranged ou Finesse",[i for i in range(len(ALL)) if "(Sneak Attack)" in (await dmg(i,["c:rogue:sa"]))[1]],list(range(NB+1))+[NB+NT+1]); r=await dmg(NB+NT,["c:rogue:sa"]); print("     ",r[1])
        ok("Sneak critique double",(await dmg(0,["c:rogue:sa"],"critRoll"))[0],2+6+4)
        # 12. Ranger
        await mk(cls=[["ranger",11,"Hunter"]],atk=ALL); ok("Hunter's Mark + Colossus a l'arc",(await dmg(0,["c:ranger:hm","c:ranger:cs"]))[0],5+1+1)
        for sb,k,v in (("Gloom Stalker","c:ranger:dread",2),("Fey Wanderer","c:ranger:fey",1),("Winter Walker","c:ranger:polar",1),("Monster Slayer","c:ranger:prey2",1)): await mk(cls=[["ranger",11,sb]],atk=ALL); ok(sb+" a l'arc",(await dmg(0,[k]))[0],5+v)
        await mk(cls=[["ranger",20,"Hunter"]],atk=ALL,eff=[{"name":"Hunter's Mark"}]); await rnd(0.99); ok("Hunter's Mark lance: compte seul, d10 au niv 20",(await dmg(0))[0],8+4+10); await rnd(0.0)
        # 13. Cleric, druid
        await mk(cls=[["cleric",7]],atk=ALL,ch={"c:cleric:blessed":"strike"}); ok("Divine Strike a l'arc",(await dmg(0,["c:cleric:ds"]))[0],6)
        await mk(cls=[["druid",7]],atk=ALL,ch={"c:druid:fury":"primal"}); ok("Primal Strike a l'arc",(await dmg(0,["c:druid:ps"]))[0],6)
        # 14. Champion: crit 19 weapons, not spells
        await mk(cls=[["fighter",3,"Champion"],["wizard",3]],atk=[["Longbow","1d8"],["Fire Bolt","1d10","int","fire"]]); ok("Champion: 19 a l'arc, 20 au sort",await pg.evaluate("()=>S.attacks.map(critFor)"),[19,20])
        # 15. Monk
        await mk(cls=[["monk",5]],atk=[["Dagger","1d4"],["Handaxe","1d6"],["Dart","1d4"],["Shortbow","1d6"],["Quarterstaff","1d8"],["Longsword","1d8"]]); ok("Moine: de d'arts martiaux",await pg.evaluate("()=>S.attacks.map(atkDice)"),["1d8","1d8","1d4","1d6","1d8","1d8"])
        # 16. Warlock, spells
        await mk(cls=[["warlock",5]],atk=[["Eldritch Blast","1d10","cha","force",{"grip":"x"}],["Longbow","1d8"]],eff=[{"name":"Hex"}]); ok("Hex: sort et arc",((await dmg(0))[0],(await dmg(1))[0]),(1+1,5+1))
        ch={"c:warlock:inv0":"agonizing"}; await mk(cls=[["warlock",5]],atk=[["Eldritch Blast","1d10","cha","force",{"grip":"x"}]],ch=ch); ok("Agonizing Blast +3",(await dmg(0))[0],4)
        await mk(cls=[["paladin",5]],atk=ALL,eff=[{"name":"Divine Favor"}]); ok("Divine Favor a l'arc",(await dmg(0))[0],6)
        await mk(cls=F,atk=ALL,eff=[{"name":"Flame Arrows"},{"name":"Bless","fx":{"atkDie":"1d4"}}]); ok("Flame Arrows: munitions seulement",((await dmg(0))[0],(await dmg(NB))[0]),(6,5))
        # 17. species
        for sp,sb,ed,k,v in (("Goliath","Fire Giant","2024","r:giant",1),("Goliath","Frost Giant","2024","r:giant",1),("Bugbear","","2022","r:surprise",2)):
            await mk(cls=F,atk=ALL,sp=sp,sub=sb,ed=ed); ks=await pg.evaluate("()=>classMech().riders.filter(r=>/^r:/.test(r.key)).map(r=>r.key)"); r=await dmg(0,ks); ok(sp+" "+sb,r[0],5+v); print("     ",r[1],await pg.evaluate("()=>JSON.stringify(S.featUse)"))
        await mk(cls=F,atk=ALL,sp="Goliath",sub="Fire Giant"); [await dmg(0,["r:giant"]) for _ in range(3)]; ok("Fire's Burn: 3 usages puis plus rien",(await dmg(0,["r:giant"]))[0],5)
        for sp,ed,v in (("Goblin","2022",3),("Goblin","2014",5),("Giff","2022",3),("Aasimar","2024",3),("Bugbear","2014",2)):
            await mk(cls=F,atk=ALL,sp=sp,ed=ed); ks=await pg.evaluate("()=>classMech().riders.filter(r=>/^r:/.test(r.key)).map(r=>r.key)"); ok(sp+" "+ed,(await dmg(0,ks))[0],5+v)
        await mk(cls=F,atk=ALL,sp="Halfling"); await rnd(0.0,0.5,0.7); r=await pg.evaluate("()=>{ACT.atk('0');return [log[0].total,log[0].det]}"); ok("Halfling: 1 relance",r[0],15+7); print("     ",r[1])
        await mk(cls=F,atk=ALL,sp="Human"); await rnd(0.0,0.5,0.7); ok("Humain: 1 reste 1",await pg.evaluate("()=>{ACT.atk('0');return log[0].total}"),8); await rnd(0.0)
        # 18. question Archery
        await mk(cls=F,atk=[["Longbow","1d8","dex","piercing",{"bonus":2}]],feats=["st_archery"],sty=0); await pg.wait_for_timeout(100); ok("ancien perso: la question s'ouvre",await pg.is_visible("#askDlg"),True); await pg.locator("#askDlg button",has_text="Yes").click(); ok("  +2 enleve, total 9 et non 11",(await atk(0),(await dmg(0))[0],await pg.evaluate("()=>S.sty")),(9,5,1))
        await mk(cls=F,atk=[["Longbow","1d8","dex","piercing",{"bonus":2}]],feats=["st_archery"]); ok("nouveau perso: pas de question",await pg.locator("#askDlg:not([hidden])").count(),0)
        print(sum(R),"/",len(R),errs); await br.close()
asyncio.run(main())
