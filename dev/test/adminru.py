import asyncio,json,subprocess,re
from playwright.async_api import async_playwright
src=open('/home/claude/test/online2.py').read(); FAKE=re.search(r'FAKE="""(.*?)"""',src,re.S).group(1)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nm,rules in (("old","/tmp/old.rules"),("new","/home/claude/the-tavern/firestore.rules")):
            sv=subprocess.Popen(["node","/home/claude/test/fakefire.js",rules],stdout=subprocess.PIPE); sv.stdout.readline()
            cx=await br.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,permissions=["clipboard-read","clipboard-write"]); await cx.add_init_script(FAKE%'"owner1"'); await cx.add_init_script("(()=>{const f=window.TAVERN_TEST_BACKEND;window.TAVERN_TEST_BACKEND=async()=>{const b=await f();const g=b.get;b.get=p=>p.startsWith('admins/')?Promise.resolve({since:'x'}):p.startsWith('config/')?Promise.resolve(null):g(p);b.list=async()=>[];b.count=async()=>1;return b}})()")
            pg=await cx.new_page(); E=[]; pg.on("pageerror",lambda e:E.append(str(e)[:200])); await pg.goto("http://localhost:8765/admin/"); await pg.wait_for_timeout(1800); print(nm,(await pg.inner_text("#ruBox"))[:90].replace("\n"," "))
            tx=await pg.inner_text("#ruBox"); assert ("Up to date" if nm=="new" else "New rules to publish") in tx, tx[:120]
            await pg.click("#ruCopy"); await pg.wait_for_timeout(200); t=await pg.evaluate("()=>navigator.clipboard.readText()"); print("   copy exact",t==open('/home/claude/the-tavern/firestore.rules').read(),await pg.get_attribute("#ruOpen","href"),"overflow",await pg.evaluate("()=>document.documentElement.scrollWidth>innerWidth"),E)
            await pg.locator("#hRu").scroll_into_view_if_needed(); await pg.evaluate("()=>document.getElementById('hRu').scrollIntoView()"); await pg.screenshot(path=f"/tmp/adm_{nm}.png"); await cx.close(); sv.kill(); sv.wait()
        await br.close()
asyncio.run(main())
