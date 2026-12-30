import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a,"" if a==b else ("expected",b))
        cx=await br.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True); pg=await cx.new_page(); errs=[]; ev=pg.evaluate; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
        U="http://localhost:8765/tools/character-sheet/"
        async def h(r):
            b=(await r.fetch()); x=await b.text(); assert "let T=null,round=0" in x; await r.fulfill(response=b,body=x.replace("let T=null,round=0","window.__T=()=>T;setTimeout(()=>{window.kxAsk=kxAsk},0);let T=null,round=0"))
        await pg.route(U,h); await pg.goto(U); await pg.wait_for_timeout(1500)
        await ev("()=>{S=normalize(blank());S.example=false;S.name='Asker';S.classes=[{cls:'barbarian',level:3,sub:'',hdUsed:0}];S.abil.wis=14;S.hpMax=60;S.hp=60;S.attacks=[{name:'Longsword',abil:'str',prof:true,dmg:'1d8 slashing',bonus:0}];fxReset();renderLists();refresh();save()}")
        await pg.click('.bar [data-act=mode][data-v=ask]')
        ok("pressed",await ev("()=>[...document.querySelectorAll('.bar [data-act=mode]')].map(b=>b.getAttribute('aria-pressed')).join()"),"false,false,false,true")
        await pg.evaluate("()=>scrollTo(0,0)"); await pg.wait_for_timeout(300); await pg.screenshot(path="/tmp/ask_bar.png",clip={"x":0,"y":0,"width":390,"height":230})
        L="()=>log.length+'|'+(log[0]?log[0].label+'|'+log[0].det:'')"; vis="()=>{const d=document.getElementById('askDlg');return !!d&&!d.hidden}"; T="()=>document.getElementById('askT').textContent"
        async def roll(n,js,title,v,exp):
            await ev("()=>{log.length=0;refresh()}"); await ev(js); a=await ev(vis); t=await ev(T) if a else ""; l0=await ev("()=>log.length")
            await pg.click(f'#askDlg [data-v={v}]'); r=await ev(L); ok(n,[a,t,l0,exp in r,await ev(vis),await ev("()=>mode")],[True,title,0,True,False,"ask"]); 
            if exp not in r: print("    ",r)
        C=lambda a,v:f"()=>{{const b=document.createElement('button');b.dataset.act='{a}';b.dataset.v='{v}';document.body.appendChild(b);b.click();b.remove()}}"
        await roll("attack adv",C("atk",0),"Longsword","adv","advantage:")
        await ev(C("atk",0)); await pg.wait_for_timeout(200); await pg.screenshot(path="/tmp/ask_dlg.png"); await pg.click('#askDlg [data-act=askClose]')
        await roll("attack dis",C("atk",0),"Longsword","dis","disadvantage:"); await roll("attack norm",C("atk",0),"Longsword","norm","d20:")
        await roll("check",C("check","str"),"Strength check","adv","advantage:"); await roll("skill",C("skill","stealth"),"Stealth","dis","disadvantage:")
        await roll("save",C("saveRoll","dex"),"Dexterity saving throw","adv","advantage:"); await roll("init",C("init",""),"Initiative","dis","disadvantage:")
        await ev("()=>{ACT.askClose()}")
        await ev("()=>{log.length=0}"); await ev(C("skill","stealth")); await pg.click('#askDlg [data-act=askClose]'); ok("closed: nothing rolled",[await ev("()=>log.length"),await ev(vis)],[0,False])
        await roll("still asks after closing",C("skill","stealth"),"Stealth","norm","d20:")
        await ev(C("skill","stealth")); await pg.keyboard.press("Escape"); await roll("after Escape",C("skill","stealth"),"Stealth","norm","d20:")
        # condition hint
        await ev("()=>{ACT.cond('poisoned');refresh()}"); await ev(C("atk",0)); ok("hint",await ev("()=>document.querySelector('#askDlg p').textContent"),"Already counted by the sheet: Disadvantage (Poisoned).")
        await pg.click('#askDlg [data-v=adv]'); ok("adv + poisoned = normal",await ev("()=>log[0].det.startsWith('d20:')")); 
        await ev(C("atk",0)); await pg.click('#askDlg [data-v=norm]'); ok("normal + poisoned = dis",await ev("()=>log[0].det.startsWith('disadvantage:')")); await ev("()=>{ACT.cond('poisoned');refresh()}")
        await ev("()=>{ACT.cond('paralyzed');refresh();log.length=0}"); await ev(C("saveRoll","dex")); ok("automatic failure is not asked",[await ev(vis),await ev("()=>log[0].total")],[False,"Fail"]); 
        await ev(C("atk",0)); ok("can't act comes first",await ev(T),"You can't act"); await pg.click('#askDlg [data-v=y]'); ok("   then the mode",await ev(T),"Longsword"); await pg.click('#askDlg [data-v=norm]'); ok("   rolled",await ev("()=>log.length>1")); await ev("()=>{ACT.cond('paralyzed');refresh()}")
        # turn
        await ev("()=>{ACT.turnStart&&ACT.turnStart();refresh()}"); ok("turn on",await ev("()=>!!__T()&&__T().actions"),1)
        await ev(C("turnAtk",0)); ok("turn attack asks, nothing spent",[await ev(T),await ev("()=>__T().actions")],["Longsword",1]); await pg.click('#askDlg [data-act=askClose]'); ok("   closed: still not spent",await ev("()=>[__T().actions,mode]"),[1,"ask"])
        await ev(C("turnAtk",0)); await pg.click('#askDlg [data-v=adv]'); ok("   rolled once, spent",[await ev("()=>__T().actions"),await ev(vis),await ev("()=>log[0].det.startsWith('advantage')")],[0,False,True])
        await ev(C("turnAtk",0)); ok("no action left: no question",await ev(vis),False)
        await ev("()=>{__T().actions=1}"); await ev(C("turnAction","hide")); ok("hide asks first",[await ev(T),await ev("()=>__T().actions")],["Stealth",1]); await pg.click('#askDlg [data-v=dis]'); ok("   spent and rolled",[await ev("()=>__T().actions"),await ev("()=>log[0].label")],[0,"Stealth"])
        await ev(C("turnFree","reckless")); ok("Reckless keeps Ask",await ev("()=>mode"),"ask")
        await ev("()=>{__T().actions=1;__T().atkLeft=0}"); await ev(C("turnAtk","ua")); ok("unarmed",[await ev(T),await ev("()=>__T().actions")],["Unarmed Strike",1]); await pg.click('#askDlg [data-v=norm]'); ok("   once",[await ev("()=>__T().actions"),await ev(vis),await ev("()=>log[0].label")],[0,False,"Attack: Unarmed Strike"])
        await ev("()=>{ACT.turnHide&&ACT.turnHide()}")
        # concentration
        await ev("()=>{S.effects.push({id:'c1',name:'Bless',on:true,conc:true,du:'none',q:1,left:0,fx:[]});S.hp=60;S.hpTemp=0;refresh();log.length=0;const i=document.getElementById('hpAmt')||document.querySelector('[id*=hpAmt]');i.value=10}")
        await ev(C("dmg","")); ok("concentration asks",[await ev(vis),await ev(T) if await ev(vis) else "",await ev("()=>S.hp")],[True,"Concentration save (DC 10)",50])
        await pg.click('#askDlg [data-act=askClose]'); ok("   closed: message",await ev("()=>document.getElementById('toast').textContent.includes('Concentration save not rolled')"))
        await ev("()=>{const i=document.getElementById('hpAmt');i.value=5}"); await ev(C("dmg","")); await pg.click('#askDlg [data-v=adv]'); ok("   rolled with advantage",await ev("()=>log.some(l=>/Concentration save/.test(l.label)&&/^advantage/.test(l.det))"))
        # death
        await ev("()=>{S.effects=[];S.hp=0;S.deathF=0;S.deathS=0;refresh()}"); await roll("death save",C("death",""),"Death saving throw","norm","d20:"); ok("   counted",await ev("()=>S.deathS+S.deathF+S.hp>0"))
        # queue
        await ev("()=>{log.length=0;[1,2].forEach(i=>rollLater('R'+i,null,()=>rollD20('R'+i,0,'')))}"); await pg.click('#askDlg [data-v=adv]'); await pg.wait_for_timeout(60); ok("two in a row",await ev(T),"R2"); await pg.click('#askDlg [data-v=dis]'); ok("   both",await ev("()=>log.map(l=>l.label+l.det[0]).join()"),"R2d,R1a")
        await ev("()=>{rollLater('X',null,()=>0);kxAsk('Other','',[['a','A','']],()=>0)}"); await ev("()=>rollLater('Y',null,()=>rollD20('Y',0,''))"); ok("not stuck behind another window",await ev(T),"Y"); await pg.click('#askDlg [data-v=norm]')
        await pg.reload(); await pg.wait_for_timeout(1200); ok("kept after reload",await ev("()=>mode"),"ask"); await pg.click('.bar [data-act=mode][data-v=norm]'); await ev(C("skill","stealth")); ok("Normal: no question",await ev(vis),False); await pg.reload(); await pg.wait_for_timeout(1000); ok("Normal after reload",await ev("()=>mode"),"norm")
        ok("errors",errs,[]); await cx.close()
        for nm,w,h in (("small",360,740),("tablet",820,1180),("comp",1300,900)):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=w<900,has_touch=w<900); pg=await cx.new_page(); await pg.goto(U); await pg.wait_for_timeout(1200); await pg.screenshot(path=f"/tmp/ask_{nm}.png",clip={"x":0,"y":0,"width":w,"height":230}); ok(nm+" no sideways scroll",await pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth")); await cx.close()
        # tracker
        cx=await br.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
        await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(1200)
        vis="()=>!document.getElementById('askDlg').hidden"
        nm=await ev("""()=>{const m=Object.values(BYNAME).find(m=>routinesOf(m).some(r=>r.list.reduce((a,x)=>a+x[0],0)===3));E().list=[{id:'m1',kind:'mon',ref:m.n,name:m.n,hp:50,max:50,ac:12,cond:{},init:null}];render();return m.n}"""); print(nm)
        await pg.evaluate("()=>document.querySelector('.bar [data-act=mode][data-v=ask]').click()"); await pg.wait_for_timeout(200); await pg.screenshot(path="/tmp/ask_t0.png")
        await ev(C("rollInit","")); ok("t init asks",[await ev(vis),await ev("()=>E().list[0].init")],[True,None]); await pg.click('#askBox [data-ask=adv]'); ok("   rolled",[await ev("()=>typeof E().list[0].init"),await ev("()=>mode")],["number","ask"])
        await ev(C("next","")); ok("next: turn opens, Ask stays",[await ev(vis),await ev("()=>mode"),await ev("()=>!document.getElementById('turnDlg').hidden")],[False,"ask",True]); await pg.wait_for_timeout(200); await pg.screenshot(path="/tmp/ask_t1.png")
        await ev(C("atk","m1|0")); await pg.wait_for_timeout(150); await pg.screenshot(path="/tmp/ask_t2.png"); n0=await ev("()=>log.length"); await pg.click('#askBox [data-ask=dis]'); ok("t attack",await ev(f"()=>[log.length>{n0},log[0].r.hit.mode,mode]"),[True,"dis","ask"])
        i=await ev("()=>routinesOf(BYNAME[E().list[0].ref]).findIndex(r=>r.list.reduce((a,x)=>a+x[0],0)===3)")
        await ev("()=>{log.length=0}"); await ev(C("multi",f"m1|{i}")); await pg.wait_for_timeout(150); await pg.click('#askBox [data-ask=adv][data-i="0"]'); await pg.click('#askBox [data-ask=dis][data-i="2"]'); await pg.screenshot(path="/tmp/ask_t3.png"); await pg.click('#askBox [data-ask=go]'); ok("t multiattack",await ev("()=>log.map(l=>l.r.hit.mode)"),["adv","norm","dis"]); print("   order",await ev("()=>log.map(l=>l.label)"))
        await ev("()=>{log.length=0}"); await ev(C("svQ","m1|dex")); await pg.click('#askBox [data-ask=adv]'); ok("t save",await ev("()=>log.length"),1)
        await ev(C("rsv","X|dex|2")); await pg.keyboard.press("Escape"); ok("t Escape closes only the question",[await ev(vis),await ev("()=>!document.getElementById('turnDlg').hidden"),await ev("()=>log.length")],[False,True,1])
        for a,v in (("rck","X|str|2"),("rs","X|Stealth|3"),("ra","X|4"),("ri","|X|1")):
            await ev(C(a,v)); g=await ev(vis); await pg.click('#askBox [data-ask=norm]'); ok("t "+a,g)
        ok("t damage is not asked",[await ev(C("rd","X|1d6|fire")),await ev(vis)],[None,False])
        ok("t errors",errs,[]); ok("t no sideways scroll",await ev("()=>document.documentElement.scrollWidth<=innerWidth"))
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
