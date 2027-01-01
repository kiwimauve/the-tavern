# extra content account by account: owner page -> grants/<uid> -> character sheet, with the real rules
import asyncio,json,subprocess,re,time,urllib.request
from playwright.async_api import async_playwright
FAKE=re.search(r'FAKE="""(.*?)"""',open('/home/claude/test/online2.py').read(),re.S).group(1).replace("list:p=>rq('list',p),","list:p=>rq('list',p),count:async p=>(await rq('list',p)).length,")
B="http://localhost:8765"; RULES="/home/claude/the-tavern/firestore.rules"; R=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else (a,"expected",b),flush=True)
U=lambda n:{"uid":"U"+n,"email":n+"@players.tavern.local"}
def srv(op,p=None,d=None,u=None): return json.load(urllib.request.urlopen(urllib.request.Request("http://localhost:8766",data=json.dumps({"op":op,"p":p,"d":d,"u":u}).encode())))
def rules(f):
    s="";t=open(f).read(); q="/tmp/access.rules"  # the owner exists: written once through a door of the test server only
    open(q,"w").write(t.replace("allow list, write: if false;","allow list: if false; allow write: if true;",1)); return q
def start(f):
    sv=subprocess.Popen(["node","/home/claude/test/fakefire.js",rules(f)],stdout=subprocess.PIPE); sv.stdout.readline(); assert "err" not in srv("set","admins/owner1",{"since":"x"})
    for i,n in enumerate(("owner1","bob","zoe")): assert "err" not in srv("set","logins/"+n,{"uid":"U"+n,"v":1,"created":1700000000000+i*86400000},U(n))
    return sv
