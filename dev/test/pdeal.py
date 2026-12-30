import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"attendu",b))
        for nm,w,h,mob in (("tel",390,844,True),("tablette",820,1180,True),("ordi",1400,950,False)):
            cx=await br.new_context(viewport={"width":w,"height":h},has_touch=mob,is_mobile=mob,color_scheme="dark" if nm=="tel" else "light"); pg=await cx.new_page(); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:300])); ev=pg.evaluate
            await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(1300)
            await ev("""()=>{for(const [n,k] of [['Mektor','pc'],['Lia','pc'],['Ogre maison','custom']]){document.getElementById('pcName').value=n;document.getElementById('pcKind').value=k;document.getElementById('pcHp').value=30;ACT.pcAdd()}
              addMonster('Winter Wolf',1);addMonster('Skeleton',2);E().list.forEach(c=>{c.init={Mektor:20,Lia:3,'Ogre maison':10,'Winter Wolf':8}[c.name]??5});render()}""")
            await pg.click("#nextBtn"); await pg.wait_for_timeout(200)
            st=lambda:ev("()=>Object.fromEntries(E().list.map(c=>[c.name,c.hp]))"); B=pg.locator("#turnBox")
            async def tap(q): 
                b=B.locator(q).first; await b.scroll_into_view_if_needed(); await b.click(); await pg.wait_for_timeout(90)
            row=lambda n:f'.dl:has(b:text-is("{n}"))'
            ok(nm+": tour de Mektor, monstres seulement",await ev("()=>[document.querySelector('#turnBox h2').innerText,[...document.querySelectorAll('#turnBox .dl .dn b')].map(x=>x.innerText)]"),["Mektor",["Ogre maison","Winter Wolf","Skeleton 1","Skeleton 2"]])
            ok("  boutons gris sans montant",await ev("()=>[...document.querySelectorAll('#turnBox .dl button')].every(b=>b.disabled)"),True)
            if nm=="ordi": ok("  case prete a taper",await ev("()=>document.activeElement.id"),"pdAmt")
            await pg.fill("#pdAmt","9"); ok("  montants affiches",await ev("()=>[...document.querySelectorAll('#turnBox .dl')][1].innerText.replace(/\\n+/g,' | ')"),"Winter Wolf | AC 13 · 75 / 75 HP | −9 | ½ −4")
            await tap(row("Winter Wolf")+' [data-k="full"]'); await tap(row("Winter Wolf")+' [data-k="half"]'); await tap(row("Ogre maison")+' [data-k="full"]'); s=await st(); ok("  deux coups au loup, un a l'ogre",[s["Winter Wolf"],s["Ogre maison"]],[62,21])
            ok("  fenetre ouverte, montant garde",await ev("()=>[document.getElementById('turnDlg').hidden,document.getElementById('pdAmt').value,document.getElementById('toast').hidden]"),[False,"9",True])
            print("    ",(await B.locator(".pdh").inner_text()).replace("\n"," | ")); await tap('.pdh .tgm:nth-child(3) button'); ok("  annuler le demi",(await st())["Winter Wolf"],66)
            await pg.select_option("#pdType","Bludgeoning"); await pg.wait_for_timeout(80); ok("  squelette vulnerable: x2 en rouge",await ev("()=>{const r=[...document.querySelectorAll('#turnBox .dl')].find(x=>x.innerText.startsWith('Skeleton 1'));return [r.innerText.includes('Vulnerable'),r.querySelector('.btn-bad').innerText]}"),[True,"×2 −18"]); await pg.screenshot(path=f"/tmp/pdeal_{nm}.png")
            await tap(row("Skeleton 1")+' [data-k="dbl"]'); ok("  squelette 1 a 0, garde sa place",[(await st())["Skeleton 1"],await ev("()=>[...document.querySelectorAll('#turnBox .dl .dn b')][2].innerText")],[0,"Skeleton 1"])
            await pg.select_option("#pdType","Cold"); await pg.wait_for_timeout(80); ok("  loup immunise au froid",await ev("()=>{const r=[...document.querySelectorAll('#turnBox .dl')].find(x=>x.innerText.startsWith('Winter Wolf'));return [r.innerText.includes('Immune'),!!r.querySelector('.btn-bad')]}"),[True,False])
            await tap('[data-act="next"]'); ok("  tour suivant (creature sans stat block): joueurs d'abord, montant remis a zero",await ev("()=>[document.querySelector('#turnBox h2').innerText,document.querySelector('#turnBox .dl .dn b').innerText,document.getElementById('pdAmt').value]"),["Ogre maison","Mektor",""])
            ok("  rien ne deborde",await ev("()=>{const b=document.getElementById('turnBox');return b.scrollWidth<=b.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth}"),True); print("    ",await ev("()=>log.slice(0,3).map(l=>l.label+' '+l.det)"),errs); R.append(not errs); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
