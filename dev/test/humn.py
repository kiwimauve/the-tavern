import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,str(a)[:200],"" if a==b else ("expected",b),flush=True)
        for w,h in ((1300,900),(390,844)):
            cx=await br.new_context(viewport={"width":w,"height":h}); D=await cx.new_page(); errs=[]; D.on("pageerror",lambda e:errs.append(str(e)[:300])); d=D.evaluate; await D.goto("http://localhost:8765/tools/combat-tracker/"); await D.wait_for_timeout(900)
            L=await d("()=>[...$('bType').options].map(o=>o.text)"); ok(f"{w}: filter list",["Humanoid" in L,"Humanoid NPC" in L,"or" in L],[True,True,False]); await D.select_option("#bType","Humanoid"); ok("official humanoids",await D.locator("#bList .bi").count(),26); await D.select_option("#bType","Beast"); ok("beasts still there",await D.locator("#bList .bi").count()>50); await D.select_option("#bType","")
            async def new(n,t):
                await D.click("[data-act=monNew]"); await D.fill("#mN",n); await D.select_option("#mType",t); await D.fill("#mHp","3d8+3"); v=await D.locator("#mNpcTx").is_visible(); await D.locator("#mSize").scroll_into_view_if_needed(); await D.screenshot(path=f"/tmp/hn_{w}.png"); await D.click("[data-act=monSave]"); return v
            ok("Humanoid: no NPC",[await new("Road Thug","Humanoid"),await d("()=>[BYNAME['Road Thug'].t,npcs().length]")],[False,["Medium Humanoid, Unaligned",0]])
            ok("Humanoid NPC: also on the Social page",[await new("Marta Bree","Humanoid NPC"),await d("()=>[BYNAME['Marta Bree'].t,npcs().map(n=>[n.name,n.ref])]")],[True,["Medium Humanoid (NPC), Unaligned",[["Marta Bree","Marta Bree"]]]])
            await D.select_option("#bType","Humanoid NPC"); ok("filter NPC",await D.locator("#bList .bi").count(),1); await D.select_option("#bType","Humanoid"); ok("filter Humanoid has all",await D.locator("#bList .bi").count(),28)
            await d("()=>{ACT.monEdit('Marta Bree')}"); ok("edit: type kept",await D.input_value("#mType"),"Humanoid NPC"); await D.fill("#mN","Marta Oak"); await D.click("[data-act=monSave]"); ok("renamed in both, once",await d("()=>npcs().map(n=>[n.name,n.ref])"),[["Marta Oak","Marta Oak"]])
            await d("()=>{addMonster('Marta Oak',1)}"); ok("in the fight under her name",await d("()=>[E().list[0].name,E().list[0].kind]"),["Marta Oak","mon"]); ok("fits",await d("()=>document.documentElement.scrollWidth<=innerWidth")); ok("errors",errs,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
