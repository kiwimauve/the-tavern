import asyncio
from playwright.async_api import async_playwright
MK=open('/home/claude/test/sum.py').read()
exec(MK[MK.index('MK=open'):MK.index('async def main')])
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await (await br.new_context(viewport={"width":1300,"height":900})).new_page(); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:300])); ev=pg.evaluate;R=[]
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"attendu",b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500); await ev("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(4000)
        mk=lambda **o:ev(MK,[o])
        for sp,ab,want in (("Goliath",16,"480"),("Human",16,"240"),("Goliath",10,"300")):
            await mk(cls=[["fighter",5]],abil={"str":ab},sp=sp); ok(f"poids porte {sp} {ab}",want+" lb capacity" in await ev("()=>document.getElementById('invTot').textContent"),True)
        J="c=>{S.conditions=c;log.length=0;ACT.init();return log.map(x=>x.label+' '+x.det).join(' | ')}"
        await mk(cls=[["fighter",2]]); a=await ev(J,{"invisible":True}); print("      ",a); ok("Invisible: avantage","advantage:" in a and "disadvantage" not in a.split("|")[0],True)
        a=await ev(J,{"stunned":True}); print("      ",a); ok("Stunned: desavantage","disadvantage:" in a,True); a=await ev(J,{}); ok("sans condition: normal","advantage" not in a,True); a=await ev(J,{"stunned":True,"invisible":True}); ok("les deux s'annulent","advantage:" not in a,True)
        for c,w in (("stunned","30"),("grappled","0"),("paralyzed","0")):
            await mk(cls=[["fighter",2]]); await ev("c=>{S.conditions={[c]:true};ACT.initYes('now');refresh()}",c); t=await pg.inner_text("#turnPanel .mv"); ok(f"tour, {c}: deplacement",f"/ {w} ft" in t,True); await ev("()=>ACT.turnEndFight()")
        await mk(cls=[["warlock",5]],abil={"cha":18},ch={"c:warlock:inv0":"chain"}); await ev("()=>{fxReset();refresh();ACT.castN('Find Familiar')}"); await pg.wait_for_timeout(100); await pg.locator("#castDlg [data-act=castFree]").first.click(); await pg.wait_for_timeout(150); t=await pg.inner_text("#askDlg"); ok("Pact of the Chain: 8 formes speciales",t.count("Pact of the Chain"),8); await pg.locator("#askDlg .cdslot",has_text="Slaad Tadpole").click(); await pg.wait_for_timeout(200); c=await pg.inner_text(".petCard"); print("      ",c.replace("\n"," | ")[:260]); ok("Slaad Tadpole CA 12, 7 PV, Bite +4",["AC 12" in c,"7 / 7" in c,"Bite +4" in c],[True]*3)
        await mk(cls=[["wizard",3]],prep={"wizard":["Find Familiar"]}); await ev("()=>{S.conditions={};ACT.petNew()}"); await pg.locator("#askDlg .cdslot",has_text="as a Ritual").click(); await pg.wait_for_timeout(150); ok("magicien: pas de Slaad Tadpole","Slaad" in await pg.inner_text("#askDlg"),False)
        print(sum(R),"/",len(R),errs); await br.close()
asyncio.run(main())
