import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else (a,"expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h in (("computer",1400,950),("tablet",820,1100),("phone",390,844)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=w<900,has_touch=w<900); pg=await cx.new_page(); E=[]; pg.on("pageerror",lambda e:E.append(str(e)[:300])); ev=pg.evaluate
            await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(1500)
            ON="()=>[...document.querySelectorAll('#diff .on')].map(x=>x.firstChild.textContent)"
            await ev("()=>{E().list.length=0;D.party={n:4,l:5};render()}"); ok("empty: nothing lit, 7 steps",[await ev(ON),await pg.locator("#diff > div").count()],[[],7]); ok("budgets of the rules kept, for 4 characters of level 5",await ev("()=>[...document.querySelectorAll('#diff div:not(.own) b')].map(x=>x.textContent.replace(/\\D/g,''))"),["2000","3000","4400"])
            await ev("()=>{window._x=BYNAME.Goblin||Object.values(BYNAME)[0];E().list.push({id:'zz',kind:'mon',ref:_x.n,name:'Z',hp:1,max:1,ac:10,init:0,conds:[]})}")
            for xp,e in ((1000,"Trivial*"),(1001,"Low"),(2000,"Low"),(2001,"Moderate"),(3001,"High"),(4400,"High"),(4401,"Deadly*"),(6600,"Deadly*"),(6601,"Extreme*"),(8800,"Extreme*"),(8801,"Overwhelming*")):
                await ev("v=>{_x.xp=v;renderDiff()}",xp); ok(f"{xp} XP: {e}",await ev(ON),[e.rstrip('*')+('*' if e.endswith('*') else '')])
                if xp==4401: ok("   text: XP left before the next step","2,199 XP left before Extreme" in await pg.inner_text("#diffTxt")); await pg.locator("#diff").scroll_into_view_if_needed(); await pg.screenshot(path=f"/tmp/df_{nm}.png")
            ok("level 1, one character",await ev("()=>{D.party={n:1,l:1};renderDiff();return [...document.querySelectorAll('#diff b')].map(x=>x.textContent)}"),["≤ 25","≤ 50","≤ 75","≤ 100","≤ 150","≤ 200","> 200"])
            ok("no sideways scroll",await ev("()=>document.documentElement.scrollWidth<=innerWidth")); ok("nothing cut in the boxes",await ev("()=>{D.party={n:12,l:20};renderDiff();return [...document.querySelectorAll('#diff div')].every(x=>x.scrollWidth<=x.clientWidth+1)}")); ok("errors",E,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
