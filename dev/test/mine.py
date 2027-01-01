import asyncio,json
from playwright.async_api import async_playwright
# Contenu ajoute par le joueur (my-content.js) : coller, importer, ecrire. Tout est invente, aucun texte de livre.
SUB="""Oath of the Lantern
Paladins of the lantern walk first.
Paladin Level Spells
3 Bane, Faerie Fire
5 Hold Person, Misty Step
Level 3: Kindled Light
As a Bonus Action, you light your weapon. You can use this feature a number of times equal to your Charisma modifier (minimum of once), and you regain all expended uses when you finish a Long Rest.
Level 7: Aura of Dawn
You have Resistance to Necrotic damage.
Level 9: Odd Step
You can cast Jump without expending a spell slot. You can use this feature twice, and you regain all expended uses when you finish a Short or Long Rest."""
SPE="""Lanternkin Traits
Creature Type: Humanoid
Size: Medium (about 4-7 feet tall)
Speed: 35 feet
Darkvision. You have Darkvision with a range of 120 feet.
Ember Blood. You have Resistance to Fire damage and Cold damage.
Glow. As a Bonus Action, you shed light. You can use this trait a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Long Rest.
Inner Magic. You know the Thaumaturgy cantrip. When you reach character level 3, you can cast Faerie Fire with this trait. When you reach character level 5, you can cast Darkness with it. Once you cast either, you can't cast that spell again until you finish a Long Rest.
Keen. You have proficiency in the Perception skill."""
BG="""Lamplighter
You kept the lamps lit.
Ability Scores: Dexterity, Wisdom, Charisma
Feat: Lantern Luck (see chapter 5)
Skill Proficiencies: Insight and Perception
Tool Proficiency: Lamp Kit
Equipment: Choose A or B: (A) Dagger, 2 Pouch, Hooded Lantern, Traveler's Clothes, 12 GP; or (B) 50 GP"""
FEATS="""Lantern Luck
Origin Feat
You gain the following benefits.
Ready. When you roll Initiative, you can add your Proficiency Bonus to the roll.
Warm. You have Resistance to Cold damage.

Lantern Bearer
General Feat (Prerequisite: Level 4+, Wisdom 13+)
You gain the following benefits.
Ability Score Increase. Increase your Wisdom or Charisma score by 1, to a maximum of 20.
Flare. As a Bonus Action, you flash a light. Once you use this benefit, you can't use it again until you finish a Short or Long Rest."""
SPELLS="""Glass Needle
Level 2 Evocation (Sorcerer, Paladin)
Casting Time: Action
Range: 60 feet
Components: V, S, M (a shard)
Duration: Instantaneous
Make a ranged spell attack. On a hit, the target takes 3d6 Piercing damage.
Using a Higher-Level Spell Slot. The damage increases by 1d6 for each spell slot level above 2.

Warm Hands
1st-level evocation
Casting Time: 1 action
Range: Touch
Components: V, S
Duration: Instantaneous
A creature regains hit points equal to 1d8 + your spellcasting ability modifier.
Spell Lists. Cleric, Paladin"""
ITEM="""Lantern Blade
Weapon (Longsword), Rare (Requires Attunement by a Paladin)
You gain a +1 bonus to attack and damage rolls made with this magic weapon. It deals an extra 1d6 Radiant damage."""
BEAST="""Lamp Cat
Small Beast, Unaligned
AC 12
HP 10 (3d6)
Speed 40 ft., Climb 20 ft.
STR 10 (+0) DEX 14 (+2) CON 10 (+0) INT 2 (-4) WIS 12 (+1) CHA 6 (-2)
Senses Darkvision 60 ft., Passive Perception 11
Languages None
CR 1/4 (XP 50; PB +2)
Actions
Bite. Melee Attack Roll: +4, reach 5 ft. Hit: 4 (1d4 + 2) Piercing damage."""
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else (a,"expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h in (("computer",1500,1000),("tablet",1024,768)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},has_touch=nm=="tablet"); pg=await cx.new_page(); E=[]; pg.on("pageerror",lambda e:E.append(str(e)[:300])); pg.on("console",lambda m:m.type=="error" and "Failed to load" not in m.text and E.append(m.text[:300]))
            U="http://localhost:8765/tools/character-sheet/"; await pg.goto(U); await pg.wait_for_timeout(1800); ev=pg.evaluate; tab=lambda t:pg.click(f'[data-tab="{t}"]')
            MK="([c,l,s,o])=>{S=normalize(blank());S.example=false;S.name='Lum';S.classes=[{cls:c,sub:s||'',level:l,hdUsed:0}];S.abil=Object.assign({str:16,dex:10,con:14,int:10,wis:14,cha:16},o||{});S.hpMax=60;S.hp=60;S.acMode='auto';fxReset();renderLists();refresh();saveNow()}"
            async def paste(t): await pg.fill("#mcTxt",t); await pg.click("[data-act=mcRead]"); await pg.wait_for_timeout(120)
            save=lambda:pg.click("#mcDlg [data-act=mcSave]")
            await ev("()=>{ACT.charNew&&newChar()}"); await ev(MK,["paladin",9,"",{}])
            ok("no error at the start",E,[])
            # sous-classe collee, depuis sa liste
            await pg.select_option("#cl-s-0","__own"); ok("window opens from the list, class already set",await pg.input_value('#mcDlg [data-mx=cls]'),"paladin"); ok("the list keeps its value",await pg.input_value("#cl-s-0"),""); await pg.screenshot(path=f"/tmp/mc1_{nm}.png")
            await pg.click("[data-act=mcRead]"); ok("empty text refused","Paste a text" in await pg.inner_text("#mcDlg"))
            await paste(SUB); ok("name read",await pg.input_value('#mcDlg [data-mi=n]'),"Oath of the Lantern"); await pg.screenshot(path=f"/tmp/mc2_{nm}.png"); await save(); await pg.wait_for_timeout(200)
            ok("subclass chosen by itself",await ev("()=>S.classes[0].sub"),"Oath of the Lantern")
            ok("counters",await ev("()=>classMech().res.filter(r=>/^my:/.test(r.key)).map(r=>[r.name,r.max,r.reset])"),[["Kindled Light",3,"long"],["Odd Step",2,"short"]])
            ok("resistance at level 7",await ev("()=>defenses().res.necrotic"),"Aura of Dawn"); ok("always prepared",await ev("()=>['Bane','Faerie Fire','Misty Step','Jump'].every(n=>alwaysSet().has(n))"))
            ok("feature at an unusual level",await ev("()=>featsAt(S.classes[0],9).some(x=>/Odd Step/.test(x))")); await tab("bag"); await pg.click("#autoFeat [data-act=mcShow] >> nth=0"); ok("text of a feature","light your weapon" in await pg.inner_text("#xcShow")); await pg.click("[data-act=xcShowX]")
            await tab("play"); await ev("()=>{ACT.initYes('now');refresh()}"); await pg.wait_for_timeout(200)
            t=await pg.inner_text("#turnPanel") if await pg.locator("#turnPanel").count() else ""; ok("turn helper: button of the feature","Kindled Light" in t); await pg.click("[data-act=turnEndFight]"); await pg.wait_for_timeout(150)
            # sorts : deux d'un coup, liste a cocher
            await tab("spells"); await pg.select_option('[data-pb="paladin|p|0"]',"__own"); await paste(SPELLS); ok("two spells found",await pg.locator("#mcDlg [data-ml]").count(),2); await pg.click("[data-act=mcAddL]"); await pg.wait_for_timeout(200)
            ok("in the lists of their classes",await ev("()=>['Glass Needle','Warm Hands'].map(n=>spInfo(n).cl.split('').sort().join(''))"),await ev("()=>[[CLASSES.sorcerer.L,CLASSES.paladin.L],[CLASSES.cleric.L,CLASSES.paladin.L]].map(a=>a.sort().join(''))"))
            await pg.select_option('[data-pb="paladin|p|0"]',"Glass Needle"); await pg.wait_for_timeout(200)
            if await pg.locator("#ruleDlg").count() and await pg.locator("#ruleDlg").is_visible(): await pg.click("#ruleDlg [data-act] >> nth=-1")
            ok("prepared",await ev("()=>S.prep.paladin.p[0]"),"Glass Needle"); ok("healing known",await ev("()=>HEAL['Warm Hands']"),{"d":"1d8","mod":1,"own":1}); ok("short line for the turn helper",await ev("()=>DESC['Glass Needle'][3].startsWith('Ranged spell attack, 3d6 Piercing.')"))
            # don : liste, colle, effets
            await tab("feats"); await pg.select_option('[data-fs="origin"]',"__own"); await paste(FEATS); await pg.click("[data-act=mcAddL]"); await pg.wait_for_timeout(150)
            ids=await ev("()=>Object.fromEntries(Object.values(FEATS).filter(f=>f.own).map(f=>[f.n,f.own]))"); i0=await ev("()=>initTotal()"); await pg.select_option('[data-fs="origin"]',ids["Lantern Luck"]); await pg.select_option('[data-fs="asi:paladin:4"]',ids["Lantern Bearer"]); await pg.wait_for_timeout(150)
            ok("feat: initiative, resistance, ability, uses",await ev("i=>[initTotal()-i,defenses().res.cold,score('wis'),classMech().res.some(r=>r.name==='Flare'&&r.max===1&&r.reset==='short')]",i0),[4,"Warm",15,True])
            # espece et historique, boutons de la page Play
            await tab("play"); await pg.click("#mcSpB"); await paste(SPE); await pg.screenshot(path=f"/tmp/mc3_{nm}.png"); await save(); await pg.wait_for_timeout(200)
            ok("species: chosen and applied",await ev("()=>[S.species,raceMech().speed,raceMech().res,raceMech().skills,raceData().cast.map(c=>[c[0],c[1],c[2]]),raceData().tr.map(t=>[t[0],t[2],t[4]]),glDv0()].slice(0,6)".replace(",glDv0()","")) if False else await ev("()=>{const R=window.TavernRaces,d=R.raceData();return [S.species,d.tr.map(t=>[t[0],t[2],t[4]]),d.cast.map(c=>[c[0],c[1],c[2]]),d.p[0],defenses().res.fire,defenses().res.cold,skProf('perception')]}"),["Lanternkin",[["b","Glow","pb"]],[["Faerie Fire",3,1],["Darkness",5,1]],"Darkvision 120 ft","Lanternkin","Lanternkin",1])
            ok("   cantrip known, speed 35","35" in await pg.inner_text("#speedEff") and await ev("()=>alwaysSet().has('Thaumaturgy')")); t=await pg.inner_text("#racePanel"); ok("   panel",all(x in t for x in ("Glow","Darkness","Full text: Lanternkin")))
            await pg.click("#mcBgB"); await paste(BG); ok("background read",await ev("()=>document.querySelector('#mcDlg [data-mi=feat]').value"),"Lantern Luck"); await save(); ok("background chosen",await ev("()=>S.background"),"Lamplighter")
            # objet, depuis le catalogue
            await tab("bag"); await ev("()=>ACT.catOpen('')"); await pg.click("#mcCatB"); await paste(ITEM); await save(); await pg.wait_for_timeout(200); await pg.screenshot(path=f"/tmp/mc4_{nm}.png"); await pg.click("#catDlg [data-act=miRead]"); ok("item: rules shown","extra 1d6 Radiant" in await pg.inner_text("#miR")); await pg.click("#catDlg [data-act=catAdd]"); await pg.wait_for_timeout(150); await ev("()=>{ACT.catClose();ACT.closeToast&&ACT.closeToast()}")
            ok("item: in the bag with its bonuses, and its attack",await ev("()=>{const i=S.items.find(x=>x.mi==='Lantern Blade');return [i.fx.atk,i.fx.dmg,i.fx.xd,i.fx.xt,i.req,S.attacks.some(a=>a.item===i.id&&a.dmg==='1d8')]}"),[1,1,"1d6","radiant",True,True])
            # assistant
            await ev("()=>{saveNow();ACT.wzStart()}"); await pg.fill("#wzName","Kit"); await pg.select_option('[data-wz=cls]',"paladin"); await pg.select_option('[data-wz=level]',"3"); await pg.select_option('[data-wz=sub]',"Oath of the Lantern"); await pg.click("#wzNext"); await pg.select_option('[data-wz=species]',"__own"); ok("wizard: window on top",await ev("()=>{const r=document.querySelector('#mcDlg .panel').getBoundingClientRect();return !!document.elementFromPoint(r.left+r.width/2,r.top+60).closest('#mcDlg')}"))
            # a la main
            await pg.click("[data-act=mcHand]"); await save(); ok("no name: refused","Give it a name" in await pg.inner_text("#mcDlg")); await pg.fill('#mcDlg [data-mi=n]',"Duskling"); await pg.click("[data-act=mcAddF]"); await pg.fill('#mcDlg [data-mi="feats|0|n"]',"Fade"); await pg.fill('#mcDlg [data-mi="feats|0|t"]',"As a Reaction, you fade. Once you use this trait, you can't use it again until you finish a Long Rest."); await pg.press('#mcDlg [data-mi="feats|0|t"]',"Tab"); await pg.wait_for_timeout(100)
            ok("by hand: effects read from the text",await ev("()=>[document.querySelector('#mcDlg [data-mi=\"feats|0|a\"]').value,document.querySelector('#mcDlg [data-mi=\"feats|0|u\"]').value]"),["r","1"]); await save(); await pg.wait_for_timeout(100); ok("wizard: chosen",await pg.input_value('[data-wz=species]'),"Duskling")
            await pg.click("#wzNext"); await pg.select_option('[data-wz=bg]',"Lamplighter"); t=await pg.inner_text("#wzBody"); ok("wizard: background with its feat, tool and equipment",all(x in t for x in ("Lamp Kit","Hooded Lantern","12 GP","Initiative"))); await pg.click("#wzNext"); await pg.click("[data-act=wzSug]"); await pg.select_option('[data-wz=b2]',"cha"); await pg.select_option('[data-wz=b1]',"wis"); await pg.click("#wzNext"); await pg.click("#wzNext"); await pg.wait_for_timeout(500)
            ok("wizard: character made",await ev("()=>[S.name,S.classes[0].sub,S.species,S.background,FEATS[S.featPick.origin.id].n,S.skills.insight,S.tools.some(t=>t.name==='Lamp Kit')]"),["Kit","Oath of the Lantern","Duskling","Lamplighter","Lantern Luck",1,True])
            # options de classe, lignee, creature
            await ev("()=>{newChar()}"); await ev(MK,["warlock",5,"",{}]); await tab("bag"); await pg.select_option('[data-cc="c:warlock:inv0"]',"__own"); await paste("Lamp Eyes\nPrerequisite: Level 5+ Warlock\nYou can cast Darkness without expending a spell slot."); await save(); await pg.wait_for_timeout(150); ok("invocation: chosen, spell at will",await ev("()=>[S.classCh['c:warlock:inv0']==='my_opt_lampeyes',alwaysSet().has('Darkness')]"),[True,True])
            await ev(MK,["sorcerer",5,"",{}]); await pg.select_option('[data-cc="c:sorcerer:meta0"]',"__own"); await pg.click("[data-act=mcHand]"); await pg.fill('#mcDlg [data-mi=n]',"Loud Spell"); await pg.fill('#mcDlg [data-mi=cost]',"2"); await pg.fill('#mcDlg [data-mi=t]',"The spell is loud."); await save(); ok("metamagic",await ev("()=>S.classCh['c:sorcerer:meta0']"),"my_opt_loudspell")
            await ev("()=>{S.species='Elf';S.speciesFor='';S.speciesSub='';renderLists();refresh()}"); await tab("play"); await pg.select_option("#spSub","__own"); await pg.click("[data-act=mcHand]"); await pg.fill('#mcDlg [data-mi=n]',"Lamp Elf"); await pg.fill('#mcDlg [data-mi=speed]',"40"); await pg.fill('#mcDlg [data-mi="@res"]',"fire"); await pg.press('#mcDlg [data-mi="@res"]',"Tab"); await save(); await pg.wait_for_timeout(150); ok("lineage of an SRD species",[await ev("()=>S.speciesSub"),await ev("()=>defenses().res.fire"),"40" in await pg.inner_text("#speedEff")],["Lamp Elf","Elf",True])
            await ev(MK,["druid",4,"",{}]); await tab("shape"); await pg.click("#mcWsB"); await paste(BEAST); await pg.screenshot(path=f"/tmp/mc5_{nm}.png"); await save(); await pg.wait_for_timeout(200); await pg.fill("#wsQ","lamp"); ok("creature: a form to learn","Lamp Cat" in await pg.inner_text("#wsList") and "Yours" in await pg.inner_text("#wsList"))
            # partir d'une copie ; nom deja pris
            await ev("()=>ACT.mcNew('spell')"); await pg.select_option("#mcFrom","Fireball"); await pg.wait_for_timeout(150); ok("copy of a spell",[await pg.input_value('#mcDlg [data-mi=n]'),"8d6" in await pg.input_value('#mcDlg [data-mi=t]')],["Fireball (mine)",True]); await save(); ok("   both in the list",await ev("()=>SPELLS.filter(s=>/^Fireball/.test(s.name)).length"),2)
            for k,n in (("species","Dwarf"),("bg","Sage"),("feat","Alert"),("item","Flame Tongue"),("sub","Path of the Berserker")):
                await ev("([k,c])=>{ACT.mcNew(k);}",[k,0]); 
                if k=="sub": await pg.select_option('#mcDlg [data-mx=cls]',"barbarian")
                await pg.select_option("#mcFrom",n); await pg.wait_for_timeout(400); ok("copy: "+k,await pg.input_value('#mcDlg [data-mi=n]'),n+" (mine)"); await save(); await pg.wait_for_timeout(80)
            await ev("()=>ACT.closeToast&&ACT.closeToast()")
            # panneau : tout y est, renommer, supprimer, fichier
            await tab("notes"); await ev("()=>{document.querySelectorAll('#mcPanel details').forEach(d=>d.open=true)}"); t=await pg.inner_text("#mcPanel"); ok("panel lists everything",all(x in t for x in ("Oath of the Lantern","Lanternkin","Lamplighter","Glass Needle","Lantern Blade","Lamp Cat","Lamp Eyes","Lamp Elf")))
            await pg.screenshot(path=f"/tmp/mc6_{nm}.png")
            await pg.click('#mcPanel [data-act=mcDel][data-v="my_sub_paladin_oathofthelantern"]'); ok("in use: not deleted",["in use" in await pg.inner_text("#toast"),await ev("()=>!!MC.my_sub_paladin_oathofthelantern")],[True,True])
            await ev("()=>ACT.mcEdit('my_sub_paladin_oathofthelantern')"); await pg.fill('#mcDlg [data-mi=n]',"Oath of Lamps"); await save(); await pg.wait_for_timeout(300)
            ok("renamed in every character",await ev("()=>Object.keys(roster.list).map(k=>JSON.parse(localStorage.getItem('dnd-2024-sheet-v2:'+k)||'{}')).flatMap(s=>(s.classes||[]).map(c=>c.sub)).filter(x=>/Lantern|Lamps/.test(x))"),["Oath of Lamps","Oath of Lamps"])
            async with pg.expect_download() as d: await pg.click('#mcPanel [data-act=mcOut][data-v=""]')
            f=await (await d.value).path(); js=json.load(open(f)); n=await ev("()=>mcL().length"); ok("file with everything",[js["f"],len(js["list"])],["dnd2024-own-list",n])
            ok("kept after a reload",[await pg.reload() and 1,(await pg.wait_for_timeout(1600)) or await ev("()=>mcL().length"),await ev("()=>Object.keys(MCD)")],[1,n,[]])
            # autre appareil : le fichier, puis un personnage
            c2=await br.new_context(viewport={"width":w,"height":h}); p2=await c2.new_page(); p2.on("pageerror",lambda e:E.append("p2 "+str(e)[:300])); await p2.goto(U); await p2.wait_for_timeout(1500); await p2.evaluate("()=>ACT.mcNew('')"); await p2.set_input_files("#mcF",files=[{"name":"x.json","mimeType":"application/json","buffer":open(f,"rb").read()}]); await p2.wait_for_timeout(300); ok("other device: the file, all at once",await p2.locator("#mcDlg [data-ml]").count(),n); await p2.click("[data-act=mcAddL]"); await p2.wait_for_timeout(300); ok("   added",await p2.evaluate("()=>mcL().length"),n); await c2.close()
            one=await ev("()=>{const k=Object.keys(roster.list).find(k=>roster.list[k].name==='Kit');return localStorage.getItem('dnd-2024-sheet-v2:'+k)}"); ok("the character carries only what it uses",sorted(json.loads(one).get("mine",{})),["my_bg_lamplighter","my_feat_lanternluck","my_species_duskling","my_sub_paladin_oathofthelantern"])
            c3=await br.new_context(viewport={"width":w,"height":h}); p3=await c3.new_page(); p3.on("pageerror",lambda e:E.append("p3 "+str(e)[:300])); await p3.goto(U); await p3.wait_for_timeout(1500); await p3.evaluate("t=>importText(t)",one); await p3.wait_for_timeout(500); ok("a friend opens the character: its content comes along",await p3.evaluate("()=>[S.classes[0].sub,classMech().res.some(r=>r.name==='Kindled Light'),TavernRaces.raceData().name,Object.values(MC).length]"),["Oath of Lamps",True,"Duskling",4]); await c3.close()
            # JSON simple, fichier abime, texte malveillant
            await ev("()=>ACT.mcNew('item')"); await pg.set_input_files("#mcF",files=[{"name":"i.json","mimeType":"application/json","buffer":json.dumps({"items":[{"name":"Amulet of Lamps","type":"Wondrous Item","rarity":"Rare","attunement":True,"description":"You gain a +1 bonus to AC while you wear it."},{"name":"Lamp Oil X","type":"Potion","rarity":"Common","description":"It burns."}]}).encode()}]); await pg.wait_for_timeout(200); await pg.click("[data-act=mcAddL]"); await pg.wait_for_timeout(100); ok("simple JSON list",await ev("()=>CAT.filter(c=>c.own&&/Lamp/.test(c.n)).map(c=>[c.n,c.mk,c.mr,c.att])"),[["Amulet of Lamps","I","R","1"],["Lamp Oil X","P","C",""]])
            await ev("()=>ACT.mcNew('item')"); await pg.set_input_files("#mcF",files=[{"name":"i.json","mimeType":"application/json","buffer":b'{"items":[{'}]); await pg.wait_for_timeout(150); ok("damaged file: said plainly","damaged" in await pg.inner_text("#mcDlg")); await ev("()=>ACT.mcClose()")
            X='<img src=x onerror=window.HACK=1>'; bad={"f":"dnd2024-own-list","list":[{"k":"sub","cls":"fighter","n":X+"S","feats":[{"l":3,"n":X,"t":X}]},{"k":"species","n":X+"E","feats":[{"l":1,"n":X,"t":X}]},{"k":"bg","n":X+"B","t":X},{"k":"feat","n":X+"F","cat":"origin","feats":[{"l":1,"n":X,"t":X}]},{"k":"spell","n":X+"P","t":X,"lvl":1,"cl":["cleric"],"cp":X},{"k":"item","n":X+"I","t":X},{"k":"opt","n":X+"O","t":X},{"k":"spell","n":"__proto__","t":"x"},{"k":"sub","cls":"fighter","n":"constructor"}]}
            await ev("t=>{ACT.mcNew('');}",0); await pg.set_input_files("#mcF",files=[{"name":"b.json","mimeType":"application/json","buffer":json.dumps(bad).encode()}]); await pg.wait_for_timeout(200); ok("unsafe names left out",await pg.locator("#mcDlg [data-ml]").count(),7); await pg.click("[data-act=mcAddL]"); await ev(MK,["fighter",5,"",{}]); await ev("()=>{const g=k=>mcL().find(e=>e.k===k&&/onerror/.test(JSON.stringify(e)));S.classes[0].sub=g('sub').n;S.species=g('species').n;S.featPick.origin={id:g('feat').id,ch:{}};renderLists();refresh();ACT.mcShow(g('species').id);ACT.catOpen('')}"); 
            for t in ("bag","feats","spells","notes","play"): await ev("t=>document.querySelector('[data-tab='+t+']').click()",t); await pg.wait_for_timeout(60)
            await ev("()=>{ACT.mcEdit(mcL().find(e=>e.k==='spell'&&/onerror/.test(e.n)).id)}"); await pg.wait_for_timeout(250); ok("no code runs from a file",await ev("()=>window.HACK===undefined")); await ev("()=>{ACT.mcClose();ACT.catClose();ACT.xcShowX()}")
            ok("no sideways scroll",await ev("()=>document.documentElement.scrollWidth<=innerWidth")); ok("errors",E,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
if __name__=="__main__": asyncio.run(main())
