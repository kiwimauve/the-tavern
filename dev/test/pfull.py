import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a,"" if a==b else ("expected",b))
        for nm,w,h,m in (("phone",390,844,True),("tablet",820,1180,True),("computer",1400,950,False)):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=m,has_touch=m); pg=await cx.new_page(); errs=[]; ev=pg.evaluate; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
            await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(1300)
            await ev("()=>{for(const [n,h] of [['Rangey',28],['Mektor',60],['Lia',20]]){document.getElementById('pcName').value=n;document.getElementById('pcHp').value=h;ACT.pcAdd()}addMonster('Lich',1);render()}")
            vis=lambda:ev("()=>[...document.querySelectorAll('[data-act=partyFull]')].map(b=>[!!b.closest('#health'),b.offsetHeight>0,b.disabled])")
            ok(nm+": everyone fine: button off",await vis(),[[True,True,True]])
            card=lambda n:pg.locator('.cb',has=pg.locator(f'input[value="{n}"]'))
            await card("Rangey").locator('[data-hpin]').fill("10"); await card("Rangey").locator('.btn-bad').first.click(); ok("   after damage the button is on",await vis(),[[True,True,False]])
            await ev("()=>{const g=n=>E().list.find(c=>c.name===n);g('Mektor').hp=0;g('Mektor').cond={Unconscious:true,Poisoned:true};g('Rangey').temp=5;g('Lich').hp=100;render()}"); s=lambda:ev("()=>E().list.map(c=>[c.name,c.hp,c.temp||0,Object.keys(c.cond||{}).filter(k=>c.cond[k]).sort().join()])"); b=await s(); await pg.wait_for_timeout(150)
            await pg.locator('#health').screenshot(path=f"/tmp/pf_{nm}.png"); await pg.locator("#health [data-act=partyFull]").click(); ok("   everyone back to full, monsters untouched",await s(),[["Rangey",28,5,""],["Mektor",60,0,"Poisoned"],["Lia",20,0,""],["Lich",100,0,""]]); ok("   button off again",await vis(),[[True,True,True]]); print("    ",(await pg.locator("#toast").inner_text()).replace("\n"," | "))
            await pg.locator('#toast [data-act="partyFullUndo"]').click(); ok("   Undo",[await s()==b,await ev("()=>document.getElementById('toast').hidden")],[True,True]); await pg.locator("#health [data-act=partyFull]").click(); ok("   again",[x[1] for x in await s()],[28,60,20,100])
            await ev("()=>{ACT.next()}"); await pg.wait_for_timeout(150); ok("   no Full HP in the turn window, no Saves in the initiative order",await ev("()=>[document.querySelectorAll('#turnBox [data-act=partyFull]').length,document.querySelectorAll('#clist [data-act^=sv],.turnbar [data-act^=sv]').length,document.querySelectorAll('#turnBox [data-act=svOpen],#turnBox [data-act=svTog]').length]"),[0,0,1]); await pg.wait_for_timeout(700); await pg.reload(); await pg.wait_for_timeout(1300); ok("   saved",[x[1] for x in await s()],[28,60,20,100]); ok(nm+": fits, no error",[await ev("()=>document.documentElement.scrollWidth<=innerWidth"),errs],[True,[]]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