async def until(f,ms=9000):
    t=time.time(); v=None
    while time.time()-t<ms/1000:
        try: v=await f()
        except Exception: v=None
        if v: return v
        await asyncio.sleep(.1)
    return v
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs=[]
        async def dev(who,w=1100,h=900):
            cx=await br.new_context(viewport={"width":w,"height":h}); await cx.add_init_script(FAKE%json.dumps(who)); pg=await cx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)[:300])); return pg
        full=lambda g:g.evaluate("()=>!!window.TAVP")
        async def sheet(g,want):
            await g.goto(B+"/tools/character-sheet/"); await g.wait_for_timeout(1200)
            async def f(): return (await full(g))==want
            await until(f); await g.wait_for_timeout(900); return await full(g)
        async def text(g,s,t):
            async def f(): return t in await g.inner_text(s)
            return bool(await until(f))
        # the rules of before: nothing can be locked by mistake
        sv=start("/tmp/old.rules") if __import__("os").path.exists("/tmp/old.rules") else None
        if sv:
            O=await dev("owner1"); await O.goto(B+"/admin/"); await O.wait_for_selector("#tcCur"); await O.fill("#tcCur","@@TABLECODE@@"); await O.click("#tcSave"); ok("old rules: open as before",await text(O,"#tcMsg","open to everyone")); await O.check("#tcReq"); await O.click("#tcSave"); ok("   locking is refused, with the reason",await text(O,"#tcMsg","Publish the new Firebase rules")); ok("   still open","k" in srv("get","config/tableCode")["d"]); z=await dev("zoe"); ok("   a player still sees everything",await sheet(z,True)); sv.kill(); sv.wait(); await z.context.close(); await O.context.close()
        sv=start(RULES)
        try:
            O=await dev("owner1"); await O.goto(B+"/admin/"); await O.wait_for_selector("#tcCur"); await O.fill("#tcCur","@@TABLECODE@@"); await O.click("#tcSave"); ok("open to everyone",await text(O,"#tcMsg","open to everyone"))
            zoe,bob,vis=await dev("zoe"),await dev("bob"),await dev(None); ok("open: account and visitor see everything",[await sheet(zoe,True),await sheet(vis,True)],[True,True])
            await O.reload(); await O.wait_for_selector("#acList li"); await O.check("#tcReq"); await O.click("#tcSave"); ok("locked",await text(O,"#tcMsg","Saved: the extra content is locked")); ok("   the key is no longer public","k" in srv("get","config/tableCode")["d"],False); ok("   the 3 accounts keep access",await text(O,"#acN","3 of 3 accounts have access"))
            ok("   existing account still full, visitor back to SRD",[await sheet(zoe,True),await sheet(vis,False)],[True,False]); await vis.click("#tcBtn"); ok("   the visitor is told what to do",["Sign in on the home page" in await vis.inner_text("#tcBody")],[True])
            ok("new account created",srv("set","logins/newbie",{"uid":"Unewbie","v":1,"created":1790000000000},U("newbie")).get("err"),None); N=await dev("newbie"); ok("   starts with the SRD",await sheet(N,False),False); await N.click("#tcBtn"); await N.click("#tcAgain"); ok("   Check my access: not yet",await text(N,"#tcMsg","doesn't have access yet"))
            # a game of the owner with the new player in it
            G="tools/game-table/Uowner1/state"; srv("set",G,{"json":json.dumps({"st":{"game":{"g":"g1","n":"Friday","code":"ABC234"}}}),"updated":1,"v":1},U("owner1")); srv("set","games/g1",{"o":"Uowner1","n":"Friday","u":"owner1","at":1},U("owner1")); ok("   joins a game of the owner",srv("set","games/g1/members/Unewbie",{"ok":False,"who":"","user":"newbie","c":"","p":"","v":1},U("newbie")).get("err"),None)
            await O.reload(); await O.wait_for_selector("#acList li"); L=O.locator("#acList li"); ok("newest account first, marked with the game",[await text(O,"#acList li:first-child","newbie"),await text(O,"#acList li:first-child","In your game: Friday"),await L.count()],[True,True,4]); await O.locator("#hTc").scroll_into_view_if_needed(); await O.screenshot(path="/tmp/acc_comp.png",full_page=True)
            await O.click("#acList li:first-child button"); ok("Give access",await text(O,"#acMsg","newbie has access")); await N.click("#tcAgain")
            async def f(): return await full(N)
            ok("   the open sheet unlocks with Check my access",bool(await until(f))); ok("   and stays after a reload",await sheet(N,True)); ok("   no lock button",await N.is_visible("#tcBtn"),False)
            await O.click("#acList li:first-child button"); ok("Remove access",await text(O,"#acMsg","goes back to the SRD")); ok("   SRD again",await sheet(N,False),False); await O.click("#acList li:first-child button"); await text(O,"#acMsg","newbie has access"); ok("   given again: a simple reload is enough",await sheet(N,True))
            # the table code still works for a visitor
            ok("the owner can't remove their own access",await O.locator("#acList li",has_text="(you)").locator("button").count(),0); await vis.fill("#tcIn","@@TABLECODE@@"); await vis.click("#tcGo"); await vis.wait_for_timeout(1500); ok("the code opens it without an account",await sheet(vis,True))
            # signing out on a shared device
            await N.goto(B+"/"); await N.wait_for_timeout(500); await N.evaluate("()=>Tavern.signOut()"); ok("signing out takes the extra content away from the device",await N.evaluate("()=>Object.keys(localStorage).filter(k=>/^tavern\\.(pack|grant)/.test(k))"),[])
            # what the rules refuse
            g={"k":"x","kid":"y","user":"bob","at":1}; X="permission-denied"; E=lambda *a:srv(*a).get("err"); ok("rules: nobody gives access to themselves, reads another's, or lists them",[E("set","grants/Ubob",g,U("bob")),E("set","grants/Unew",g,U("new")),E("get","grants/Uzoe",None,U("bob")),E("list","grants",None,U("bob")),E("get","grants/Uzoe"),E("get","config/tableCodeAdmin",None,U("bob"))],[X]*6); ok("   each reads and erases their own",[E("get","grants/Ubob",None,U("bob")),E("del","grants/Ubob",None,U("bob"))],[None,None])
            # without keeping the accounts
            await O.reload(); await O.wait_for_selector("#acList li"); await O.uncheck("#tcReq"); await O.click("#tcSave"); ok("open again",await text(O,"#tcMsg","open to everyone")); ok("   bob too",await sheet(bob,True)); await O.uncheck("#tcKeep"); await O.check("#tcReq"); await O.click("#tcSave"); await text(O,"#tcMsg","is locked"); ok("locked without keeping: bob has no access",await sheet(bob,False),False)
            await O.set_viewport_size({"width":390,"height":844}); ok("no sideways scroll on a narrow screen",await O.evaluate("()=>document.documentElement.scrollWidth<=innerWidth")); ok("errors",errs,[])
        finally: sv.kill(); sv.wait()
        print(sum(R),"/",len(R)); await br.close()
if __name__=="__main__": asyncio.run(main())
