import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"attendu",b))
        for nm,w,h,mob in (("ordi",1400,950,False),("tel",390,844,True),("tablette",1180,820,True)):
            cx=await br.new_context(viewport={"width":w,"height":h},has_touch=mob,is_mobile=mob,color_scheme="dark" if nm!="tel" else "light"); pg=await cx.new_page(); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:300])); ev=pg.evaluate
            await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(1300)
            await ev("()=>{addMonster('Winter Wolf',1);addMonster('Brown Bear',1);addMonster('Imp',1);const L=E().list;L[0].init=20;L[1].init=10;L[2].init=5;render();ACT.next();render()}"); await pg.wait_for_timeout(150)
            T=lambda:pg.inner_text("#turnBox"); D=lambda s:ev("s=>{window.__s=s;Math.random=()=>{const x=window.__s.length?window.__s.shift():.5;return x}}",s)
            seg=pg.locator("#turnBox .rmode button"); ok(nm+": 3 choix",[(await seg.nth(i).inner_text()) for i in range(await seg.count())],["Disadvantage","Normal","Advantage","Ask"])
            c=lambda n:pg.locator("#turnBox .tact",has_text=n).first.click()
            await D([.46,.9]); await c("Bite"); await pg.wait_for_timeout(120); a=await ev("()=>[...document.querySelectorAll('#turnBox .rcard:first-child .rb2')].map(x=>x.innerText.replace(/\\n+/g,' | '))"); print("    ",a); ok("  deux cases",len(a),2)
            await seg.nth(2).click(); ok("  avantage choisi partout",await ev("()=>[...document.querySelectorAll('[data-act=mode][aria-pressed=true]')].map(x=>x.dataset.v)"),["adv","adv"]); await D([.2,.7]); await c("Bite"); await pg.wait_for_timeout(120); a=await ev("()=>document.querySelector('#turnBox .rcard').innerText.replace(/\\n+/g,' | ')"); print("    ",a); ok("  avantage: garde 15",("Advantage" in a,"d20: 15 5" in a),(True,True))
            await pg.locator("#turnBox .rmode button").nth(0).click(); await D([.2,.7]); await c("Bite"); await pg.wait_for_timeout(120); a=await ev("()=>document.querySelector('#turnBox .rcard').innerText.replace(/\\n+/g,' | ')"); print("    ",a); ok("  desavantage: garde 5",("Disadvantage" in a,"d20: 5 15" in a),(True,True))
            await pg.locator("#turnBox .rmode button").nth(1).click(); await D([.99,.1]); await c("Bite"); await D([.0,.1]); await c("Bite"); await c("Cold Breath"); await pg.wait_for_timeout(120); x=await T(); ok("  critique, echec, jet de sauvegarde",("dice rolled twice" in x,"automatic miss" in x,"DC 12" in x and "Half damage on a success" in x),(True,)*3)
            await pg.wait_for_timeout(700); ok("  pas de message en double",await ev("()=>document.getElementById('toast').hidden"),True); await pg.screenshot(path=f"/tmp/rolls_{nm}.png")
            await pg.locator("#turnBox .rmode button").nth(2).click(); await pg.locator('#turnBox [data-act="next"]').click(); await pg.wait_for_timeout(150); ok("  tour suivant: retour a Normal",await ev("()=>mode"),"norm")
            await pg.locator("#turnBox .tact.multi").first.click(); await pg.wait_for_timeout(900); a=await ev("()=>[...document.querySelectorAll('#turnBox .rcard .rt b')].map(x=>x.innerText)"); ok("  Multiattack dans l'ordre",a,["Bite","Claw"]); await pg.screenshot(path=f"/tmp/multi_{nm}.png")
            await pg.locator('#turnBox [data-act="turnClose"]').first.click(); await pg.locator('.cb .atk.multi').first.click(); ok("  carte: message avec les cases",await ev("()=>!document.getElementById('toast').hidden&&document.querySelectorAll('#toast .rb2').length"),4); await pg.screenshot(path=f"/tmp/toast_{nm}.png"); await ev("()=>{ACT.ra('Bear: Bite|5');ACT.rd('Bear|1d8 + 3|Piercing');ACT.rdc('Bear|1d8 + 3|Piercing');ACT.rck('Bear|str|3')}"); ok("  journal",await ev("()=>[document.querySelectorAll('#log .rcard').length,document.querySelectorAll('#log li').length]"),[13,14])
            ok("  rien ne deborde",await ev("()=>document.documentElement.scrollWidth<=innerWidth"),True); await pg.locator("#log").scroll_into_view_if_needed(); await pg.screenshot(path=f"/tmp/log_{nm}.png"); print("    ",errs); R.append(not errs); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
