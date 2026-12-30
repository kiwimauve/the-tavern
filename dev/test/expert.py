import asyncio
from playwright.async_api import async_playwright
MK="""([c,sk,bg])=>{S=normalize(blank());S.example=false;S.name='Rangey';S.species='Lizardfolk';S.background=bg;S.classes=c.map(x=>({cls:x[0],level:x[1],sub:'',hdUsed:0}));S.abil={str:10,dex:16,con:14,int:12,wis:14,cha:10};S.skills=Object.fromEntries(sk.map(k=>[k,1]));fxReset();renderLists();refresh();document.querySelectorAll('.modal').forEach(m=>m.hidden=true);document.querySelector('[data-tab=play]').click();scrollTo(0,0)}"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else a,"" if a==b else ("expected",b))
        for nm,w,h,m in (("phone",390,844,True),("tablet",820,1180,True),("computer",1300,950,False)):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=m,has_touch=m); pg=await cx.new_page(); errs=[]; ev=pg.evaluate; pg.on("pageerror",lambda e:errs.append(str(e)[:300])); pg.on("console",lambda m:errs.append(m.text[:300]) if m.type=="error" and "ERR_" not in m.text and "Failed" not in m.text else None)
            await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(1500)
            opt=lambda:ev("()=>[...document.querySelectorAll('#askDlg:not([hidden]) .cdslot b')].map(x=>x.textContent)")
            async def tap(t):
                if await ev("()=>{const b=document.querySelector('#todoBar .more');return !!b&&/more/.test(b.textContent)}"): await pg.click("#todoBar .more")
                await pg.locator("#todoBar .golink",has_text=t).click(); await pg.wait_for_timeout(300)
            await ev(MK,[[["ranger",3]],["stealth","survival","perception","nature","insight"],"Guide"]); await tap("Expertise: choose 1 skill"); ok(nm+": ranger 3: list of proficient skills",await opt(),["Insight","Nature","Perception","Stealth","Survival"]); print("     ",(await pg.locator("#askDlg").inner_text()).replace("\n"," | ")[:420]); await pg.screenshot(path=f"/tmp/ex_{nm}.png")
            b=await ev("()=>skillBonus('stealth')"); await pg.click('#askDlg [data-v="stealth"]'); await pg.wait_for_timeout(200); ok("   chosen: doubled, entry gone, no window",[await ev("()=>skillBonus('stealth')")-b,await ev("()=>[...document.querySelectorAll('#todoBar .golink')].some(x=>/Expertise/.test(x.textContent))"),await opt()],[2,False,[]])
            await ev(MK,[[["rogue",6]],["stealth","survival","perception","nature","insight","acrobatics"],"Guide"]); await tap("Expertise: choose 4 skills"); 
            for k in ("stealth","insight","nature","perception"): await pg.click(f'#askDlg [data-v="{k}"]'); await pg.wait_for_timeout(150)
            ok(nm+": rogue 6: four in a row, then it closes",[await ev("()=>Object.values(S.skills).filter(x=>x===2).length"),await opt()],[4,[]])
            await ev(MK,[[["wizard",2]],["arcana","history","stealth","insight"],"Sage"]); await tap("Expertise"); ok(nm+": wizard: Scholar skills only",await opt(),["Arcana","History"])
            await pg.click('#askDlg [data-act="askClose"]'); ok("   can be closed",await opt(),[])
            await ev(MK,[[["ranger",1]],["stealth","survival"],"Guide"]); await tap("Proficiency: choose 3 skills"); o=await opt(); ok(nm+": skills: class list first",[len(o),"Stealth" in o,await ev("()=>document.querySelector('#askDlg .cdslot').innerText.includes('on the Ranger list')")],[16,False,True]); await pg.click('#askDlg .cdslot >> nth=0'); await pg.wait_for_timeout(200); ok("   next one opens",(await ev("()=>document.getElementById('askT').textContent")),"Proficiency: choose 2 skills")
            await pg.click('#askDlg [data-act="askClose"]'); ok(nm+": fits, no error",[await ev("()=>document.documentElement.scrollWidth<=innerWidth"),errs],[True,[]]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
