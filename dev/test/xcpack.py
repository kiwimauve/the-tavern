# class of the locked content, without the text of a book (invented class: the one of xclass.py)
import asyncio,json,re,sys
from playwright.async_api import async_playwright
sys.path.insert(0,'/home/claude/test'); import lockclass
TXT=re.search(r'TXT="""(.*?)"""',open('/home/claude/test/xclass.py').read(),re.S)[1].replace("Once per turn, you can add 1.\n","Once per turn, you can add 1.\n\nLevel 3: Clock Model\nWhen you build your clock, choose one of the following clock models: Cuckoo, Grand, or Pocket.\nCuckoo. As a Bonus Action, it sings. You can do so a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Short or Long Rest.\nGrand. You gain Resistance to Cold and Thunder damage.\nPocket. Your Speed increases by 5 feet.\n").replace("Level 7: Bright Idea","Level 4: Ability Score Improvement\nYou gain a feat. You gain this feature again at Tinkerer levels 8, 12, and 16.\n\nLevel 7: Bright Idea"); R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else (a,"expected",b),flush=True)
MK="([c,l,s])=>{S=normalize(blank());S.example=false;S.name='Tin';S.classes=[{cls:c,sub:s,level:l,hdUsed:0}];Object.assign(S.abil,{str:10,dex:14,con:14,int:18});S.hpMax=40;S.hp=40;fxReset();renderLists();refresh();save()}"
SEE="()=>[classMech().res.map(r=>[r.key,r.name,r.max,r.reset]),defenses().res,[...alwaysSet()],armTrain(),FEAT.x_tinkerer,SUBS.x_tinkerer,PREP.x_tinkerer,XPW.x_tinkerer.filter(x=>!/^Ability Score/.test(x.t)).map(x=>[x.k,x.l,x.sub,x.t,x.p.k,x.p.u||0,x.p.once])]"
async def main():
    full=await lockclass.read(TXT); bare=full["bare"]; ok("no text left",lockclass.texts(bare),[]); js=json.dumps(bare); ok("   no sentence either",[x for x in ("gadget. You","push a creature","can add 1","again at") if x in js],[])
    _,m,_,d=lockclass.opened(); d["xc"]=[bare]
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); U="http://localhost:8765/tools/character-sheet/"
        for nm,w,h in (("computer",1500,1000),("tablet",820,1180)):
            print(nm); E=[]
            async def page(pack,own=None):
                cx=await br.new_context(viewport={"width":w,"height":h}); pg=await cx.new_page(); pg.on("pageerror",lambda e:E.append(str(e)[:300])); await pg.goto(U)
                await pg.evaluate("([k,t,o])=>{if(t)localStorage.setItem(k,t);if(o)localStorage.setItem('dnd-2024-roster-v1:classes',o);}",["tavern.pack."+m["pid"],json.dumps(d) if pack else "",json.dumps({"x_tinkerer":dict(full["full"],u=1700000000000)}) if own else ""]); 
                if pack: await pg.evaluate("()=>localStorage.setItem('tavern.tableCode','x')")
                await pg.reload(); await pg.wait_for_timeout(1600); return pg
            a=await page(True); b=await page(False,True); c=await page(False)
            ok("not there for somebody without access",await c.evaluate("()=>!!CLASSES.x_tinkerer"),False); ok("there with access",await a.evaluate("()=>[CLASSES.x_tinkerer.n,XC.x_tinkerer.pk]"),["Tinkerer",1])
            for s in ("Boiler","Clocker"):
                for g in (a,b): await g.evaluate(MK,["x_tinkerer",7,s])
                ok(s+": same effects as the class read in the text",await a.evaluate(SEE),await b.evaluate(SEE))
            ok("the choice of a model is offered",await a.evaluate("()=>XPW.x_tinkerer.filter(x=>x.ch).map(x=>[x.f.n,x.ch])"),await b.evaluate("()=>XPW.x_tinkerer.filter(x=>x.ch).map(x=>[x.f.n,x.ch])")); ok("   three models",await a.evaluate("()=>XPW.x_tinkerer.filter(x=>x.ch).map(x=>x.ch.length)"),[3])
            ok("   each effect belongs to its model",await a.evaluate("()=>XPW.x_tinkerer.filter(x=>x.p.grp).map(x=>[x.t,x.p.grp])"),await b.evaluate("()=>XPW.x_tinkerer.filter(x=>x.p.grp).map(x=>[x.t,x.p.grp])"))
            ok("improvements at every level",(await a.evaluate("()=>FEAT.x_tinkerer.split(';').map((x,i)=>x.includes('ASI')?i+1:0).filter(Boolean)")),[4,8,12,16])
            await a.evaluate(MK,["x_tinkerer",7,"Boiler"]); ok("the site's class isn't copied in the character",await a.evaluate("()=>JSON.parse(JSON.stringify(S)).xc===undefined&&!(localStorage.getItem('dnd-2024-roster-v1:classes')||'').includes('tinkerer')"))
            t=await a.inner_text("#xcList") if await a.locator("#xcList").is_visible() else await a.evaluate("()=>$('xcList').textContent"); ok("notice in the Classes panel","without the text of the book" in t)
            await a.click('[data-tab="bag"]'); await a.click("#autoFeat [data-act=xcShow] >> nth=0"); ok("feature without text: a place to paste it",await a.locator("#xcPt").count(),1); await a.screenshot(path=f"/tmp/xp_{nm}.png")
            await a.fill("#xcPt","My own words about the gadget."); await a.click("[data-act=xcPaste]"); ok("text shown",["My own words" in await a.inner_text("#xcShow"),await a.evaluate("()=>[!!XC.x_tinkerer.pk,classMech().res.map(r=>r.name)]")],[True,[False,["Gadget","Bright Idea"]]]); await a.click("[data-act=xcShowX]")
            await a.wait_for_timeout(600); await a.reload(); await a.wait_for_timeout(1600); ok("text kept after a reload",await a.evaluate("()=>[XC.x_tinkerer.feats[0].t,S.classes[0].sub,Object.keys(S.xc||{})]"),["My own words about the gadget.","Boiler",["x_tinkerer"]])
            z=await page(True,True); ok("an imported class goes first",await z.evaluate("()=>[!!XC.x_tinkerer.pk,XC.x_tinkerer.feats[0].t.includes('Magic action')]"),[False,True])
            await z.evaluate("()=>ACT.xcDel('x_tinkerer',{dataset:{sure:'1'}})"); ok("import deleted: the site's class is back",await z.evaluate("()=>XC.x_tinkerer.pk"),1)
            ok("errors",E,[]); 
            for g in (a,b,c,z): await g.context.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
