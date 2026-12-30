import asyncio,re
from playwright.async_api import async_playwright
MK="""([sub,L,o])=>{ACT.turnReset();S=normalize(blank());S.example=false;S.acMode='auto';S.classes=[{cls:'bard',sub,level:L,hdUsed:0}];S.abil={str:10,dex:16,con:14,int:10,wis:12,cha:18};S.skills={performance:1,persuasion:1,deception:1};S.hpMax=60;S.hp=60;S.attacks=[Object.assign(NEW.attacks(),{name:'Rapier',abil:'dex',dmg:'1d8',type:'piercing'})];Object.assign(S,o||{});fxReset();applySlots(S.classes,true);renderLists();renderSpellsTab();refresh()}"""
TD="()=>{if(document.querySelector('#todoBar .more'))document.querySelector('#todoBar .more').click();return [...document.querySelectorAll('#todoBar .golink')].map(x=>x.textContent)}"
HD="t=>[...document.querySelectorAll('#turnPanel .tsec h3')].some(x=>x.textContent.includes(t))"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await br.new_page(viewport={"width":1300,"height":1000}); errs=[]; R=[]
        pg.on("pageerror",lambda e:errs.append(str(e)[:300])); pg.on("console",lambda m:errs.append(m.text[:300]) if m.type=="error" and "ERR_" not in m.text and "Failed" not in m.text else None); ev=pg.evaluate
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else a,"" if a==b else ("expected",b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(1500); await ev("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(3500)
        mk=lambda s,L,o=None:ev(MK,[s,L,o or {}])
        go=lambda:ev("()=>{ACT.initYes('now');refresh()}")
        X=lambda i,act="turnX":ev("([a,i])=>{const b=[...document.querySelectorAll('#turnPanel [data-act='+a+']')].find(x=>x.dataset.v===i);if(!b)return 'missing';if(b.disabled)return 'off: '+b.title;b.click();return ''}",[act,i])
        toast=lambda:ev("()=>document.getElementById('toast').innerText.replace(/\\n+/g,' | ')")
        used=lambda:ev("()=>num(S.featUse['cls:bard:insp'])")
        hd=lambda t:ev(HD,t)
        T=[4,5,6,7,9,10,11,12,14,15,16,16,17,17,18,18,19,20,21,22]; C=[2,2,2]+[3]*6+[4]*11; D=[6]*4+[8]*5+[10]*5+[12]*6; bad=[]
        for L in range(1,21):
            await mk("",L); r=await ev("()=>{const {cs}=spellCounts(),r=classMech().res.find(x=>x.key==='cls:bard:insp');return [cs[0].cant,cs[0].prep,Number(/d(\\d+)/.exec(r.name)[1]),r.max,r.reset,skillBonus('arcana'),pb()]}")
            e=[C[L-1],T[L-1],D[L-1],4,"short" if L>=5 else "long",0 if L<2 else r[6]//2,r[6]]
            if r!=e: bad.append((L,r,e))
        ok("levels 1 to 20: cantrips, spells, die, uses, recharge, Jack of All Trades",bad,[])
        await mk("",5,{"abil":{"str":10,"dex":10,"con":10,"int":10,"wis":10,"cha":8}}); ok("Charisma 8: at least one use",await ev("()=>classMech().res.find(x=>x.key==='cls:bard:insp').max"),1)
        await mk("",9); ok("Jack: not on plain checks, tools or initiative",await ev("()=>{const o=[initTotal()],m=Math.random;Math.random=()=>.5;ACT.check('str');Math.random=m;o.push(log[0].total);o.push(toolBonus({name:'Lute',abil:'cha',lvl:0}));return o}"),[3,11,4])
        ok("Jack: skills without proficiency only",await ev("()=>[skillBonus('athletics'),skillBonus('performance')]"),[2,8]); ok("list: Expertise at level 9",[x for x in await ev(TD) if "Expertise" in x],["Expertise: choose 4 skills"])
        await ev("()=>{S.featUse['cls:bard:insp']=3;S.hp=60;ACT.short();refresh()}"); ok("Short Rest gives Inspiration back at 5+",await used(),0); await mk("",4,{"featUse":{"cls:bard:insp":3}}); await ev("()=>ACT.short()"); ok("not before level 5",await used(),3); await mk("",9)
        await go(); await ev("()=>{S.featUse['cls:bard:insp']=2;refresh()}"); ok("Font of Inspiration",[await X("x:fontinsp"),await used(),await ev("()=>S.slots[1].used")],["",1,1])
        await X("insp","turnBonus"); print("     ",await toast()); ok("Bardic Inspiration uses the Bonus Action",[await used(),await ev("()=>document.querySelector('#turnPanel .econ').innerText.includes('used')")],[2,True])
        await mk("",10); ok("Magical Secrets: Cleric, Druid and Wizard spells offered",await ev("()=>{const o=[...document.querySelector('#pb-bard-p-0').options].map(x=>x.value);return ['Fireball','Spirit Guardians','Moonbeam','Wish'].map(n=>o.includes(n))}"),[True,True,True,False])
        await mk("",9); ok("not before level 10",await ev("()=>[...document.querySelector('#pb-bard-p-0').options].some(x=>x.value==='Fireball')"),False)
        await mk("",18,{"featUse":{"cls:bard:insp":4}}); await ev("()=>ACT.init()"); ok("Superior Inspiration: back to 2 at initiative",4-await used(),2)
        await mk("",20); ok("Words of Creation: always prepared",await ev("()=>['Power Word Heal','Power Word Kill'].map(n=>alwaysSet().has(n))"),[True,True])
        await mk("College of Lore",3); ok("Lore 3: three more skills to choose",[x for x in await ev(TD) if "skill" in x],["Proficiency: choose 3 skills","Expertise: choose 2 skills"]); await go(); await X("x:cutting"); print("     ",await toast()); ok("Cutting Words rolls the die",[await used(),"1d6" in await toast()],[1,True])
        await mk("College of Lore",6); ok("Magical Discoveries: spell and cantrip of other lists, up to level 3",await ev("()=>{const s=document.querySelector('[data-cc=\"c:bard:disc0\"]');const o=[...s.options].map(x=>x.value);return ['Fireball','Guidance','Blight'].map(n=>o.includes(n))}"),[True,True,False])
        await ev("()=>{S.classCh['c:bard:disc0']='Fireball';fxReset();refresh()}"); ok("then always prepared",await ev("()=>alwaysSet().has('Fireball')")); await mk("College of Lore",14); await go(); await X("x:peerlessk"); ok("Peerless Skill rolls 1d10","1d10" in await toast())
        await mk("College of Dance",3); ok("Dance: AC 10 + DEX + CHA",await ev("()=>acTotal()"),17); await go(); await X("insp","turnBonus"); print("     ",await toast()); ok("Agile Strikes: one Unarmed Strike with the Inspiration",await hd("1 Unarmed Strike left")); print("     ",await ev("()=>document.querySelector('#turnPanel [data-act=turnAtk][data-v=ua]').innerText.replace(/\\n+/g,' | ')")); await X("ua","turnAtk"); ok("  rolled without using the action",[await ev("()=>/Unarmed/.test(log[0].label)"),await ev("()=>/Action\\s*available/.test(document.querySelector('#turnPanel .econ').innerText)")],[True,True])
        await ev("()=>{S.items=[{id:'a',name:'Leather Armor',qty:1,loc:'worn',eq:true,arm:{k:'L',ac:11,str:0,st:0}}];fxReset();renderLists();refresh()}"); ok("  not with armor",[await ev("()=>document.querySelector('#turnPanel [data-act=turnAtk][data-v=ua]').innerText.includes('d6')"),await ev("()=>acTotal()")],[False,14])
        await mk("College of Dance",6); await go(); await X("x:insmove"); ok("Inspiring Movement","Agile Strikes" in await toast()); await X("x:tandem"); ok("Tandem Footwork","1d8" in await toast())
        await mk("College of Glamour",6); await go(); await ev("()=>{window._m=Math.random;Math.random=()=>.5}"); await X("x:mantleinsp"); await ev("()=>{Math.random=window._m}"); print("     ",await toast()); ok("Mantle of Inspiration gives the total","10 Temporary HP" in await toast())
        await go(); await X("x:majesty"); ok("Mantle of Majesty: Concentration",await ev("()=>S.effects.filter(e=>e.conc).map(e=>e.name)"),["Mantle of Majesty"]); await go(); ok("  Command each turn without a slot",[await X("x:majcmd"),await ev("()=>S.slots[1].used")],["",0]); ok("  Charm Person, Mirror Image, Command always prepared",await ev("()=>['Charm Person','Mirror Image','Command'].every(n=>alwaysSet().has(n))")); await go(); ok("  used up: a level 3 slot",[await X("x:majesty"),await ev("()=>S.slots[3].used")],["",1])
        await go(); a0=await used(); await X("x:beguilem"); a=await used(); await X("x:beguilem"); ok("Beguiling Magic, then with an Inspiration",[a-a0,await used()-a0],[0,1])
        await mk("College of Valor",6); await ev("()=>{prepOf('bard').c=['Vicious Mockery','Starry Wisp'];refresh()}"); ok("Valor: two attacks, medium armor and shield",await ev("()=>[classMech().stats.some(x=>/Extra Attack: 2/.test(x[1])),armTrain().includes('M')&&armTrain().includes('S')]"),[True,True]); await go(); print("     ",await X("x:atkcant")); await pg.wait_for_timeout(50); await pg.click('#askDlg [data-v="Starry Wisp"]'); print("     ",await toast()); ok("  a cantrip replaces one attack",[await hd("1 of 2 attacks left"),await X("x:atkcant")],[True,"off: Already used this turn"])
        await mk("College of Valor",14); await go(); await X("x:battlemagic"); ok("Battle Magic: a bonus attack is ready",await hd("Bonus attack: Battle Magic"))
        await ev("()=>{ACT.turnReset();S.classes=[{cls:'fighter',sub:'Eldritch Knight',level:7,hdUsed:0}];prepOf('fighter').c=['Fire Bolt'];fxReset();refresh()}"); await go(); print("     ",await X("x:warmagic")); await pg.click('#askDlg [data-v="Fire Bolt"]'); ok("Eldritch Knight: War Magic uses one attack",await hd("1 of 2 attacks left"))
        n=0;bad=[]
        for s in await ev("()=>Object.keys(SUBS.bard.list)"):
            for L in (3,6,14):
                await mk(s,L); await go()
                for a,v in await ev("()=>[...document.querySelectorAll('#turnPanel [data-act=turnX],#turnPanel [data-act=turnBonus]')].map(b=>[b.dataset.act,b.dataset.v])"):
                    await mk(s,L); await go(); await X(v,a); n+=1
                    x=await ev("()=>{const d=document.getElementById('askDlg');let t='';if(d&&!d.hidden){t=d.innerText;const b=d.querySelector('.cdslot:not([disabled])');if(b)b.click()}return t+document.getElementById('toast').innerText+document.getElementById('effects').innerText}")
                    if re.search(r"undefined|NaN|\bnull\b|\[object",x): bad.append((s,L,v,x[:200]))
        ok(f"{n} uses of a power, all colleges: no broken text",bad,[]); ok("no error",errs,[]); print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
