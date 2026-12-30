import asyncio
from playwright.async_api import async_playwright
SET="""([sp,sub,ed,L,o])=>{S=normalize(blank());S.example=false;S.name='Gor';S.species=sp;S.speciesFor=sp;S.speciesEd=ed;S.speciesSub=sub;S.classes=[{cls:'fighter',sub:'',level:L,hdUsed:0}];S.abil={str:16,dex:12,con:16,int:10,wis:10,cha:10};S.hpMax=60;S.hp=60;Object.assign(S,o||{});ACT.fightEnd0&&0;fxReset();renderLists();refresh();document.getElementById('hpAmt').value='';document.getElementById('dmgType').value='';document.getElementById('toast').hidden=true;fxReset();refresh()}"""
RND="v=>{window._mr=window._mr||Math.random;Math.random=v==null?window._mr:()=>v}"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await br.new_page(viewport={"width":390,"height":844}); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        R=[]
        def ok(n,a,b): R.append(a==b); print("ok " if a==b else "KO ",n,a if a==b else (a,b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500)
        st=lambda:pg.evaluate("()=>({hp:S.hp,tmp:S.hpTemp,u:S.featUse['sp:giant']||0,box:!document.getElementById('seBox').hidden,dis:(document.querySelector('#seBox button')||{}).disabled,txt:(document.querySelector('#seBox span')||{}).textContent,log:(log[0]||{}).det,toast:document.getElementById('toast').textContent})")
        async def hit(n,ty=""):
            await pg.fill("#hpAmt",str(n)); await pg.select_option("#dmgType",ty); await pg.click('#seBox button')
        G=["Goliath","Stone Giant","2024",5]
        # SRD only
        await pg.evaluate(SET,G); s=await st(); ok("bouton SRD",s["box"],True); print(s["txt"])
        await pg.evaluate(RND,0.45) # 1d12 -> 6
        await hit(20); s=await st(); ok("20-(6+3)=11",(s["hp"],s["u"]),(49,1)); print("  ",s["log"])
        ok("undo visible","Undo" in s["toast"],True)
        await pg.locator("#toast button",has_text="Undo").click(); s=await st(); ok("undo",(s["hp"],s["u"]),(60,0))
        await hit(5); s=await st(); ok("jamais negatif",(s["hp"],s["u"]),(60,1))
        await pg.evaluate(SET,G+[{"defRes":"fire","hpTemp":4}]); await hit(20,"fire"); s=await st(); ok("resistance apres: (20-9)/2=5, 4 temp",(s["hp"],s["tmp"],s["u"]),(59,0,1)); print("  ",s["log"])
        await pg.evaluate(SET,G+[{"defVul":"cold"}]); await hit(20,"cold"); s=await st(); ok("vulnerabilite: 11x2",s["hp"],38)
        await pg.evaluate(SET,G+[{"defImm":"poison"}]); await hit(20,"poison"); s=await st(); ok("immunite: pas d'usage",(s["hp"],s["u"]),(60,0))
        await pg.evaluate(SET,G); await pg.fill("#hpAmt","20"); await pg.click('[data-act=dmg]'); s=await st(); ok("bouton Damage normal",(s["hp"],s["u"]),(40,0))
        for i in range(3): await hit(10)
        s=await st(); ok("3 usages au niv 5, epuise",(s["u"],s["dis"]),(3,True)); print("  ",s["txt"])
        await pg.evaluate("()=>{ACT.long();fxReset();refresh()}"); s=await st(); ok("long rest",(s["u"],s["dis"]),(0,False))
        await pg.evaluate(SET,G+[{"hp":0}]); s=await st(); ok("0 PV",s["dis"],True)
        await pg.evaluate(SET,G+[{"conditions":{"stunned":True}}]); s=await st(); ok("stunned",s["dis"],True); print("  ",s["txt"])
        # concentration
        await pg.evaluate(SET,G+[{"effects":[{"id":"a","name":"Bless","conc":True,"on":True}]}]); await hit(40); s=await st(); ok("concentration DC 15 (31 degats)", await pg.evaluate("()=>log.some(l=>/DC 15/.test(l.label+l.det))"),True)
        # empty amount -> dialog
        await pg.evaluate(SET,G); await pg.click('#seBox button'); ok("fenetre",await pg.is_visible("#seDlg"),True)
        await pg.fill("#seAmt","15"); await pg.select_option("#seTy","slashing"); await pg.screenshot(path="/tmp/se2.png"); await pg.click("#seGo"); s=await st(); ok("fenetre 15-9",(s["hp"],s["u"],await pg.is_visible("#seDlg")),(54,1,False))
        # turn helper
        await pg.evaluate(SET,G); await pg.evaluate("()=>{ACT.initYes('now');fxReset();refresh()}"); await pg.wait_for_timeout(300)
        b=pg.locator('#turnPanel button',has_text="Stone's Endurance"); print("  dans le tour:",await b.count()); print(await b.first.evaluate("e=>{const o=[];for(let p=e;p&&p.id!=='turnPanel';p=p.parentElement)o.push(p.tagName+'.'+p.className+(p.hidden?' hidden':'')+' '+getComputedStyle(p).display);return o}")); await pg.evaluate("()=>document.querySelectorAll('#turnPanel details').forEach(d=>d.open=true)"); await b.first.scroll_into_view_if_needed(); await pg.screenshot(path="/tmp/se4.png"); await b.first.click(timeout=4000); ok("fenetre du tour",await pg.is_visible("#seDlg"),True); s=await st(); ok("rien depense encore",s["u"],0)
        await pg.fill("#seAmt","12"); await pg.keyboard.press("Enter"); s=await st(); ok("tour 12-9",(s["hp"],s["u"],s["dis"]),(57,1,True)); print("  ",s["txt"])
        await pg.locator("#toast button",has_text="Undo").click(); s=await st(); ok("undo rend la reaction",(s["hp"],s["u"],s["dis"]),(60,0,False))
        await pg.evaluate("()=>{ACT.turnEndFight();fxReset();refresh()}")
        # others
        for g in (["Goliath","Hill Giant","2024",5],["Orc","","2024",5],["Goliath","","2024",5]): await pg.evaluate(SET,g); s=await st(); ok("absent "+g[0]+" "+g[1],s["box"],False)
        await pg.evaluate(SET,G+[{"abil":{"str":10,"dex":10,"con":6,"int":10,"wis":10,"cha":10}}]); await pg.evaluate(RND,0.0); await hit(10); s=await st(); ok("CON -2, jet 1: jamais de degats en plus",s["hp"],50)
        # full content, other editions
        await pg.evaluate("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(4000)
        eds=await pg.evaluate("()=>Object.keys(TavernRaces.RACES.Goliath)"); print(eds)
        await pg.evaluate(RND,0.45)
        for e in eds:
            if e=="2024": continue
            await pg.evaluate(SET,["Goliath","",e,5]); s=await st(); print(e,s["box"],s["txt"])
        await pg.evaluate(SET,G); await pg.fill("#hpAmt","20"); await pg.locator("#seBox").scroll_into_view_if_needed(); await pg.screenshot(path="/tmp/se1.png"); await hit(20); await pg.wait_for_timeout(500); await pg.screenshot(path="/tmp/se3.png")
        print(sum(R),"/",len(R),errs); await br.close()
asyncio.run(main())
