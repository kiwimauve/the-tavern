import asyncio,json,sys,re
from playwright.async_api import async_playwright
# Classe importee : une petite classe inventee (aucun texte de livre)
TXT="""Core Tinkerer Traits
Primary Ability Intelligence
Hit Point Die D8 per Tinkerer level
Saving Throw Proficiencies Constitution and Intelligence
Skill Proficiencies Choose 2: Arcana, History, Investigation, Medicine, Nature, Perception
Weapon Proficiencies Simple weapons
Tool Proficiencies Thieves' Tools, Tinker's Tools
Armor Training Light and Medium armor and Shields
Starting Equipment Choose A or B: (A) Studded Leather Armor, 2 Daggers, Tinker's Tools, and 16 GP; or (B) 150 GP

Becoming a Tinkerer
As a Tinkerer, you gain the following class features when you reach the specified levels.

Level 1: Gadget
You know the Mending cantrip. As a Magic action, you build a gadget. You can use this feature a number of times equal to your Intelligence modifier (minimum of once), and you regain all expended uses when you finish a Long Rest.

Level 3: Tinkerer Subclass
You gain a subclass. The Boiler and Clocker subclasses are detailed after this class's description.

Level 7: Bright Idea
When you fail a check, you can take a Reaction to add 1. Once you use this feature, you can't do so again until you finish a Long Rest.

Tinkerer Subclasses

Boiler

Level 3: Steam Jet
As a Bonus Action, you push a creature. Your Speed is unchanged.
Hot Hide. You gain Resistance to Fire damage.

Clocker

Level 3: Tick
Once per turn, you can add 1.
"""
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else (a,"expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h in (("computer",1500,1000),("phone",390,844)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=w<500,has_touch=w<500); pg=await cx.new_page(); E=[]; pg.on("pageerror",lambda e:E.append(str(e)[:300])); pg.on("console",lambda m:m.type=="error" and "Failed to load" not in m.text and E.append(m.text[:300]))
            U="http://localhost:8765/tools/character-sheet/"; await pg.goto(U); await pg.wait_for_timeout(2200); ev=pg.evaluate; tab=lambda t:pg.click(f'[data-tab="{t}"]')
            ok("no error at the start",E,[]); await pg.click("[data-act=xcOpen]"); await pg.fill("#xcTxt","hello"); await pg.click("[data-act=xcRead]"); ok("a text without a class is refused","No class found" in await pg.inner_text("#xcDlg")); 
            await pg.fill("#xcTxt",TXT); await pg.click("[data-act=xcRead]"); await pg.wait_for_timeout(300); await pg.screenshot(path=f"/tmp/xc1_{nm}.png")
            ok("read: features by group",await pg.locator("#xcDlg details[data-k^=\"xf:\"]").count(),3)
            await pg.click("#xcDlg [data-act=xcSave]"); await pg.wait_for_timeout(300); ok("class added",await ev("()=>[Object.keys(XC),CLASSES.x_tinkerer.n,CLASSES.x_tinkerer.hd,CLASSES.x_tinkerer.sv,Object.keys(SUBS.x_tinkerer.list),FEAT.x_tinkerer.split(';').slice(0,8)]"),[["x_tinkerer"],"Tinkerer",8,["con","int"],["Boiler","Clocker"],["Gadget","","Tinkerer Subclass","ASI","","","Bright Idea","ASI"]])
            ok("shown under the classes",(await pg.inner_text("#xcList")).startswith("Imported: Tinkerer")); 
            MK="([c,l,s,o])=>{S=normalize(blank());S.example=false;S.name='Tin';S.classes=[{cls:c,sub:s,level:l,hdUsed:0}];S.abil=Object.assign({str:10,dex:14,con:14,int:18,wis:10,cha:8},o||{});S.hpMax=40;S.hp=40;S.acMode='auto';fxReset();renderLists();refresh()}"
            await ev(MK,["x_tinkerer",7,"Boiler",{}]); ok("counters",await ev("()=>classMech().res.map(r=>[r.name,r.max,r.reset])"),[["Gadget",4,"long"],["Bright Idea",1,"long"]]); ok("resistance of the subclass",await ev("()=>defenses().res.fire"),"Hot Hide"); ok("cantrip always known",await ev("()=>alwaysSet().has('Mending')"))
            ok("training",await ev("()=>armTrain()"),"LMS"); await tab("bag"); await pg.click("#autoFeat [data-act=xcShow] >> nth=0"); ok("text of a feature","Magic action" in await pg.inner_text("#xcShow")); await pg.click("[data-act=xcShowX]"); await tab("play")
            await ev("()=>{ACT.turnBegin?ACT.turnBegin():0}"); 
            # l'assistant
            await ev("()=>ACT.wzStart()"); await pg.fill("#wzName","Gizmo"); await pg.select_option('[data-wz=cls]',"x_tinkerer"); await pg.select_option('[data-wz=level]',"3"); await pg.select_option('[data-wz=sub]',"Clocker"); t=await pg.inner_text("#wzBody"); ok("wizard: equipment and training",["Studded Leather Armor, 2 Daggers, Tinker's Tools, 16 GP" in t,"Light and Medium armor, Shields; Simple weapons" in t],[True,True]); await pg.screenshot(path=f"/tmp/xc2_{nm}.png")
            for _ in range(2): await pg.click("#wzNext")
            await pg.click('[data-wz="clSk:arcana"]'); await pg.click("#wzNext"); await pg.click("[data-act=wzSug]"); await pg.select_option('[data-wz=b2]',"int"); await pg.select_option('[data-wz=b1]',"con"); await pg.click("#wzNext"); await pg.click("#wzNext"); await pg.wait_for_timeout(500); ok("wizard: character made",await ev("()=>[S.name,S.classes[0].cls,S.classes[0].sub,S.abil.int,S.skills.arcana,S.items.filter(i=>i.arm).length,acTotal(),S.tools.map(t=>t.name)]"),["Gizmo","x_tinkerer","Clocker",17,1,1,13,["Tinker's Tools","Thieves' Tools"]]) if True else 0
            # montee de niveau
            await pg.wait_for_timeout(500); await pg.click("[data-act=levelUp]"); ok("level up knows the class","Tinkerer 3 → 4" in (await pg.inner_text("#luInfo"))); await pg.click("[data-act=luApply]"); ok("   applied",await ev("()=>cLvl(S.classes[0])"),4)
            # la classe suit le personnage
            await pg.wait_for_timeout(600); js=await ev("()=>JSON.stringify(S)"); ok("the character carries its class",list(json.loads(js)["xc"]),["x_tinkerer"]); await pg.reload(); await pg.wait_for_timeout(2000); ok("kept after a reload",await ev("()=>[S.name,S.classes[0].cls,cLvl(S.classes[0])]"),["Gizmo","x_tinkerer",4])
            await pg.click("[data-act=xcDel]"); await pg.wait_for_timeout(100); ok("a class in use isn't deleted",[await ev("()=>!!XC.x_tinkerer"),"in use" in await pg.inner_text("#toast")],[True,True])
            c2=await br.new_context(viewport={"width":w,"height":h}); p2=await c2.new_page(); p2.on("pageerror",lambda e:E.append("p2 "+str(e)[:300])); await p2.goto(U); await p2.wait_for_timeout(1800); await p2.evaluate("t=>importText(t)",js); ok("other device: the class comes with the character",await p2.evaluate("()=>[S.name,CLASSES[S.classes[0].cls].n,cLvl(S.classes[0]),S.classes[0].sub]"),["Gizmo","Tinkerer",4,"Clocker"]); await c2.close()
            o=json.loads(js); del o["xc"]; c3=await br.new_context(viewport={"width":w,"height":h}); p3=await c3.new_page(); p3.on("pageerror",lambda e:E.append("p3 "+str(e)[:300])); await p3.goto(U); await p3.wait_for_timeout(1800); await p3.evaluate("t=>importText(t)",json.dumps(o)); await p3.wait_for_timeout(700); ok("class missing: kept, with a notice",[await p3.evaluate("()=>[S.classes[0].cls,cLvl(S.classes[0]),S.classes[0].sub]"),"aren't on this device" in await p3.inner_text("#xcList")],[["x_tinkerer",4,"Clocker"],True])
            await p3.evaluate("()=>ACT.xcOpen()"); await p3.fill("#xcTxt",TXT); await p3.click("[data-act=xcRead]"); await p3.click("#xcDlg [data-act=xcSave]"); ok("   then imported: works",await p3.evaluate("()=>[S.classes[0].sub,classMech().res.map(r=>r.name)]"),["Clocker",["Gadget"]]); await c3.close()
            # texte malveillant
            bad={"f":"dnd2024-class","n":"<img src=x onerror=window.HACK=1>Bad","subs":{"<b>S":{"feats":[{"l":3,"n":"<img src=x onerror=window.HACK=1>","t":"<script>window.HACK=1</script>"}]}},"feats":[{"l":1,"n":"A<b>","t":"x"}]}
            await ev("t=>{ACT.xcOpen();document.getElementById('xcTxt').value=t}",json.dumps(bad)); await pg.click("[data-act=xcRead]"); await pg.click("#xcDlg [data-act=xcSave]"); await ev("()=>{const id=Object.keys(XC).find(k=>k!=='x_tinkerer');S.classes=[{cls:id,sub:Object.keys(XC[id].subs)[0],level:5,hdUsed:0}];fxReset();renderLists();refresh()}"); await tab("bag"); await pg.wait_for_timeout(300); ok("no code runs from a class file",await ev("()=>window.HACK===undefined"))
            ok("no sideways scroll",await ev("()=>document.documentElement.scrollWidth<=innerWidth")); ok("errors",E,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
