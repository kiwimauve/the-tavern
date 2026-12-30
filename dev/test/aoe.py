import asyncio,json,subprocess,time
from playwright.async_api import async_playwright
SRC=open('/home/claude/test/online2.py').read(); exec(SRC[SRC.index('FAKE='):SRC.index('async def main')])
B="http://localhost:8765/"; R=[]; RULES="/home/claude/the-tavern/firestore.rules"
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
MK="()=>{newChar();S.name='Aria';S.classes=[{cls:'cleric',level:5,sub:'',hdUsed:0}];S.abil.wis=16;S.hpMax=30;S.hp=22;renderLists();refresh();saveNow()}"
C="E().list.find(c=>c.name==='Aria')"
import re
H=open('/home/claude/the-tavern/tools/character-sheet/index.html',encoding='utf-8').read(); OFF=json.loads(re.search(r'const OFFICIAL=(\{.*?\});\n',H,re.S)[1])
async def main():
    sv=subprocess.Popen(["node","/home/claude/test/fakefire.js",RULES],stdout=subprocess.PIPE); sv.stdout.readline()
    try:
      async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        async def dev(who,w,h,mob=False):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob); await cx.add_init_script(FAKE%json.dumps(who)); pg=await cx.new_page(); pg.errs=[]; pg.on("pageerror",lambda e:pg.errs.append(str(e)[:400])); return cx,pg
        cd,D=await dev("dm",1300,850); await D.goto(B+"tools/combat-tracker/"); await D.wait_for_timeout(1200); d=D.evaluate
        SP=await d("()=>AOE.SPELLS"); bad=[]; AB=dict(str='Strength',dex='Dexterity',con='Constitution',int='Intelligence',wis='Wisdom',cha='Charisma')
        for s in SP:
            o=OFF.get(s[0])
            if not o: bad.append((s[0],'unknown')); continue
            t=' '.join(x[1] for x in o['p'])
            if f"Level {s[1]} " not in o['h']: bad.append((s[0],'level'))
            if AB[s[2]]+' saving throw' not in t: bad.append((s[0],'save'))
            for q in filter(None,s[3].split(' + ')):
                k,ty=q.split(' ')
                if f"{k} {ty.capitalize()} damage" not in t and s[0]!='Delayed Blast Fireball': bad.append((s[0],q))
            if s[4] and not re.search(r'increases? by '+s[4].rstrip('*'),t): bad.append((s[0],'upcast '+s[4]))
            if not s[4] and re.search(r'damage increases by \d+d\d+ for each spell slot',t): bad.append((s[0],'upcast missing'))
            if s[0]!='Earthquake' and bool(s[5])!=bool(re.search(r'half (as much|the initial) damage',t)): bad.append((s[0],'half'))
            if len(s)>8 and s[8] and s[8]+' condition' not in t: bad.append((s[0],s[8]))
        ok(f"{len(SP)} spells as in the SRD",bad,[])
        ok("upcast",await d("()=>['Fireball','Flame Strike','Ice Storm','Circle of Death'].map(n=>{const s=AOE.SPELLS.find(x=>x[0]===n);return AOE.atLevel(s,s[1]+2)})"),["10d6 fire","7d6 fire + 7d6 radiant","4d10 bludgeoning + 4d6 cold","12d8 necrotic"])
        ok("damage text",await d("()=>['28 fire','2d6+3 cold','5d6 fire + 5d6 rad','8d6','abc','3d6 fir and 2d4 acid'].map(x=>{const p=AOE.parse(x);return p&&p.map(q=>[q.k,q.f,q.b,q.t])})"),[[[0,0,28,"fire"]],[[2,6,3,"cold"]],[[5,6,0,"fire"],[5,6,0,"radiant"]],[[8,6,0,""]],None,[[3,6,0,"fire"],[2,4,0,"acid"]]])
        Hj="(o,ok,D,S)=>AOE.hurt(Object.assign({r:[],i:[],v:[],conds:[]},o),ok,Object.assign({ab:'dex',half:true},S||{}),D).n"
        ok("save, then resistance, then vulnerability",await d("()=>{const h="+Hj+",F=[{t:'fire',sum:27}],M=[{t:'fire',sum:15},{t:'radiant',sum:11}];return [h({},false,F),h({},true,F),h({r:['fire']},false,F),h({r:['fire']},true,F),h({i:['fire']},false,F),h({v:['fire']},true,F),h({r:['fire'],v:['fire']},false,F),h({i:['fire']},false,M),h({r:['radiant']},true,M),h({ev:true},true,F),h({ev:true},false,F),h({},true,F,{half:false}),h({conds:['Petrified']},false,F)]}"),[27,13,13,6,0,26,26,11,9,0,13,0,13])
        n=await d("()=>{const L=BEST.flatMap(m=>AOE.fromBlock(m.n,m.s));window._l=L;return L.length}"); ok("abilities found in the bestiary",n>=90,True); ok("dragon breath",await d("()=>{const m=BYNAME['Adult Red Dragon'];return AOE.fromBlock('X',m.s).find(x=>/Breath/.test(x.n))}"),{"n":"X: Fire Breath","ab":"dex","dc":21,"dmg":"17d6 fire","half":1,"cond":"","rn":0,"k":"cone","ft":60,"mag":False}); print("   sample:",await d("()=>_l.filter((x,i)=>i%13===0).map(x=>[x.n,x.dc,x.dmg,x.cond,x.rn,x.k,x.ft].join(' '))")); ok("all readable",await d("()=>_l.filter(x=>!AOE.parse(x.dmg)||!x.dmg&&!x.cond||!x.ft)"),[])
        # ---- the tracker alone
        await d("()=>{D.popup=false;addMonster('Goblin Warrior',1);addMonster('Adult Red Dragon',1);addMonster('Fire Elemental',1);addMonster('Skeleton',1);TRK.addPc({name:'Borin',max:40,ac:18});E().list.forEach((c,i)=>c.init=20-i);render();save()}")
        ok("not in the initiative bar any more",await D.locator(".turnbar [data-act=aoe]").count(),0); await d("()=>{ACT.turnWin(E().list[0].id)}"); await D.click("#turnBox [data-act=aoe]"); ok("monsters chosen, players not",await d("()=>[...document.querySelectorAll('[data-aop]')].map(x=>x.checked)"),[True,True,True,True,False]); await D.check(".aoP .aoT:nth-child(5) input[type=checkbox]"); await D.fill("[data-aob]","-20"); await D.press("[data-aob]","Tab"); await D.select_option("#aoS",label="Fireball"); await D.select_option("#aoL","5"); ok("level 5",await D.input_value("#aoDm"),"10d6 fire"); await D.click(".aoGo"); ok("no DC: asked","Type the DC" in await D.inner_text("#aoSay")); await D.fill("#aoDc","15"); await D.check("#aoH"); await d("()=>{Math._r=Math.random;Math.random=()=>.5}"); await D.click(".aoGo"); await d("()=>{Math.random=Math._r}"); await D.wait_for_timeout(100); await D.screenshot(path="/tmp/ao1.png")
        # d20=11, d6=4 -> 40 fire. goblin +2 fails; dragon dex save; elemental +3 fails, immune; skeleton +3
        v=await d("()=>[...document.querySelectorAll('.aoR')].map(r=>[r.querySelector('.aoI b').innerText,r.classList.contains('ok'),Number(r.querySelector('[data-aon]').value)])"); print("  ",v); byn={x[0]:x[1:] for x in v}; ok("goblin full, dragon and elemental immune, Borin with typed bonus fails",[byn["Goblin Warrior"],byn["Adult Red Dragon"][1],byn["Fire Elemental"][1],byn["Borin"]],[[False,40],0,0,[False,40]])
        await D.locator(".aoR",has_text="Skeleton").locator("[data-ao=flip]").click(); sk=await d("()=>Number([...document.querySelectorAll('.aoR')].find(r=>/Skeleton/.test(r.innerText)).querySelector('[data-aon]').value)"); ok("result changed by hand",sk,60-byn["Skeleton"][1] if byn["Skeleton"][1] in(20,40) else -1); await D.locator(".aoR",has_text="Borin").locator("[data-aon]").fill("7"); await D.click("[data-ao=hit]"); ok("dealt",await d("()=>E().list.map(c=>[c.name,c.max-c.hp])"),[["Goblin Warrior",10],["Adult Red Dragon",0],["Fire Elemental",0],["Skeleton",13],["Borin",7]]); await D.click("[data-ao=undo]"); ok("undo all",await d("()=>E().list.every(c=>c.hp===c.max&&!c.dead)"))
        # condition only, legendary resistance
        await D.select_option("#aoS",label="Hypnotic Pattern"); await D.fill("#aoDc","30"); await D.press("#aoDc","Tab"); await D.click(".aoGo"); ok("elemental can't be... undead skeleton can be charmed; no damage boxes",await D.locator("[data-aon]").count(),0); await D.locator(".aoR",has_text="Adult Red Dragon").locator("[data-ao=lr]").click(); await D.click("[data-ao=hit]"); ok("Charmed for 10 rounds, not the dragon",await d("()=>E().list.map(c=>[c.name,!!(c.cond||{}).Charmed,FXL.cLeft(c,'Charmed'),c.lr||0])"),[["Goblin Warrior",True,10,0],["Adult Red Dragon",False,0,1],["Fire Elemental",True,10,0],["Skeleton",True,10,0],["Borin",True,10,0]]); await D.click("[data-ao=undo]"); ok("undo",await d("()=>E().list.some(c=>(c.cond||{}).Charmed)"),False)
        # dragon's breath from the list
        await D.select_option("#aoS",label="Adult Red Dragon: Fire Breath"); ok("breath: DC and dice of the block, not magical",[await D.input_value("#aoDc"),await D.input_value("#aoDm"),await D.is_checked("#aoM")],["21","17d6 fire",False]); await D.keyboard.press("Escape"); ok("Escape closes",await D.locator("#aoeDlg").is_visible(),False)
        # ---- linked sheet with resistance, on the map
        await d("()=>{document.getElementById('turnDlg').hidden=true}"); await D.click("#pgD summary"); await D.fill("#pgN","Friday"); await D.click("[data-pg=start]"); code=await wait(D,"()=>D.game&&D.game.code"); ca,A=await dev("aria",390,844,True); a=A.evaluate; await A.goto(B+"tools/character-sheet/?join="+code); await A.wait_for_timeout(1500); await a(MK); await a("()=>{S.defRes='fire';S.hp=30;refresh();save()}"); await A.wait_for_timeout(500); await a("()=>ACT.glShow()"); await A.click("[data-act=glJoin]"); await D.click("#toast [data-pg=ok]")
        ok("the sheet's saves and resistances arrive",await wait(D,"()=>{const c="+C+";return c.def&&[c.def.sv,c.def.r,c.def.dc]}"),[await a("()=>['str','dex','con','int','wis','cha'].map(k=>saveBonus(k))"),["fire"],await a("()=>8+pb()+mod('wis')")])
        await a("()=>{S.effects.push({id:'bb',name:'Bless',perm:false,on:true,du:'min',q:1,left:10,clk:true,conc:false,note:'',fx:{saveDie:'1d4'},src:'other'});renderEffects();refresh();save()}"); ok("Bless counts",await wait(D,"()=>"+C+".def.sd"),["1d4"])
        M=await cd.new_page(); m=M.evaluate; M.errs=[]; M.on("pageerror",lambda e:M.errs.append(str(e)[:300])); await M.goto(B+"tools/game-table/"); await M.wait_for_timeout(1500); await M.keyboard.press("Escape"); await M.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await M.wait_for_timeout(1500); await M.click("[data-act=placeAll]")
        await m("()=>{const t=M().tok,L=creatures(),at=(n,x,y)=>{const k=t[L.find(c=>c.name===n).id];k.x=x;k.y=y};L.forEach(c=>{t[c.id].x=22;t[c.id].y=14});at('Aria',6,6);at('Goblin Warrior',7,6);at('Borin',10,6);M().areas.push({id:'ar',k:'sphere',ft:5,x:7,y:7,a:0,c:'#c33'});addOwn({name:'Bandit',kind:'mon',hp:9,max:9},1);const o=M().own[0];M().tok[o.id].x=7;M().tok[o.id].y=7;sel=null;selArea='ar';drawUi()}")
        await M.click("[data-act=aSpell]"); ok("who is in the area",sorted(await m("()=>[...document.querySelectorAll('[data-aop]')].filter(x=>x.checked).map(x=>x.closest('label').innerText.trim())")),["Aria","Bandit","Goblin Warrior"]); await M.select_option("#aoS",label="Fireball"); ok("the area takes the size of the spell, Borin is in it now",[await m("()=>[M().areas[0].k,M().areas[0].ft]"),await M.locator(".aoT.aoY").count()],[["sphere",20],4]); await M.fill("#aoDc","30"); await M.press("#aoDc","Tab"); await m("()=>{Math._r=Math.random;Math.random=()=>.5}"); await M.click(".aoGo"); await m("()=>{Math.random=Math._r}"); await M.wait_for_timeout(100); await M.screenshot(path="/tmp/ao2.png"); await M.click("[data-ao=hit]")
        ok("32 fire: Aria resists",await m("()=>['Aria','Goblin Warrior','Borin','Bandit'].map(n=>{const c=creatures().find(c=>c.name===n);return c.max-c.hp})"),[16,10,32,9]); ok("on her sheet, once",await wait(A,"()=>S.hp===14")); await A.wait_for_timeout(1500); ok("   and it stays",await a("()=>S.hp"),14); await M.click("[data-ao=undo]"); ok("undo: everyone back, the sheet too",[await m("()=>creatures().every(c=>c.hp===c.max)"),await wait(A,"()=>S.hp===30")],[True,True])
        await M.set_viewport_size({"width":390,"height":844}); await M.wait_for_timeout(200); await M.screenshot(path="/tmp/ao3.png"); ok("phone: fits",await m("()=>document.querySelector('#aoeDlg').scrollWidth<=innerWidth"))
        ok("errors",D.errs+A.errs+M.errs,[]); ok("refused",(await d("()=>window.__deny||[]"))+(await a("()=>window.__deny||[]")),[]); print(sum(R),"/",len(R)); await br.close()
    finally: sv.kill()
asyncio.run(main())
