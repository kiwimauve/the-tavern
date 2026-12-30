import asyncio
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/character-sheet/"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,mob in (("comp",1300,900,False),("wide",1900,1000,False),("tab",820,1180,True),("phone",390,844,True),("small",350,700,True)):
            print(nm); cx=await br.new_context(viewport={"width":w,"height":h},is_mobile=mob,has_touch=mob,color_scheme="dark" if nm in("tab","phone") else "light"); pg=await cx.new_page(); ev=pg.evaluate; errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300])); await pg.goto(U); await pg.wait_for_timeout(1300)
            left=lambda: ev("()=>[...document.querySelectorAll('#playSlots .psl')].map(x=>x.querySelector('b').textContent+':'+x.querySelectorAll('.on').length+'/'+x.querySelectorAll('.psq').length)")
            await ev("()=>{newChar();S.name='Test';S.classes=[{cls:'cleric',level:5,sub:'',hdUsed:0}];S.abil.wis=16;renderLists();refresh();save()}"); await pg.wait_for_timeout(150); ok("cleric 5",await left(),["1:4/4","2:3/3","3:2/2"])
            ok("at the top of the Play tab, seen at once",await ev("()=>{const r=document.getElementById('playSlots').getBoundingClientRect();return r.top>0&&r.bottom<innerHeight&&![...document.querySelectorAll('#tab-play .panel')].some(p=>p.offsetHeight&&p.getBoundingClientRect().top<r.top-1&&p.getBoundingClientRect().left<r.right)}"))
            await pg.locator("#playSlots .psl").nth(0).locator(".psq.on").last.click(); ok("a tap spends one",[(await left())[0],await ev("()=>S.slots[1].used")],["1:3/4",1]); ok("same in the Spells tab",await ev("()=>document.querySelectorAll('#slotStrip .sl')[0].querySelectorAll('.used').length"),1)
            await pg.locator("#playSlots .psl").nth(0).locator(".psq:not(.on)").first.click(); ok("a tap on an empty one gives it back",(await left())[0],"1:4/4")
            await ev("()=>{S.slots[2].used=3;S.slots[1].used=2;renderSlots();save()}"); ok("spent elsewhere: follows",await left(),["1:2/4","2:0/3","3:2/2"]); await pg.wait_for_timeout(80); await pg.screenshot(path=f"/tmp/ps_{nm}.png")
            await ev("()=>{ACT.long();refresh()}"); ok("long rest",await left(),["1:4/4","2:3/3","3:2/2"])
            await ev("()=>{S.classes=[{cls:'warlock',level:5,sub:'',hdUsed:0},{cls:'wizard',level:17,sub:'',hdUsed:0}];renderLists();refresh();save()}"); ok("warlock and wizard",(await left())[-1],"Pact 3:2/2"); await pg.locator("#playSlots .psl").last.locator(".psq.on").last.click(); ok("pact slot spent",await ev("()=>S.pact.used"),1); ok("no sideways scroll",await ev("()=>document.documentElement.scrollWidth<=innerWidth")); await pg.screenshot(path=f"/tmp/ps2_{nm}.png")
            await ev("()=>{S.classes=[{cls:'fighter',level:5,sub:'',hdUsed:0}];renderLists();refresh();save()}"); ok("no caster: not there",await pg.locator("#playSlots").is_visible(),False); ok("no error",errs,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
