import asyncio
from playwright.async_api import async_playwright
MK=open('/home/claude/test/ws.py').read().split('MK="""')[1].split('"""')[0]
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await (await br.new_context(viewport={"width":1300,"height":1000})).new_page(); errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:300])); pg.on("console",lambda m:m.type=="error" and "Failed to load" not in m.text and errs.append(m.text[:300])); R=[]
        def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a==b else (a,"attendu",b))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500)
        await pg.evaluate("()=>document.querySelector('#tcBtn').click()"); await pg.fill("#tcIn","@@TABLECODE@@"); await pg.click("#tcGo"); await pg.wait_for_timeout(4000)
        ev=pg.evaluate; mk=lambda **o:ev(MK,[o]); D="s=>[...document.querySelector(s).options].filter(o=>o.disabled).map(o=>o.value)"
        await mk(cls=[["fighter",4]],feats=["skilled"]); K="extra:skilled"; s=lambda i:f'[id="fc-{K}-sk-{i}"]'
        ok("Skilled: perception et athletics (deja maitrisees) bloquees",sorted(await ev(D,s(0))),["athletics","perception"])
        ok("  texte",await ev("s=>[...document.querySelector(s).options].find(o=>o.value==='perception').textContent",s(0)),"Perception (already proficient)")
        await ev("k=>{S.featPick[k].ch={sk:['stealth','','']};fxReset();renderFeats();refresh()}",K); ok("  Stealth choisie: bloquee dans les autres boites, pas la sienne",[sorted(await ev(D,s(0))),sorted(await ev(D,s(1)))],[["athletics","perception"],["athletics","perception","stealth"]]); ok("  valeur gardee",await ev("s=>document.querySelector(s).value",s(0)),"stealth")
        await ev("k=>{S.featPick[k].ch={sk:['perception','arcana','history']};fxReset();renderFeats();refresh()}",K); ok("ancien doublon signale, pas d'Expertise",[await pg.locator(".skDup").count(),await ev("()=>skProf('perception')")],[1,1]); print("      ",await pg.locator(".skDup").first.inner_text())
        ok("  donnees intactes",await ev("k=>JSON.stringify(S.featPick[k].ch)",K),'{"sk":["perception","arcana","history"]}')
        ids=await ev("()=>Object.entries(FEATS).filter(([k,f])=>f.prof1||f.expert).map(([k,f])=>[k,f.n,!!f.prof1])"); print("      ",ids)
        for i,n,p1 in ids:
            await mk(cls=[["rogue",8]],feats=[i]); b=f'[id="fc-extra:{i}-prof-"]'
            print("      ",n,"prof:",await ev(D,b), "exp:",await ev(D,f'[id="fc-extra:{i}-exp-"]') if not p1 else '')
        # choix de classe
        await mk(cls=[["bard",3,"College of Lore"]]); print("       bard:",await ev("()=>[...document.querySelectorAll('#classChoices select')].map(e=>[e.dataset.cc,[...e.options].filter(o=>o.disabled).map(o=>o.value)]).filter(x=>x[1].length)"))
        await mk(cls=[["fighter",3,"Battle Master"]]); r=await ev("()=>[...document.querySelectorAll('#classChoices select[data-cc=\"c:fighter:sow\"] option')].filter(o=>o.disabled).map(o=>o.value)"); ok("Student of War: bloquees aussi",sorted(r),["athletics","perception"])
        await mk(cls=[["rogue",6]]); print("       rogue:",await ev("()=>[...document.querySelectorAll('#classChoices select')].map(e=>[e.dataset.cc,[...e.options].filter(o=>o.disabled).map(o=>o.value)])"))
        t=await ev("()=>{const t=performance.now();for(let i=0;i<20;i++)refresh();return (performance.now()-t)/20}"); print("       refresh ms",round(t,1))
        await mk(cls=[["fighter",4]],feats=["skilled"]); await ev("()=>{ACT.skProf('arcana');refresh()}"); ok("cocher une competence a la main met la liste a jour",sorted(await ev(D,s(0))),["arcana","athletics","perception"]); T=await ev("s=>document.querySelector(s).closest('[id^=tab-]').id.slice(4)",s(0)); await pg.click(f'[data-tab="{T}"]'); await pg.locator(s(0)).select_option("stealth"); ok("choisir par la page",[await ev("()=>skProf('stealth')"),sorted(await ev(D,s(1)))],[1,["arcana","athletics","perception","stealth"]])
        # bestiaires ouverts
        await mk(cls=[["druid",8]]); await pg.click('[data-tab="shape"]'); C="()=>document.querySelectorAll('#wsList .bRow').length"; await ev("()=>refresh()"); a=await ev(C); await pg.check("#wsMoreB"); await pg.wait_for_timeout(700); b=await ev(C); print("       druide 8:",a,"->",b,"|",await pg.inner_text("#wsMoreM")); ok("plus de creatures",b>a+30,True)
        await pg.fill("#wsQ","sand spider"); await pg.fill("#wsQ","giant moth"); print("      ",(await pg.inner_text("#wsList")).replace("\n"," | ")); await pg.locator('[data-act=wsLearn][data-v="Giant Moth"]').click(); await pg.fill("#wsQ","")
        await pg.uncheck("#wsMoreB"); ok("decocher: la forme apprise reste",[await ev("()=>S.forms[0]"),await ev(C)],["Giant Moth",a]); await ev("()=>{ACT.wsGo('Giant Moth');refresh()}"); ok("  se transforme",await ev("()=>[acTotal(),document.getElementById('speedEff').textContent]"),[11,"25 ft"])
        # toutes les betes: aucune erreur
        await mk(cls=[["druid",18,"Circle of the Moon"]]); await ev("()=>{S.wsMore=true;S.wsDm=true;document.querySelector('[data-tab=shape]').click();refresh()}"); n=await ev("()=>{const o=[...document.querySelectorAll('#fm-0 option')].map(x=>x.value).filter(Boolean),bad=[];o.forEach(n=>{ACT.wsGo(n);refresh();const t=document.getElementById('beastAtk').innerText;if(!S.shape||/undefined|NaN|\\[object/.test(t+document.getElementById('shapeBar').innerText)||!t.trim())bad.push(n);S.featUse={};S.shape=null;S.effects=[]});return [o.length,bad]}"); ok(f"chaque forme ({n[0]}) s'affiche",n[1],[])
        ok("licence en ligne",await ev("()=>fetch('beasts-more-license.txt').then(r=>r.text()).then(t=>/END OF LICENSE/.test(t)&&/Tome of Beasts 3/.test(t))"),True)
        await pg.set_viewport_size({"width":1180,"height":820}); await mk(cls=[["druid",8]],forms=["Brown Bear","Wolf","Owl","Giant Spider"]); await pg.click('[data-tab="shape"]'); await ev("()=>{refresh();window.scrollTo(0,0)}"); await pg.wait_for_timeout(300); await pg.screenshot(path="/tmp/s_tab.png")
        await ev("()=>{ACT.wsGo('Brown Bear');refresh()}"); await pg.wait_for_timeout(300); await pg.screenshot(path="/tmp/s_play.png")
        await pg.set_viewport_size({"width":390,"height":844}); await pg.wait_for_timeout(300); await ev("()=>window.scrollTo(0,0)"); await pg.screenshot(path="/tmp/s_ph.png"); await pg.locator('[data-tab="shape"]').click(); await pg.wait_for_timeout(300); await pg.screenshot(path="/tmp/s_ph2.png"); print("debordement",await ev("()=>document.documentElement.scrollWidth-innerWidth"))
        print(sum(R),"/",len(R),errs[:5]); await br.close()
asyncio.run(main())
