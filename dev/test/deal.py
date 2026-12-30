import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"attendu",b))
        for nm,w,h,mob in (("tel",390,844,True),("tablette",820,1180,True),("ordi",1400,950,False)):
            cx=await br.new_context(viewport={"width":w,"height":h},has_touch=mob,is_mobile=mob,color_scheme="dark" if nm=="tel" else "light"); pg=await cx.new_page(); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:300])); ev=pg.evaluate
            await pg.goto("http://localhost:8765/tools/combat-tracker/"); await pg.wait_for_timeout(1300)
            await ev("""()=>{for(const [n,i,ac] of [['Mektor',12,18],['Lia',8,15]]){document.getElementById('pcName').value=n;document.getElementById('pcAc').value=ac;document.getElementById('pcHp').value=30;ACT.pcAdd()}
              addMonster('Winter Wolf',1);addMonster('Skeleton',1);E().list.forEach(c=>{c.init={Mektor:12,Lia:8,'Winter Wolf':20,Skeleton:5}[c.name]});E().list[0].conc=true;E().list[0].temp=5;render();ACT.next();render();Math.random=()=>.5}""")
            st=lambda:ev("()=>Object.fromEntries(E().list.map(c=>[c.name,[c.hp,c.temp||0]]))"); L=pg.locator
            async def tap(q): 
                b=L("#turnBox").locator(q).first; await b.scroll_into_view_if_needed(); await b.click(); await pg.wait_for_timeout(100)
            await tap('.ht:has-text("Mektor")'); await pg.fill("#thp","12"); await tap('[data-act="thp"][data-v="dmg"]'); s=await st(); ok(nm+": 12 degats a Mektor (5 PV temp)",s["Mektor"],[23,0]); print("    ",(await L(".tgt").inner_text()).replace("\n"," | "))
            ok("  fenetre toujours ouverte, pas de message par-dessus",await ev("()=>[document.getElementById('turnDlg').hidden,document.getElementById('toast').hidden]"),[False,True])
            await tap('[data-act="thpUndo"]'); ok("  annuler",(await st())["Mektor"],[30,5])
            await pg.fill("#thp","9"); await tap('[data-v="half"]'); ok("  moitie de 9 = 4",(await st())["Mektor"],[30,1]); await pg.fill("#thp","20"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(80); ok("  Entree = degats",(await st())["Mektor"],[11,0]); await pg.fill("#thp","50"); await tap('[data-v="heal"]'); ok("  soin limite au maximum",(await st())["Mektor"],[30,0]); await pg.fill("#thp","6"); await tap('[data-v="temp"]'); ok("  PV temporaires",(await st())["Mektor"],[30,6])
            await tap('.tact:has-text("Bite")'); await tap('.deal'); a=(await L(".deals").first.inner_text()).replace("\n"," | "); print("    ",a[:300]); ok("  joueurs d'abord",await ev("()=>[...document.querySelectorAll('.deals .dn b')].map(x=>x.innerText)"),["Mektor","Lia","Skeleton"])
            n=await ev("()=>log.find(l=>l.r).r.dmg.sum"); await tap('.dl:has-text("Lia") .btn-bad'); ok(f"  morsure {n} sur Lia",(await st())["Lia"],[30-n,0]); await pg.screenshot(path=f"/tmp/deal_{nm}.png")
            await tap('.dl:has-text("Lia") button'); ok("  annuler",(await st())["Lia"],[30,0])
            await tap('.tact:has-text("Cold Breath")'); await tap('.rcard:has-text("Cold Breath") .deal'); n=await ev("()=>log.find(l=>l.r).r.dmg.sum"); await tap('.rcard:has-text("Cold Breath") .dl:has-text("Mektor") .btn-bad'); await tap('.rcard:has-text("Cold Breath") .dl:has-text("Lia") button:has-text("½")'); s=await st(); ok(f"  souffle {n}: Mektor plein, Lia moitie",[s["Mektor"],s["Lia"]],[[30+6-n,0],[30-n//2,0]])
            await pg.locator('#turnBox [data-act="next"]').click(); await pg.wait_for_timeout(120); ok("  tour du joueur: on peut blesser le squelette",await L("#turnBox .ht").count(),4); await tap('.ht:has-text("Skeleton")'); await pg.fill("#thp","99"); await tap('[data-act="thp"][data-v="dmg"]'); ok("  squelette a 0",(await st())["Skeleton"],[0,0])
            ok("  rien ne deborde",await ev("()=>{const b=document.getElementById('turnBox');return b.scrollWidth<=b.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth}"),True)
            await tap('[data-act="turnClose"]'); await pg.wait_for_timeout(100); i=L(".cb",has=L('input[value="Lia"]')); await i.locator(".hpin").fill("3"); await i.locator('[data-act="dmg"]').click(); ok("  carte: comme avant, avec message",[(await st())["Lia"][0],await ev("()=>document.getElementById('toast').hidden")],[30-n//2-3,False])
            await pg.wait_for_timeout(500); await pg.reload(); await pg.wait_for_timeout(1200); ok("  garde apres rechargement",(await st())["Skeleton"],[0,0]); print("    ",errs); R.append(not errs); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
