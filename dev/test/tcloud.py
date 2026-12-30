import asyncio,json
from playwright.async_api import async_playwright
U="http://localhost:8765/tools/game-table/"; R=[]; DB={}; W=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,str(a)[:300],"" if a==b else ("expected",b))
FAKE="""window.TAVERN_TEST_BACKEND=async()=>{const C=(o,p,d)=>window.__db(o,p,d===undefined?null:JSON.stringify(d)).then(r=>r===null?null:JSON.parse(r));let cb;return {onAuth:f=>{cb=f;setTimeout(()=>f({uid:'U1',email:'dm@players.tavern.local'}),50)},get:p=>C('get',p),set:(p,d)=>C('set',p,d),del:p=>C('del',p),list:p=>C('list',p),bump:(p,f)=>C('bump',p,f),count:()=>0,update:()=>0,signOut:async()=>{cb(null)}}}"""
def db(o,p,d):
    if o=="get": return DB.get(p)
    if o=="set":
        if len(d)>1000000: raise Exception("too big")
        DB[p]=d; W.append(p); return None
    if o=="del": DB.pop(p,None); return None
    if o=="bump": W.append("bump "+p+" "+d); return None
    if o=="list": return json.dumps([])
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        async def dev():
            cx=await br.new_context(viewport={"width":1200,"height":800}); await cx.expose_function("__db",db); await cx.add_init_script(FAKE); pg=await cx.new_page(); pg.errs=[]; pg.on("pageerror",lambda e:pg.errs.append(str(e)[:300])); return cx,pg
        a,A=await dev(); await A.goto(U); await A.wait_for_timeout(1200)
        await A.set_input_files("#empty [data-file=new]","/home/claude/test/assets/cave 24x16.png"); await A.wait_for_timeout(300)
        await A.evaluate("()=>{addOwn({name:'Aria',kind:'pc',hp:20,max:20},1);sel=null;setTool('fog');fogAll(true);fogBox(0,0,8,8);const m=M();fogX.clearRect(0,0,300,300);fogSave()}"); await A.wait_for_timeout(5500)
        ok("sent: state, fog, picture",sorted({k.split('/')[-1].split('-')[0] for k in DB if 'game-table' in k}),["fog","img","state"]); ok("tag",await A.inner_text("#cloud"),"Synced"); ok("picture pieces",await A.evaluate("()=>M().up>=1"))
        n=len(W); await A.wait_for_timeout(3500); ok("no writes when nothing changes",len(W)-n,0)
        ok("visits: the framed tracker isn't counted",[w for w in W if 'v_' in w],['bump stats/'+W[0].split('stats/')[1].split(' ')[0]+' "v_game_table"'] if W[0].startswith('bump') else None)
        b,B=await dev(); await B.goto(U); await B.wait_for_timeout(2500)
        ok("second device gets it all",await B.evaluate("()=>[M().name,creatures().map(c=>c.name),!!mapImg(M()),fogAt(2,2),fogAt(23,15)]"),["cave 24x16",["Aria"],True,False,True])
        await B.evaluate("()=>{const m=M();m.tok[creatures()[0].id].x=5;save()}"); await B.wait_for_timeout(3500)
        await A.evaluate("()=>document.dispatchEvent(new Event('visibilitychange'))"); await A.wait_for_timeout(800); ok("back on the first one: position follows",await A.evaluate("()=>M().tok[creatures()[0].id].x"),5)
        await A.evaluate("()=>{ACT.mapDel(M().id);ACT.mapDel(M().id)}"); await A.wait_for_timeout(3500); ok("deleting a map cleans the account",sorted(k.split('/')[-1] for k in DB if 'game-table' in k),["state"])
        await A.goto("http://localhost:8765/"); await A.wait_for_timeout(800); await A.evaluate("()=>Tavern.signOut()"); await A.wait_for_timeout(400); ok("sign out clears the maps on this device",await A.evaluate("async()=>(await indexedDB.databases()).map(d=>d.name).filter(n=>/table/.test(n))"),[])
        ok("errors",A.errs+B.errs,[]); print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
