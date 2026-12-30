import asyncio,re
from playwright.async_api import async_playwright
MK=re.search(r'MK="""(.*?)"""',open('/home/claude/test/ws.py').read(),re.S).group(1); R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else (a,"expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h in (("computer",1500,1000),("phone",390,844)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=w<500,has_touch=w<500); pg=await cx.new_page(); E=[]; pg.on("pageerror",lambda e:E.append(str(e)[:300])); await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500); ev=pg.evaluate
            tab=lambda t:pg.click(f'[data-tab="{t}"]'); cst="()=>[...document.querySelectorAll('#casters .caster')].map(c=>[c.querySelector('.stat b').textContent,c.querySelector('[data-act=spAtk]').textContent])"
            await ev(MK,[dict(cls=[["druid",5],["cleric",1]])]); await ev("()=>{S.attacks.push(Object.assign(NEW.attacks(),{name:'Produce Flame',dmg:'1d8',type:'fire',abil:'wis',prof:true,grip:'x'}));renderLists();refresh()}")
            await tab("spells"); ok("before",await ev(cst),[["15","+7"],["15","+7"]]); a0=await ev("()=>[atkBonus(S.attacks[1]),dmgBonus(S.attacks[1]),atkBonus(S.attacks[0])]")
            # as in the steps given to the user
            await tab("bag"); await pg.click("[data-act=addItem][data-v=worn]"); await pg.wait_for_timeout(300); i=await ev("()=>S.items.length-1"); F=lambda k:f'[data-b="items.{i}.{k}"]'
            await pg.fill(F("name"),"Moon Sickle"); await pg.fill(F("fx.sdc"),"1"); await pg.fill(F("fx.satk"),"1"); await pg.fill(F("fx.sdmg"),"1"); await pg.fill(F("fx.hd"),"1d4"); await pg.locator(F("fx.sdc")).scroll_into_view_if_needed(); await pg.screenshot(path=f"/tmp/sp_{nm}.png"); await pg.wait_for_timeout(300)
            ok("no sideways scroll",await ev("()=>document.documentElement.scrollWidth<=innerWidth")); ok("shown as active",(await pg.inner_text(f"#it-st-{i}"))if await pg.locator(f"#it-st-{i}").is_visible() else await ev(f"()=>document.getElementById('it-st-{i}').textContent"),"Active")
            await tab("spells"); ok("DC and spell attack +1",await ev(cst),[["16","+8"],["16","+8"]]); ok("spell in the Attacks list, weapon untouched",await ev("()=>[atkBonus(S.attacks[1]),dmgBonus(S.attacks[1]),atkBonus(S.attacks[0])]"),[a0[0]+1,a0[1]+1,a0[2]])
            await ev("()=>{healRoll('Cure Wounds',1,1,true)}"); d=await ev("()=>[log[0].det,log[0].total]"); ok("1d4 on the healing roll",["Moon Sickle" in d[0],7<=d[1]<=24],[True,True]); print("    ",d)
            await ev("()=>{window._r=Math.random;Math.random=()=>.999;healRoll('Healing Word',1,2,true);Math.random=_r}"); ok("highest: 16 + 4 WIS + 4",await ev("()=>log[0].total"),24)
            await ev("i=>{S.items[i].fx.scl='Druid, Ranger';renderLists();refresh();save()}",i); ok("limited to druid",await ev(cst),[["16","+8"],["15","+7"]]); ok("   summary",await ev("i=>itemSummary(S.items[i])",i),"Druid and Ranger spells: DC +1, attack +1, damage +1 · Healing spells +1d4")
            await ev("i=>{S.items[i].req=true;S.items[i].att=false;renderLists();refresh()}",i); ok("not attuned: nothing",await ev(cst),[["15","+7"],["15","+7"]]); await ev("()=>healRoll('Cure Wounds',1,1,true)"); ok("   nor on healing",await ev("()=>log[0].det.includes('Sickle')"),False); await ev("i=>{S.items[i].att=true;renderLists();refresh()}",i); ok("   attuned",await ev(cst),[["16","+8"],["15","+7"]])
            await ev("i=>{Object.assign(S.items[i].fx,{atk:1,dmg:1});S.attacks.push(Object.assign(NEW.attacks(),{name:'Sickle',dmg:'1d4',type:'slashing',abil:'str',prof:true}));renderLists();refresh()}",i); w="()=>[atkBonus(S.attacks[2]),dmgBonus(S.attacks[2]),atkBonus(S.attacks[1]),dmgBonus(S.attacks[1]),atkBonus(S.attacks[0])]"; w0=await ev(w); st=f"()=>document.getElementById('it-st-{i}').textContent"; ok("weapon part: reminder to link it",await ev(st),"Active for spells. Link it to an attack for the rest")
            await tab("play"); await ev("()=>{const b=[...document.querySelectorAll('[data-b=\"attacks.2.item\"]')][0];if(!b.offsetParent)document.querySelectorAll('[data-act=atkEd]')[2]?.click()}"); await ev("i=>{const e=document.querySelector('[data-b=\"attacks.2.item\"]');e.value=S.items[i].id;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}",i); await pg.wait_for_timeout(200); ok("   linked: +1 to hit and damage on the sickle only",[await ev(w),await ev(st)],[[w0[0]+1,w0[1]+1,*w0[2:]],"Active"])
            await ev("()=>save()"); await pg.wait_for_timeout(900); await pg.reload(); await pg.wait_for_timeout(2200); await tab("spells"); ok("kept after a reload",await ev(cst),[["16","+8"],["15","+7"]]); ok("errors",E,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
