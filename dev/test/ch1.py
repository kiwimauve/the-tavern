import asyncio
from playwright.async_api import async_playwright
MK=open('/home/claude/test/sum.py').read()
exec(MK[MK.index('MK=open'):MK.index('async def main')])
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await (await br.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True)).new_page(); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:300])); ev=pg.evaluate;R=[]
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"attendu",b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500)
        async def mk(hp,mx=30,tmp=0,s=0,f=0): await ev(MK,[dict(cls=[["fighter",5]])]); await ev("([h,m,t,s,f])=>{S.effects=[];S.conditions={};S.hpMax=m;S.hp=h;S.hpTemp=t;S.deathS=s;S.deathF=f;const d=document.getElementById('askDlg');if(d)d.hidden=true;refresh()}",[hp,mx,tmp,s,f]); return await ev("()=>hpMax()")
        async def hit(n): 
            await ev("n=>{document.getElementById('hpAmt').value=n;document.getElementById('dmgType').value=''}",str(n)); await pg.locator('[data-act="dmg"]:visible').first.click(); await pg.wait_for_timeout(150)
        st=lambda:ev("()=>[S.hp,S.hpTemp,S.deathS,S.deathF]"); ask=lambda:ev("()=>{const d=document.getElementById('askDlg');return !!d&&!d.hidden}")
        m=await mk(10); print("max",m)
        await hit(10+m-1); ok("tombe a 0, reste max-1: vivant",await st(),[0,0,0,0]); ok("  pas de question",await ask(),False)
        await mk(10); await hit(10+m); ok("reste = max: mort",await st(),[0,0,0,3]); print("    ",await pg.inner_text("#toast"))
        await mk(10,tmp=5); await hit(5+10+m-1); ok("PV temporaires comptes d'abord",await st(),[0,0,0,0])
        await mk(0); await hit(4); ok("degats a 0 PV: 1 echec",await st(),[0,0,0,1]); ok("  question critique",await ask(),True); await pg.locator("#askDlg .cdslot",has_text="It was a Critical").tap(); ok("  critique: 2 echecs",await st(),[0,0,0,2])
        await hit(4); ok("3e echec: mort, sans question",[(await st())[3],await ask()],[3,False]); print("    ",await pg.inner_text("#toast"))
        await mk(0,s=3); await hit(2); ok("Stable puis degats: 1 echec, succes remis a 0",await st(),[0,0,0,1]); await pg.locator("#askDlg header button").tap(); ok("  fermer avec le X garde 1 echec",await st(),[0,0,0,1])
        await mk(0,tmp=5); await hit(3); ok("PV temporaires absorbent tout: pas d'echec",await st(),[0,2,0,0])
        await mk(0); await hit(m); ok("a 0 PV, degats = max: mort",await st(),[0,0,0,3])
        await mk(20); await hit(5); ok("degats normaux",await st(),[15,0,0,0])
        await mk(20); await ev("()=>{S.conditions={prone:true};ACT.initYes('now');refresh();ACT.turnMove&&0}"); T=lambda:pg.inner_text("#turnPanel .mv")
        print("    ",(await T()).replace("\n"," ")); d=pg.locator('#turnPanel button',has_text="Dash").first; await d.scroll_into_view_if_needed(); await d.click(); await pg.wait_for_timeout(100); await pg.locator('#turnPanel [data-v="stand"]').click(); ok("Dash puis se lever: 15 ft de moins sur 60","45 / 60 ft" in await T(),True); await ev("()=>ACT.turnEndFight()")
        for s,f,w in ((3,0,"Stable"),(0,3,"dead"),(1,1,"Roll the death save")):
            await mk(0,s=s,f=f); await ev("()=>{ACT.initYes('now');refresh()}"); ok("aide de tour: "+w,w in await pg.inner_text("#turnPanel"),True); await ev("()=>ACT.turnEndFight()")
        print(sum(R),"/",len(R),errs); await br.close()
asyncio.run(main())
