import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); bad=0
        for u in ["","tools/combat-tracker/","tools/character-sheet/","tools/character-sheet-beta/"]:
            e=[];q=await br.new_page();q.on("pageerror",lambda x:e.append(str(x)[:200]));r=await q.goto("http://localhost:8765/"+u);await q.wait_for_timeout(2500);print(u or "accueil",r.status,q.url,await q.title(),e);bad+=bool(e) or r.status!=200;await q.close()
        await br.close(); sys.exit(1 if bad else 0)
asyncio.run(main())
