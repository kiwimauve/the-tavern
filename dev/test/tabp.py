import asyncio
from playwright.async_api import async_playwright
MK=open('/home/claude/test/sum.py').read()
exec(MK[MK.index('MK=open'):MK.index('async def main')])
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,vw,vh in (("couchee",1180,820),("debout",820,1180),("tel",390,844)):
            pg=await (await br.new_context(viewport={"width":vw,"height":vh},has_touch=True,is_mobile=True)).new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:200])); ev=pg.evaluate
            await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(2500)
            await ev(MK,[dict(cls=[["druid",9]],abil={"wis":18},forms=["Brown Bear"],prep={"druid":["Giant Insect"]})])
            await ev("""async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));ACT.castN('Giant Insect');await w(80);const b=document.querySelector('#castDlg:not([hidden]) [data-v="slot|4"]');if(b)b.click();await w(150);const q=[...document.querySelectorAll('#askDlg:not([hidden]) .cdslot')];if(q[1])q[1].click();await w(100);ACT.wsGo('Brown Bear');refresh();document.querySelector('[data-tab=play]').click();document.getElementById('toast').hidden=true;scrollTo(0,0)}"""); await pg.wait_for_timeout(700)
            print(nm,await ev("()=>{const a=document.getElementById('attacks').closest('.panel'),b=document.getElementById('petPanel'),r=b.getBoundingClientRect(),q=a.getBoundingClientRect();return [document.documentElement.className,a.nextElementSibling===b||[...b.parentNode.children].map(x=>(x.querySelector('h2')||{}).textContent).join('>'),Math.round(q.left),Math.round(r.left),Math.round(r.top),Math.round(r.width),document.querySelectorAll('.petCard').length,document.documentElement.scrollWidth-innerWidth]}"),errs)
            await pg.screenshot(path=f"/tmp/t_{nm}.png")
        await br.close()
asyncio.run(main())
