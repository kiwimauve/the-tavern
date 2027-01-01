import asyncio,json
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/combat-tracker/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:500],"" if a==b else ("expected",b),flush=True)
# creatures of our own, in the layouts people copy from
NEW="""Bog Lurker
Large Monstrosity, Unaligned
AC 15
Initiative +2 (12)
HP 68 (8d10 + 24)
Speed 30 ft., Swim 40 ft.
MOD SAVE
Str 18 +4 +4
Dex 14 +2 +5
Con 16 +3 +3
Int 3 −4 −4
Wis 12 +1 +1
Cha 6 −2 −2
Skills Perception +4, Stealth +5
Resistances Cold
Immunities Poison; Poisoned
Senses Darkvision 60 ft.; Passive Perception 14
Languages None
CR 5 (XP 1,800; PB +3)

Traits
Amphibious. The lurker can breathe air and water.

Actions
Multiattack. The lurker makes two Claw attacks.
Claw. Melee Attack Roll: +7, reach 10 ft. Hit: 13 (2d8 + 4)
Slashing damage, and the target has the Grappled
condition (escape DC 14).
Mud Spray (Recharge 5–6). Dexterity Saving Throw: DC 14, each creature in a 15-foot Cone. Failure: 21 (6d6) Acid damage. Success: Half damage.

Reactions
Slippery Hide. Trigger: A creature hits the lurker with a melee attack roll. Response: The lurker moves up to half its Speed.
"""
OLD="""Create Character
Marsh Knight
Medium undead, lawful evil
Armor Class 18 (plate)
Hit Points 97 (13d8 + 39)
Speed 30 ft.
STR
DEX
CON
INT
WIS
CHA
18 (+4)
11 (+0)
16 (+3)
10 (+0)
12 (+1)
15 (+2)
Saving Throws Con +6, Wis +4
Skills Athletics +7
Damage Resistances necrotic
Condition Immunities frightened, poisoned
Senses darkvision 60 ft., passive Perception 11
Languages Common
Challenge 6 (2,300 XP)
Undying Oath (1/Day). If damage reduces the knight to 0 hit points, it drops to 1 hit point instead.
Actions
Multiattack. The knight makes two Longsword attacks.
Longsword. Melee Weapon Attack: +7 to hit, reach 5 ft., one target. Hit: 8 (1d8 + 4) slashing damage plus 7 (2d6) necrotic damage.
Rot Wave (Recharge 6). Each creature within 10 feet of the knight must make a DC 13 Constitution saving throw, taking 21 (6d6) necrotic damage on a failed save, or half as much damage on a successful one.
Legendary Actions
The knight can take 3 legendary actions, choosing from the options below.
Strike. The knight makes one Longsword attack.
Related Content
Marsh Knight Miniature $12
"""
SCAN="""Boc Lunrrn

Large Monstrosity, U naligned

AC l5
lnitiative +2 (l2)
HP 58 (8d]0 + 24)
Speed 30 ft., Swim 40 ft.

MOD SAVE
Srn l8 +4 +4 Drx 14 +2 +5
CoN 16 +3 +3
lnr 3 -4 -4 Wrs 12 +l +l
Cxa 5 -2 -2

Skills Perception +4, Stealth +5
lmmunities Poison; Poisoned
Senses Darkvision 60 ft.; Passive Perception l4
Languages None
CR 5 (XP 1,800; PB +3)


TnRrrs

Amphibious.The lurker can breathe air and water.

AcrroNs

Multiottack. The lurker makes two Claw attacks.

Clow. Melee Attack Roll: +7, reach l0 ft. Hit: l3 (2d5 + a)
Slashing damage, and the target has the Crappled con-
dition (escape DC l4).
+4

Mud Sproy (Rechorge 5-5). Dexterity SavingThrow: DC l4,
each creature in a 15-foot Cone. Failure: 2l (6d5) Acid
damage. Success: Half damage.
"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,mob in (("comp",1300,950,False),("phone",390,844,True)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob); D=await cx.new_page(); errs=[]; D.on("pageerror",lambda e:errs.append(str(e)[:400])); d=D.evaluate; await D.goto(U); await D.wait_for_timeout(900)
            fit=lambda:d("()=>document.documentElement.scrollWidth<=innerWidth&&document.querySelector('#pstDlg .panel').scrollWidth<=document.querySelector('#pstDlg .panel').clientWidth+1"); rd="t=>{const r=SBP.read(t);return r.err?r:{...r.m,k:r.chk.length}}"; notes=lambda:d("()=>[...document.querySelectorAll('#pstC .pstK span')].map(x=>x.textContent)")
            if not mob:
                t=await d("""()=>{SBP.learn(BEST);let bad=[];BEST.forEach(m=>{const r=SBP.read(SBP.text(m));if(r.err){bad.push(m.n+': '+r.err);return}['n','t','ac','init','hp','sp','ab','cr','xp','sk','res','imm','vul','gear','sen','lang','s'].forEach(k=>{const J=x=>(JSON.stringify(x)||'').replace(/ – 1\\)/g,' − 1)').replace(/(\d) \(([\d,]+) XP;/,'$1 (XP $2;');if(J(m[k])!==J(r.m[k]))bad.push(m.n+' '+k)});if(r.chk.length&&m.n!=='Archmage'||r.fix.length||r.out.length)bad.push(m.n+' notes')});return bad}"""); ok("every SRD stat block comes back the same",t,[])
                ok("the entries repaired in the bestiary",await d("()=>[BYNAME.Ghost.s.flatMap(q=>q[1]).find(z=>z[0].startsWith('Horrific'))[0],BYNAME.Ghost.s.flatMap(q=>q[1]).find(z=>z[0].startsWith('Horrific'))[1].slice(0,19),BEST.flatMap(m=>m.s).flatMap(q=>q[1]).filter(z=>z[0]==='Vampire Spawn'||/\\. [A-Z][a-z]$/.test(z[0])).length]"),["Horrific Visage","Wisdom Saving Throw",0])
                G=NEW.replace("Unaligned\nAC 15\nInitiative +2 (12)","UnalignedInitiative +6 (16)AC 15").replace("MOD SAVE","MODSAVEMODSAVEMODSAVE").replace("Str 18 +4 +4\nDex 14 +2 +5\nCon 16 +3 +3\nInt 3 −4 −4\nWis 12 +1 +1\nCha 6 −2 −2","Str18+4+4Dex14+2+5Con16+3+3\nInt3−4−4Wis12+1+1Cha6−2−2").replace("1,800","1\u202f800")
                a=await d(rd,NEW); ok("a web page that loses its line breaks (aidedd.org)",await d(rd,G),{**a,"init":"+6 (16)"}); ok("   with the name on the same line too",await d(rd,G.replace("Lurker\n","Lurker",1)),{**a,"init":"+6 (16)"}); ok("   two of them in one text",await d("t=>SBP.split(t).parts.length",G+"\n"+G.replace("Bog","Fen")),2)
                t=await d("()=>SBP.all(BEST.slice(0,120).map(SBP.text).join('\\n\\n')).map((r,i)=>r.m&&r.m.n===BEST[i].n&&JSON.stringify(r.m.s)===JSON.stringify(BEST[i].s)).filter(x=>!x).length"); ok("120 creatures in one text",t,0)
                o=await d(rd,OLD); ok("2014 layout",[o['n'],o['t'].lower(),o['ac'],o['hp'],o['ab'],o['cr'],o['sk'],o.get('res'),o.get('imm')],["Marsh Knight","medium undead, lawful evil","18","97 (13d8 + 39)",[[18,4,4],[11,0,0],[16,3,6],[10,0,0],[12,1,4],[15,2,2]],"6","Athletics +7","Necrotic","Frightened, Poisoned"]); ok("   sections, and nothing of the page",[[q[0],[z[0] for z in q[1]]] for q in o['s']],[["Traits",["Undying Oath (1/Day)"]],["Actions",["Multiattack","Longsword","Rot Wave (Recharge 6)"]],["Legendary Actions",["","Strike"]]]); ok("   its attack can be rolled",await d("t=>attacksOf(SBP.read(t).m).map(a=>[a.n,a.b,dmgParts(a.t).map(p=>p.dice+' '+p.type)])",OLD),[["Longsword",7,["1d8 + 4 Slashing","2d6 Necrotic"]]])
                f=await d(rd,NEW.replace("\n"," ")); ok("copied without line breaks",[f['n'],f['hp'],[[q[0],[z[0] for z in q[1]]] for q in f['s']]],["Bog Lurker","68 (8d10 + 24)",[["Traits",["Amphibious"]],["Actions",["Multiattack","Claw","Mud Spray (Recharge 5–6)"]],["Reactions",["Slippery Hide"]]]])
                v=await d(rd,NEW.replace("Str 18 +4 +4","STR\n\n18\n\n+4\n\n+4").replace("Dex 14 +2 +5","DEX\n\n14\n\n+2\n\n+5")); ok("one value on each line",v['ab'][:2],[[18,4,4],[14,2,5]])
                for bad,why in (("hello","whole stat block"),("x "*60,"No “AC”"),("Un monstre\nCA 15\nPV 30\n"+"y "*40,"in English")): ok("not a stat block: "+why,why in (await d(rd,bad))['err'])
            # paste, read, save
            await D.click("[data-act=pstNew]"); await D.evaluate("t=>{const T=$('pstT');T.focus();T.value=t;T.dispatchEvent(new Event('paste',{bubbles:true}))}",NEW); await D.wait_for_timeout(200); ok("pasted: read by itself, nothing to check",[await notes(),"Everything was read" in await D.inner_text("#pstC"),"Mud Spray" in await D.inner_text("#pstV")],[[],True,True]); ok("no sideways scroll",await fit()); await D.screenshot(path=f"/tmp/ps1_{nm}.png")
            v=await D.input_value("#pstT"); ok("clean text, one entry on each line","Claw. Melee Attack Roll: +7, reach 10 ft. Hit: 13 (2d8 + 4) Slashing damage, and the target has the Grappled condition (escape DC 14).\n" in v)
            await D.fill("#pstT",v.replace("+7, reach","+9, reach")); await D.wait_for_timeout(100); ok("typing: read again, and a doubt",[await notes(),"+9" in await D.inner_text("#pstV")],[["Claw: +9 to hit doesn't fit its scores."],True]); await D.click("[data-act=pstTo]"); ok("   Use +7",["+7, reach 10 ft." in await D.input_value("#pstT"),await notes()],[True,[]])
            await D.click("#pstSv"); await D.wait_for_timeout(200); ok("saved in the bestiary",await d("()=>[D.custom.length,D.custom[0].n,D.lists[0].name,$('pstDlg').hidden,preview]"),[1,"Bog Lurker","My monsters",True,"Bog Lurker"])
            await d("()=>{ACT.addMon('Bog Lurker');render()}"); ok("   in a fight, with its attack and its Recharge",await d("()=>{const c=E().list.at(-1),m=BYNAME[c.ref];return [c.max,attacksOf(m)[0].b,usesOf(m).rech.length]}"),[68,7,1])
            # a scan
            await D.click("[data-act=pstNew]"); await D.fill("#pstT",SCAN); await D.click("#pstGo"); await D.wait_for_timeout(200); m=await d("()=>pst.r.m"); ok("scan: numbers put right by the average, the size and the scores",[m['ac'],m['init'],m['hp'],m['ab'],m['sen']],["15","+2 (12)","68 (8d10 + 24)",[[18,4,4],[14,2,5],[16,3,3],[3,-4,-4],[12,1,1],[6,-2,-2]],"Darkvision 60 ft.; Passive Perception 14"])
            ok("   text put right",[[q[0],q[1]] for q in m['s']][1:],[["Actions",[["Multiattack","The lurker makes two Claw attacks."],["Claw","Melee Attack Roll: +7, reach 10 ft. Hit: 13 (2d8 + 4) Slashing damage, and the target has the Grappled condition (escape DC 14)."],["Mud Spray (Recharge 5–6)","Dexterity Saving Throw: DC 14, each creature in a 15-foot Cone. Failure: 21 (6d6) Acid damage. Success: Half damage."]]]]); n=await notes(); ok("   says what to check: the name, a score",[any("the lurker" in x for x in n),any(x.startswith("Cha: 5 doesn't go with −2") for x in n)],[True,True]); await D.screenshot(path=f"/tmp/ps2_{nm}.png"); ok("no sideways scroll",await fit())
            await D.click("[data-act=pstRaw]"); ok("back to the pasted text",await D.input_value("#pstT")==SCAN); await D.click("#pstGo"); t=await D.input_value("#pstT"); await D.fill("#pstT","Bog Lurker\n"+t.split("\n",1)[1]); await D.click("#pstSv"); ok("a name already used is refused",["already called" in await D.inner_text("#toast"),await D.is_visible("#pstDlg")],[True,True]); await D.fill("#pstT","Old Lurker\n"+t.split("\n",1)[1]); await D.click("#pstNx"); await D.wait_for_timeout(150); ok("Save and paste another",[await d("()=>D.custom.map(m=>m.n)"),await D.input_value("#pstT"),await D.is_visible("#pstDlg")],[["Bog Lurker","Old Lurker"],"",True])
            # several creatures
            await D.fill("#pstT",NEW.replace("Bog Lurker","Reed Lurker")+"\n"+OLD+"\n"+await d("()=>SBP.text(BYNAME.Lich)")); await D.click("#pstGo"); await D.wait_for_timeout(200); ok("three creatures: a list",await d("()=>[...document.querySelectorAll('.pstI')].map(x=>[x.querySelector('b').textContent,x.querySelector('.tag').textContent,x.querySelector('input').checked])"),[["Reed Lurker","Ready",True],["Marsh Knight","Ready",True],["Lich","Already in your bestiary",False]]); ok("   two groups: missing, already there",await d("()=>[...document.querySelectorAll('#pstM h3')].map(x=>x.textContent)"),["Missing from your bestiary (2)","You already have these (1)"]); await D.screenshot(path=f"/tmp/ps3_{nm}.png"); ok("no sideways scroll",await fit())
            await D.locator("[data-act=pstSee]").nth(0).click(); ok("   review one",(await D.input_value("#pstT")).startswith("Reed Lurker")); await D.click("[data-act=pstRaw]"); ok("   back to the list",await D.locator(".pstI").count(),3); await D.click("#pstSv"); await D.wait_for_timeout(200); ok("   saved together",await d("()=>[D.custom.map(m=>m.n),$('pstDlg').hidden]"),[["Bog Lurker","Marsh Knight","Old Lurker","Reed Lurker"],True])
            # edit, kept after a reload
            await D.reload(); await D.wait_for_timeout(900); await d("()=>{ACT.monEdit('Bog Lurker')}"); ok("Edit opens the clean text",[(await D.input_value("#pstT")).startswith("Bog Lurker\nLarge Monstrosity"),await D.is_visible("#pstDel")],[True,True]); await D.fill("#pstT",(await D.input_value("#pstT")).replace("Bog Lurker\n","Fen Lurker\n",1).replace("AC 15","AC 16")); await D.click("#pstSv"); await D.wait_for_timeout(200); ok("   new name and AC, the fight follows",await d("()=>[D.custom.map(m=>m.n).includes('Fen Lurker'),BYNAME['Fen Lurker'].ac,E().list.at(-1).ref,D.custom.length]"),[True,"16","Fen Lurker",4])
            await d("()=>{importList(JSON.stringify([{name:'Import One',armor_class:12,hit_points:9,actions:[{name:'Bite',desc:'Melee Weapon Attack: +3 to hit. Hit: 3 (1d4 + 1) piercing damage.'}]}]),'Imp');render();ACT.monEdit('Import One')}"); ok("a monster imported from JSON can be edited too",(await D.input_value("#pstT")).startswith("Import One")); await D.click("#pstDel"); await D.click("#pstDel"); ok("   and deleted",await d("()=>[D.custom.some(m=>m.n==='Import One'),$('pstDlg').hidden]"),[False,True])
            await d("()=>{ACT.monNew()}"); await D.fill("#mN","Form Made"); await D.fill("#mHp","22"); await D.click("[data-act=monSave]"); ok("the form still works",await d("()=>[D.custom.some(m=>m.n==='Form Made'),$('monDlg').hidden]"),[True,True]); await d("()=>{ACT.monEdit('Form Made')}"); ok("   and edits in the form",await D.is_visible("#monDlg")); ok("errors",errs,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
