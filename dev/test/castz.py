import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b and b is True else str(a)[:300],"" if a==b else ("expected",b),flush=True)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,w,h,t in (("computer",1400,900,False),("small computer",1100,800,False),("tablet",820,1180,True),("tablet, side",1180,820,True),("phone",390,844,True)):
            cx=await br.new_context(viewport={"width":w,"height":h},screen={"width":w,"height":h},is_mobile=t,has_touch=t); A=await cx.new_page(); a=A.evaluate; errs=[]; A.on("pageerror",lambda e:errs.append(str(e)[:300])); await A.goto("http://localhost:8765/tools/character-sheet/"); await A.wait_for_timeout(1400)
            await a("()=>{newChar();S.name='Mira';S.classes=[{cls:'wizard',level:9,sub:'',hdUsed:0}];S.abil.int=18;S.hpMax=50;S.hp=50;S.slots={...S.slots};[4,3,3,3,1].forEach((n,i)=>S.slots[i+1]={max:n,used:0});renderLists();refresh();saveNow();ACT.init()}"); await A.locator('#initDlg').wait_for(state='visible'); await a("()=>{ACT.initYes('later');refresh()}"); await A.wait_for_timeout(200)
            await a("()=>{const b=document.getElementById('turnBtn');b.click()}"); await A.wait_for_timeout(700); vis=await a("()=>{const p=document.getElementById('turnPanel').getBoundingClientRect();return p.width>0&&p.height>0&&p.left<innerWidth&&p.top<innerHeight}")
            await a("()=>{const b=document.createElement('button');b.dataset.act='turnCast';b.dataset.v='A|Fireball';document.getElementById('turnPanel').appendChild(b);b.click();b.remove()}"); await A.wait_for_timeout(300)
            r=await a("()=>{const d=[...document.querySelectorAll('.modal')].find(m=>!m.hidden&&/Cast Fireball/.test(m.innerText));if(!d)return null;const p=d.querySelector('.panel'),B=[...p.querySelectorAll('button')].filter(b=>b.offsetParent);window._top=(()=>{const q=B[1].getBoundingClientRect(),e=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);return e.tagName+'#'+e.id+'.'+e.className+' in '+((e.closest('.modal,#turnPanel')||{}).id)+' z '+getComputedStyle(d).zIndex+' '+d.id+' tp '+getComputedStyle(document.getElementById('turnPanel')).zIndex})();return [B.length,B.filter(b=>{b.scrollIntoView({block:'nearest'});const q=b.getBoundingClientRect(),e=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);return !(e&&(e===b||b.contains(e)))}).map(b=>b.innerText.slice(0,30)),/5/.test(p.innerText)]}")
            ok(nm+": turn panel open, the choice of level is on top",[vis,r and r[0]>3,r and r[1],r and r[2]],[True,True,[],True]); await A.screenshot(path=f"/tmp/cz_{w}.png"); ok("   errors",errs,[]); await cx.close()
        print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
