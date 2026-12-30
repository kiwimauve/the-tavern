import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await (await br.new_context()).new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("http://localhost:8765/tools/character-sheet/"); await pg.wait_for_timeout(7000)
        print(await pg.evaluate("()=>({ver:APP_VERSION,md:exportMd().length>500,btn:(document.getElementById('tcBtn')||{}).textContent,nb:!!document.getElementById('nbPanel')})"), errs)
        await br.close()
asyncio.run(main())
