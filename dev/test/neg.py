import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a,"" if a==b else ("expected",b))
        for nm,w,h,m in (("phone",390,844,True),("tablet",820,1180,True),("computer",1400,950,False)):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=m,has_touch=m); pg=await cx.new_page(); errs=[]; ev=pg.evaluate; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
            await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(1300)
            await pg.fill("#pcName","Rangey"); await pg.fill("#pcInit","2"); await pg.locator("#pcInit + .neg").click(); ok(nm+": bonus with ±",await pg.input_value("#pcInit"),"-2"); await pg.click('[data-act="pcAdd"]')
            ok("   saved in the party and the encounter",await ev("()=>[D.roster[0].initB,E().list[0].initB,document.querySelector('#clist .ini span').textContent]"),[-2,-2,"init −2"])
            await pg.fill("#pcName","Ogre maison"); await pg.select_option("#pcKind","custom"); await pg.click('[data-act="pcAdd"]')
            ok("   no ± in the initiative order",await ev("()=>document.querySelectorAll('#clist .neg').length"),0)
            await pg.locator('#clist .cb [data-cf=init]').first.fill("14"); await ev("()=>document.activeElement.blur()"); await pg.wait_for_timeout(250); ok("   initiative typed",await ev("()=>E().list.map(c=>c.init).includes(14)"),True)
            ok("   no error",errs,[]); await pg.screenshot(path=f"/tmp/nb_{nm}.png"); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
