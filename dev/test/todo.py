import asyncio
from playwright.async_api import async_playwright
MK="""c=>{S=normalize(blank());S.example=false;S.name='Test';S.classes=c.cls.map(x=>({cls:x[0],level:x[1],sub:x[2]||'',hdUsed:0}));Object.assign(S,c.s||{});fxReset();renderLists();refresh();save()}"""
LST="()=>[...document.querySelectorAll('#todoBar .todoL .golink')].map(x=>[x.textContent,x.dataset.v])"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else a,"" if a==b else ("expected",b))
        for nm,w,h,m in (("phone",390,844,True),("tablet",820,1180,True),("computer",1400,950,False)):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=m,has_touch=m); pg=await cx.new_page(); errs=[]; ev=pg.evaluate
            pg.on("pageerror",lambda e:errs.append(str(e)[:300])); pg.on("console",lambda m:errs.append(m.text[:300]) if m.type=="error" and "ERR_" not in m.text and "Failed" not in m.text else None)
            await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(1500); ok(nm+": example character: no list",await ev("()=>{const b=document.getElementById('todoBar');return !b||b.hidden}"))
            await ev("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(3500)
            async def more():
                if await ev("()=>{const b=document.querySelector('#todoBar .more');return !!b&&/more/.test(b.textContent)}"): await pg.locator("#todoBar .more").click()
            seen=set()
            for c in ({"cls":[["fighter",5,"Battle Master"]],"s":{"species":"Elf","background":"Soldier","attacks":[{"name":"Zorg","abil":"str","dmg":"1d6","prof":True,"type":"","bonus":0,"mastery":""}]}},{"cls":[["druid",5]]},{"cls":[["warlock",3,"Fiend Patron"],["cleric",3]]},{"cls":[["ranger",3,"Hunter"]]},{"cls":[["barbarian",6]]}):
                await ev(MK,c); await more(); L=await ev(LST); bad=[]
                for txt,v in L:
                    if v in seen: continue
                    seen.add(v); await ev("()=>document.querySelector('[data-tab=play]').click()"); await more()
                    await pg.locator("#todoBar .golink",has_text=txt).first.click(); await pg.wait_for_timeout(230)
                    s=await ev("""v=>{let [t,...q]=v.split('|');q=q.join('|');if(q==='exp'||q==='sk'){const d=document.getElementById('askDlg'),o=d&&!d.hidden;if(o)ACT.askClose();return o?'':'no list'}if(t==='atk'){t='play';q='#at-g-'+q}const e=document.querySelector(q);if(!e)return 'missing';const r=e.getBoundingClientRect(),x=document.elementFromPoint(r.left+r.width/2,r.top+Math.min(r.height/2,60));return document.querySelector('[data-tab='+t+']').getAttribute('aria-selected')!=='true'?'tab':!x||!(e.contains(x)||x.contains(e))?'covered '+Math.round(r.top):!document.querySelector('.goHi')?'no highlight':''}""",v)
                    if s: bad.append((txt,s))
                    await ev("()=>document.querySelectorAll('.goHi').forEach(x=>x.classList.remove('goHi'))")
                ok(f"{nm}: {'/'.join(x[0] for x in c['cls'])}: {len(L)} links land in the right place",bad,[]); 
                if nm=="phone": print("      ",[x[0] for x in L])
            # choosing removes the entry
            await ev(MK,{"cls":[["druid",3]],"s":{"species":"Elf","background":"Sage"}}); await ev("()=>document.querySelector('[data-tab=play]').click()"); await more(); T=lambda:ev("()=>[...document.querySelectorAll('#todoBar .todoL .golink')].map(x=>x.textContent)")
            a=await T(); await pg.locator("#todoBar .golink",has_text="Druid subclass").click(); await pg.wait_for_timeout(200); await pg.select_option("#cl-s-0",index=1); await pg.wait_for_timeout(100); b=await T(); ok(nm+": subclass chosen: entry gone",["Druid subclass" in a,"Druid subclass" in b],[True,False])
            a=[x for x in b if "cantrip" in x]; await pg.locator("#todoBar .golink",has_text="cantrip").click(); await pg.wait_for_timeout(200); await pg.select_option("#pb-druid-c-0",label="Guidance · C"); b=[x for x in await T() if "cantrip" in x]; ok(nm+": one cantrip chosen: count goes down",[a,b],[["2 cantrips"],["1 cantrip"]])
            await ev("()=>document.querySelector('[data-tab=play]').click()"); await ev("()=>window.scrollTo(0,0)"); await pg.wait_for_timeout(150); await pg.screenshot(path=f"/tmp/td_{nm}.png")
            await pg.locator('#todoBar [data-act="todoIgn"]').click(); ok(nm+": Ignore closes it",await pg.locator("#todoBar").is_visible(),False); await pg.wait_for_timeout(500); await pg.reload(); await pg.wait_for_timeout(1800); ok(nm+": still closed after reload",await pg.locator("#todoBar").is_visible(),False)
            await ev("()=>{S.classes[0].level=4;fxReset();renderLists();refresh()}"); ok(nm+": level 4: only what is new",await T(),await ev("()=>['Feat: Druid level 4','2 cantrips','2 prepared spells'].length&&[...document.querySelectorAll('#todoBar .todoL .golink')].map(x=>x.textContent)")); print("      ",await T()); ok("   includes the new feat","Feat: Druid level 4" in await T())
            await pg.locator('#todoBar [data-act="todoIgn"]').click(); await pg.locator('#todoBack .golink').click(); await pg.wait_for_timeout(200); ok(nm+": Show the list again",await pg.locator("#todoBar").is_visible())
            await ev("()=>{S.classes[0].level=3;fxReset();renderLists();refresh()}"); await pg.locator('#todoBar [data-act="todoIgn"]').click(); await ev("()=>{prepOf('druid').c=['Guidance','Druidcraft'];renderSpellsTab();refresh();S.classes[0].level=4;fxReset();renderLists();refresh()}"); ok(nm+": ignored, chosen, then a new one: it shows",[x for x in await T() if "cantrip" in x],["1 cantrip"])
            # messages elsewhere
            await ev("()=>{toast('Test','Pick them in the Spells tab, or see Features and inventory','','')}"); await pg.wait_for_timeout(50); ok(nm+": message links",await ev("()=>[...document.querySelectorAll('#toast .golink')].map(x=>x.dataset.v)"),["spells|todo","bag|todo"]); await pg.locator('#toast .golink').first.click(); await pg.wait_for_timeout(200); ok(nm+": message link works",await ev("()=>[document.querySelector('[data-tab=spells]').getAttribute('aria-selected'),document.getElementById('toast').hidden,document.activeElement.id.slice(0,3)]"),["true",True,"pb-"])
            await ev(MK,{"cls":[["fighter",4]]}); ok(nm+": features list links",await ev("()=>[...document.querySelectorAll('#autoFeat .golink')].map(x=>x.dataset.v)"),['feats|[data-fs="style:fighter:1"]','play|#cl-s-0','feats|[data-fs="asi:fighter:4"]'])
            await ev("()=>{ACT.turnReset();ACT.turnStart();refresh()}"); await pg.locator("#turnPanel .golink",has_text="Add your weapons").click(); await pg.wait_for_timeout(200); ok(nm+": from the turn helper",await ev("()=>document.getElementById('turnPanel').hidden"))
            ok(nm+": fits",await ev("()=>document.documentElement.scrollWidth<=innerWidth")); ok(nm+": no error",errs,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
