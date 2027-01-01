# the player's own content in the account: one document next to the characters, with the real rules
import asyncio,json
from playwright.async_api import async_playwright
from access import FAKE,start,srv,until,B,RULES,R,ok
T="Glass Needle\nLevel 2 Evocation (Wizard)\nCasting Time: Action\nRange: 60 feet\nComponents: V\nDuration: Instantaneous\nIt glitters."
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs=[]; sv=start(RULES)
        async def dev(who):
            cx=await br.new_context(viewport={"width":1100,"height":900}); await cx.add_init_script(FAKE%json.dumps(who)); pg=await cx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)[:300])); await pg.goto(B+"/tools/character-sheet/"); await until(lambda:pg.evaluate("()=>cloud.on")); await pg.wait_for_timeout(500); return pg
        try:
            n=lambda g:g.evaluate("()=>mcL().map(e=>e.n).sort()"); add="t=>{const r=MCL.read('spell',t,{spells:[],classes:{wizard:'Wizard'}}).L[0];mcAdd(r);mcPush()}"
            a=await dev("bob"); ok("account on",await a.evaluate("()=>cloud.on")); await a.evaluate("()=>{newChar(undefined,'Ana')}"); await a.evaluate(add,T); await a.wait_for_timeout(2600)
            b=await dev("bob"); ok("second device: the entry is there, and the character",[await n(b),await b.evaluate("()=>Object.values(roster.list).map(x=>x.name)")],[["Glass Needle"],["Ana"]])
            await b.evaluate(add,T.replace("Glass Needle","Salt Needle")); await b.wait_for_timeout(1800); await a.evaluate("()=>cloudPull()"); ok("added there: comes here",await n(a),["Glass Needle","Salt Needle"])
            await a.evaluate("()=>{const e=JSON.parse(JSON.stringify(MC.my_spell_glassneedle));e.t='New text.';e.u=Date.now();mcAdd(e);mcPush()}"); await a.wait_for_timeout(1800); await b.evaluate("()=>cloudPull()"); ok("changed here: changed there",await b.evaluate("()=>MC.my_spell_glassneedle.t"),"New text.")
            await b.evaluate("()=>{const x=document.createElement('button');ACT.mcDel('my_spell_saltneedle',x);ACT.mcDel('my_spell_saltneedle',x)}"); await b.wait_for_timeout(1800); await a.evaluate("()=>cloudPull()"); ok("deleted there: gone here, and it stays gone",[await n(a),await b.evaluate("async()=>{await cloudPull();return mcL().length}")],[["Glass Needle"],1])
            z=await dev("zoe"); ok("another account sees nothing",await n(z),[]); ok("no stray character",await a.evaluate("()=>['_mine' in roster.list,Object.values(roster.list).some(x=>x.name==='Ana')]"),[False,True]); ok("no error",errs,[])
        finally: sv.kill()
        print(sum(R),"/",len(R)); await br.close()
if __name__=="__main__": asyncio.run(main())
