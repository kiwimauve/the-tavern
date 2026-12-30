import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a,"" if a==b else ("expected",b))
        for nm,w,h,m in (("phone",390,844,True),("small",360,740,True),("tablet",820,1180,True),("tabletL",1180,820,True),("computer",1300,950,False)):
            cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=m,has_touch=m); pg=await cx.new_page(); errs=[]; ev=pg.evaluate; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
            await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(1500)
            await ev("()=>{S=normalize(blank());S.example=false;S.name='Rangey';S.classes=[{cls:'ranger',level:3,sub:'',hdUsed:0}];S.abil.wis=14;S.hpMax=128;S.hp=128;S.skills={perception:1};fxReset();renderLists();refresh();document.getElementById('tcBtn').hidden=true;document.getElementById('tcBtn').style.display='none';scrollTo(0,0)}")
            ok(nm+": passive in the bar",await pg.locator("#tPass").inner_text(),"14"); await pg.wait_for_timeout(200); await pg.screenshot(path=f"/tmp/pp_{nm}.png",clip={"x":0,"y":0,"width":w,"height":230})
            ok("   expertise, then Poisoned",await ev("()=>{const o=[];S.skills.perception=2;refresh();o.push(tPass.textContent);ACT.cond('poisoned');refresh();o.push(tPass.textContent,passive.textContent,tPass.style.color);return o}"),["16","11","11","var(--bad)"])
            await pg.click(".stPP"); ok("   tap explains it",await ev("()=>document.getElementById('infoTitle').textContent"),"Passive Perception")
            await ev("()=>document.getElementById('infoDlg').hidden=true"); ok("   same row, fits",await ev("""()=>{const t=e=>Math.round(e.getBoundingClientRect().top),a=tAc.closest('.stat'),b=document.querySelector('.stPP'),s=document.querySelector('.bar .seg'),r=b.getBoundingClientRect();return [Math.abs(t(a)-t(b))<4||innerWidth===820,b.scrollWidth<=b.clientWidth,r.right<=innerWidth,document.documentElement.scrollWidth<=innerWidth]}"""),[True]*4)
            if nm in ("phone","small"): ok("   Dis./Norm./Adv. on the same row",await ev("()=>Math.abs(document.querySelector('.bar .seg').getBoundingClientRect().top-tAc.closest('.stat').getBoundingClientRect().top)<16"))
            print("     bar height",await ev("()=>document.querySelector('.bar').offsetHeight"),"seg same row",await ev("()=>Math.abs(document.querySelector('.bar .seg').getBoundingClientRect().top-tAc.closest('.stat').getBoundingClientRect().top)<16"),errs); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
