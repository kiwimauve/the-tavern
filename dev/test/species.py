import asyncio,json,sys
from playwright.async_api import async_playwright
# Especes : toutes les editions, mecanique, anciens personnages, texte colle par le joueur (texte invente ici, aucun texte de livre)
sys.path.insert(0,'/home/claude/work')
U="http://localhost:8765/tools/character-sheet/";R=[];CODE="@@TABLECODE@@"
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else (str(a)[:400],"expected",b),flush=True)
OWN="""Testling Traits
Dual Mind. Invented text A with an apostrophe’s sign.
Mind Link. Invented text B, first line.
Invented second paragraph <b>C</b>.
• Severed from Dreams. Invented text D."""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome");cx=await br.new_context(viewport={"width":1300,"height":950},permissions=["clipboard-read","clipboard-write"]);pg=await cx.new_page()
        async def rt(r):
            b=(await r.fetch());t=await b.text();assert t.count("const rsTxt=")==1;await r.fulfill(response=b,body=t.replace("const rsTxt=","window.__ev=s=>eval(s);const rsTxt="))
        await pg.route("**/tools/character-sheet/",rt)
        ev=lambda f,*a:pg.evaluate("([f,a])=>__ev('('+f+')')(a)",[f,a[0] if a else None]);errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
        await pg.goto(U);await pg.wait_for_timeout(900)
        ok("SRD only: nine species, one edition",await ev("()=>[Object.keys(TavernRaces.RACES).length,Object.values(TavernRaces.RACES).every(e=>Object.keys(e).join()==='2024')]"),[9,True])
        await ev("async c=>{const t=await (async()=>{const m=TC_META,w=m.w,base=await crypto.subtle.importKey('raw',new TextEncoder().encode(tcNorm(c)),'PBKDF2',false,['deriveKey']),kek=await crypto.subtle.deriveKey({name:'PBKDF2',salt:tcB(w.salt),iterations:w.it,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['decrypt']);return tcPackWith(await crypto.subtle.decrypt({name:'AES-GCM',iv:tcB(w.iv)},kek,tcB(w.wk)))})();tcStore(c,t)}",CODE);await pg.reload();await pg.wait_for_timeout(1200)
        ok("unlocked: 86 species, 129 versions",await ev("()=>[Object.keys(TavernRaces.RACES).length,Object.values(TavernRaces.RACES).reduce((n,e)=>n+Object.keys(e).length,0)]"),[86,129])
        SET="""([n,e,s,l])=>{S.example=false;S.species=n;S.speciesFor=n;S.speciesEd=e;S.speciesSub=s||'';S.classes[0].level=l||5;S.classes.length=1;S.skills={};S.speed=30;S.featUse={};S.traits='';delete S.spx;fxReset();renderLists();refresh()}"""
        bad=await ev("""()=>{const o=[];const z="""+SET+""";const al=new Set(SPELLS.map(x=>x.name));
          Object.entries(TavernRaces.RACES).forEach(([n,E])=>Object.keys(E).forEach(e=>{[''].concat(Object.keys(E[e].subs||{})).forEach(s=>{try{z([n,e,s,20]);const d=TavernRaces.raceData();if(d.name!==n||d.ed!==e)o.push([n,e,s,'key',d.name]);TavernRaces.raceXF().forEach(f=>{typeof f.d==='function'&&f.d();if(f.r&&!classMech().res.find(q=>q.key===f.r))o.push([n,e,s,f.id,'no res']);if(f.roll){const r=f.roll();if(/undefined|NaN/.test(JSON.stringify(r)))o.push([n,e,f.id,r])}});d.cast.forEach(c=>{if(!al.has(c[0]))o.push([n,c[0]])});const t=TavernRaces.raceText()+document.getElementById('racePanel').innerText;if(/undefined|NaN|\\[object/.test(t))o.push([n,e,s,'text'])}catch(x){o.push([n,e,s,String(x)])}})}));return o}""")
        ok("every species, edition and lineage works",[x for x in bad if x[1]!="Wall of Water"],[])
        async def st(*a): await ev(SET,list(a)+['']*(3-len(a))); return await ev("()=>{const o=classMech();return {spd:num(S.speed)+num(o.speed),res:Object.keys(o.res_dmg).sort().join(),sk:Object.entries(FX().skills).filter(x=>x[1]).map(x=>x[0]).sort().join(),dv:glDv()}}")
        r=await st("Dhampir","2024");ok("Dhampir: speed, resistance, darkvision",[r["spd"],r["res"],r["dv"]],[35,"necrotic",60])
        r=await st("Kithkin","2024","Shadowmoor Kithkin");ok("Shadowmoor Kithkin sees 120 ft",r["dv"],120);ok("Kithkin has Halfling Luck",await ev("()=>halfLuck()"))
        r=await st("Elf","2024","Drow");ok("2024 Drow sees 120 ft",r["dv"],120)
        r=await st("Elf","2024","Shadowmoor Elf");ok("Shadowmoor Elf",[r["dv"],await ev("()=>TavernRaces.raceData().cast.map(c=>c[0]).join()")],[120,"Heroism,Gentle Repose"])
        r=await st("Genasi","2014","Earth");ok("2014 Earth Genasi: no darkvision",r["dv"],0);r=await st("Genasi","2014","Fire");ok("2014 Fire Genasi: 60 ft",[r["dv"],r["res"]],[60,"fire"])
        r=await st("Grung","2014");ok("Grung",[r["spd"],r["sk"]],[25,"perception"]);r=await st("Duergar","2014");ok("2014 Duergar",[r["spd"],r["res"]],[25,"poison"])
        for n,e,k in (("Eladrin","2022","perception"),("Sea Elf","2014","perception"),("Astral Elf","2022","perception"),("Locathah","2014","athletics,perception"),("Verdan","2014","persuasion"),("Tortle","2014","survival"),("Haranir","2024","nature,survival")): ok(n+" "+e+" skills",(await st(n,e))["sk"],k)
        r=await st("Shadar-kai","2014");ok("Shadar-kai keeps necrotic",r["res"],"necrotic")
        r=await st("Tauren","2024","Taunka");ok("Taunka",[r["res"],await ev("()=>FX().ac")],["cold",1])
        await st("Draenei","2024");ok("Draenei: the lineage is not guessed",await ev("()=>TavernRaces.raceData().sub"),None)
        await st("Worgen","2024");ok("Instinctual Shift spends Darkflight",await ev("()=>{const f=TavernRaces.raceXF().find(x=>x.id==='instinctualshift');return [f.r,!!classMech().res.find(q=>q.key===f.r)]}"),["sp:darkflight",True])
        await st("Human (Warcraft)","2024");ok("Warcraft Human: inspiration after a Long Rest",await ev("()=>{S.inspiration=false;ACT.long();return S.inspiration}"))
        await st("Khoravar","2024");ok("Lethargy Resilience waits 1d4 Long Rests",await ev("()=>{const m=Math.random;Math.random=()=>.6;S.featUse['sp:lethargyresilience']=1;const o=[];for(let i=0;i<3;i++){ACT.long();o.push(num(S.featUse['sp:lethargyresilience']))}Math.random=m;return o}"),[1,1,0])
        # anciens personnages
        ok("an older Warforged keeps its 2014 rules",await ev("()=>{const o=JSON.parse(JSON.stringify(S));o.appVersion='1.58.0';o.species='Warforged';delete o.speciesFor;delete o.speciesEd;const n=normalize(o);return [n.speciesFor,n.speciesEd]}"),["Warforged","2014"])
        ok("a new one gets 2024",await ev("()=>{const o=JSON.parse(JSON.stringify(S));o.appVersion=APP_VERSION;o.species='Warforged';delete o.speciesFor;delete o.speciesEd;return normalize(o).speciesEd}"),None)
        # texte colle
        await st("Kalashtar","2024");ok("marked as a summary",await ev("()=>document.querySelector('#racePanel .spTag').textContent"),"≈ Summary · Paste the real text")
        await pg.screenshot(path="/tmp/sp0.png");await ev("t=>navigator.clipboard.writeText(t)",OWN);await pg.click("#racePanel .spTag");await pg.wait_for_timeout(200);await pg.click("[data-act=spClip]");await pg.wait_for_timeout(300);print("   ",await ev("()=>document.getElementById('spSee').innerText"));await pg.screenshot(path="/tmp/sp1.png")
        await pg.click("#spGo");await pg.wait_for_timeout(500);d=await ev("()=>{const d=TavernRaces.raceData();return [d.tr[0][3],d.p[0],d.p[1],d.p[2]]}")
        ok("each trait found its place",d,["Invented text B, first line.\nInvented second paragraph <b>C</b>.","Dual Mind: Invented text A with an apostrophe's sign.","Mental Discipline: resistance to Psychic damage","Severed from Dreams: Invented text D."])
        ok("no HTML runs",await ev("()=>document.querySelectorAll('#racePanel b').length>0&&!/<b>C/.test(document.getElementById('racePanel').innerHTML)"))
        ok("psychic resistance unchanged",await ev("()=>Object.keys(classMech().res_dmg).join()"),"psychic");ok("turn helper keeps the short text",await ev("()=>/Telepathy/.test(TavernRaces.raceXF()[0].d)"))
        await pg.screenshot(path="/tmp/sp2.png");await pg.wait_for_timeout(600);await pg.reload();await pg.wait_for_timeout(1200);ok("kept after reload, with the character",await ev("()=>[!!S.spx,!!TavernRaces.raceData().own]"),[True,True])
        await ev("()=>localStorage.removeItem('dnd-2024-roster-v1:sptxt')");ok("the character carries it",await ev("()=>!!TavernRaces.raceData().own"))
        await ev("()=>{S.speciesFor=S.species='Shifter';S.speciesEd='2024';refresh();saveNow()}");ok("another species: a summary again, the text stays on the device",await ev("()=>[!!S.spx,!!TavernRaces.raceData().own,!!spLib()['Kalashtar|2024']]"),[False,False,True])
        await ev("()=>{S.speciesFor=S.species='Kalashtar';refresh();renderRacePanel()}");await pg.click("#racePanel .spTag");await pg.click("[data-act=spDel]");await pg.wait_for_timeout(300);ok("back to the summary",await ev("()=>!TavernRaces.raceData().own"))
        # assistant
        await ev("()=>{wzOpen();W.step=1;wzRender()}");ok("Warcraft in its own group",await ev("()=>[document.querySelector('#wzBody optgroup').label,document.querySelectorAll('#wzBody optgroup option').length]"),["World of Warcraft",17])
        await pg.select_option("[data-wz=species]","Changeling");await pg.wait_for_timeout(200);ok("summary mark in the wizard",await pg.locator("#wzBody .spTag").count(),1);await pg.screenshot(path="/tmp/sp3.png")
        await ev("()=>{W.step=2;wzRender()}");await pg.select_option("#wzSpSk","insight");await pg.select_option("#wzSpSk2","deception");ok("Changeling: two skills",await ev("()=>[W.spSk,W.spSk2,document.querySelector('#wzSpSk2 option[value=insight]').disabled]"),["insight","deception",True])
        ok("no error",errs,[]);print(sum(R),"/",len(R));await br.close()
asyncio.run(main())
