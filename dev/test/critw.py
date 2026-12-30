import asyncio,re
from playwright.async_api import async_playwright
MK=open('/home/claude/test/sum.py').read()
exec(MK[MK.index('MK=open'):MK.index('async def main')])
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await (await br.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True)).new_page(); ev=pg.evaluate; R=[];errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"expected",b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500); await ev("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(4000)
        # d6 -> 4, d8 -> 5 with Math.random .5
        async def mk(cls,**o):
            await ev(MK,[dict(cls=cls,**o)]); await ev("()=>{S.critDbl=false;S.effects=[];S.riders={};S.feats=S.feats||[];S.attacks=[{name:'Rapier',abil:'dex',prof:true,bonus:'',dmg:'1d8',type:'piercing',dmgBonus:''}];S.abil.dex=18;S.hpMax=S.hp=40;fxReset();renderLists();refresh();Math.random=()=>.5}")
        L=lambda:ev("()=>[log[0].label,log[0].det,log[0].total]")
        async def way(v): await ev("()=>document.querySelector('[data-tab=bag]').click()"); q=pg.locator(f'[name=critWay][value={v}]'); await q.scroll_into_view_if_needed(); await q.click(); await pg.wait_for_timeout(80)
        await mk([["fighter",5]]); print("   ",await ev("()=>Object.keys(S.attacks[0]).join()"))
        await ev("()=>document.querySelector('[data-tab=bag]').click()"); ok("default: twice",await pg.is_checked("[name=critWay][value=twice]"),True)
        await ev("()=>ACT.dmgRoll(0)"); n=await L(); print("   ",n); await ev("()=>ACT.critRoll(0)"); a=await L(); print("   ",a); ok("twice: 2d8 rolled",("2d8 [5, 5]" in a[1],a[2]-n[2]),(True,5))
        await way("double"); await pg.wait_for_timeout(700); await pg.screenshot(path="/tmp/crit.png"); await ev("()=>ACT.critRoll(0)"); a=await L(); print("   ",a); ok("double: 1d8 x2, modifier once",("1d8 [5] ×2" in a[1],a[2]-n[2]),(True,5)); await ev("()=>ACT.dmgRoll(0)"); ok("normal damage unchanged",(await L())[2],n[2])
        await ev("()=>{const s=[.5,.99];Math.random=()=>s.shift()??.0;ACT.critRoll(0)}"); print("   ",await L())
        await mk([["rogue",5]]); await ev("()=>{const r=classMech().riders.find(x=>/Sneak/.test(x.n));S.riders={[r.key]:true}}"); await way("double"); await ev("()=>ACT.critRoll(0)"); a=await L(); print("   ",a); ok("Sneak Attack doubled too","3d6 [4, 4, 4] ×2" in a[1],True)
        await mk([["druid",8]]); await ev("()=>{S.forms=['Wolf'];ACT.wsGo('Wolf')}"); await way("double"); await ev("()=>ACT.critRoll('b0')"); a=await L(); print("   ",a); ok("beast bite","1d6 [4] ×2" in a[1],True)
        await mk([["wizard",5]]); await ev("()=>{S.critDbl=true;save()}"); await pg.wait_for_timeout(1200); await pg.reload(); await pg.wait_for_timeout(3000); ok("kept after reload",[await ev("()=>S.critDbl"),await pg.is_checked("[name=critWay][value=double]")],[True,True])
        ok("fits the screen",await ev("()=>document.documentElement.scrollWidth<=innerWidth"),True)
        print(sum(R),"/",len(R),errs); await br.close()
asyncio.run(main())
