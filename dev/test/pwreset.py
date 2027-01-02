# a player lost password and recovery code: reset-password.mjs (against a small copy of Google's two addresses), then the site
import asyncio,json,re,subprocess,threading,os
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from playwright.async_api import async_playwright
R=[]; DB={"admins/boss":{"since":"x"}}; USERS={}; SESS={}; FAIL={"auth":False,"fs":False}; SEEN=[]
def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,"" if a==b else (a,"expected",b),flush=True)
def dec(v): k,x=next(iter(v.items())); return {q:dec(w) for q,w in x.get("fields",{}).items()} if k=="mapValue" else int(x) if k=="integerValue" else x
def enc(x): return {"mapValue":{"fields":{k:enc(v) for k,v in x.items()}}} if isinstance(x,dict) else {"integerValue":str(x)} if isinstance(x,int) else {"stringValue":x}
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def out(s,c,o): b=json.dumps(o).encode(); s.send_response(c); s.end_headers(); s.wfile.write(b)
    def go(s):
        n=int(s.headers.get("Content-Length") or 0); b=json.loads(s.rfile.read(n) or b"{}"); SEEN.append((s.command,s.path,s.headers.get("x-goog-user-project")))
        if s.headers.get("Authorization")!="Bearer good": return s.out(403,{"error":{"message":"PERMISSION_DENIED"}})
        if "accounts:update" in s.path:
            if FAIL["auth"]: return s.out(400,{"error":{"message":"NOPE"}})
            for u in USERS.values():
                if u["uid"]==b["localId"]: u["pw"]=b["password"]; SESS.clear(); return s.out(200,{"localId":u["uid"]})
            return s.out(400,{"error":{"message":"USER_NOT_FOUND"}})
        p=re.search(r"/documents/([^?]+)",s.path)[1]
        if p not in DB: return s.out(404,{"error":{"message":"missing"}})
        if s.command=="PATCH":
            if FAIL["fs"]: return s.out(500,{"error":{"message":"DOWN"}})
            f=b["fields"]
            for k in re.findall(r"fieldPaths=(\w+)",s.path):
                if k in f: DB[p][k]=dec(f[k])
                else: DB[p].pop(k,None)
        s.out(200,{"fields":enc(DB[p])["mapValue"]["fields"]})
    do_GET=do_POST=do_PATCH=go
def call(op,who,a):  # the site's side
    p=a[0] if a else None; me=SESS.get(who)
    if op=="me": return me
    if op=="create":
        if p in USERS: return {"err":"email-already-in-use"}
        USERS[p]={"uid":"U"+p.split("@")[0],"pw":a[1]}; SESS[who]={"uid":USERS[p]["uid"],"email":p}; return SESS[who]
    if op=="signIn":
        if p not in USERS or USERS[p]["pw"]!=a[1]: return {"err":"invalid-credential"}
        SESS[who]={"uid":USERS[p]["uid"],"email":p}; return SESS[who]
    if op=="signOut": SESS.pop(who,None); return None
    if op=="get": return DB.get(p)
    if op=="set":
        if p.startswith("logins/") and p in DB and (not me or DB[p]["uid"]!=me["uid"]): return {"err":"permission-denied"}
        DB[p]=a[1]; return None
    if op=="list": return [{"id":k.split("/")[-1],"data":v} for k,v in DB.items() if k.startswith(p+"/") and k.count("/")==p.count("/")+1]
    if op=="count": return len(call("list",who,a))
    return None
FAKE="""window.TAVERN_TEST_BACKEND=async()=>{const L=[];const c=async(op,...a)=>{const r=await window.srv(op,a);if(r&&r.err){const e=new Error(r.err);e.code=r.err;throw e}return r};const tell=async r=>{const u=await c('me');L.forEach(f=>f(u));return r};
return {onAuth:f=>{L.push(f);c('me').then(f)},create:async(e,p)=>tell(await c('create',e,p)),signIn:async(e,p)=>tell(await c('signIn',e,p)),signOut:async()=>tell(await c('signOut')),reauth:async()=>{},deleteUser:async()=>{},get:p=>c('get',p),set:(p,d)=>c('set',p,d),del:async()=>{},list:p=>c('list',p),count:p=>c('count',p),bump:async()=>{},update:async()=>{},watch:()=>()=>{},watchList:()=>()=>{}}}"""
def run(*a,token="good"): return subprocess.run(["node","/home/claude/the-tavern/reset-password.mjs",*a],capture_output=True,text=True,env={**os.environ,"TAVERN_TOKEN":token,"TAVERN_AUTH_URL":"http://localhost:8771","TAVERN_FS_URL":"http://localhost:8771","NO_PROXY":"localhost"})
async def main():
    sv=ThreadingHTTPServer(("localhost",8771),H); threading.Thread(target=sv.serve_forever,daemon=True).start(); loop=asyncio.get_event_loop(); sh=lambda *a,**k:loop.run_in_executor(None,lambda:run(*a,**k))
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); E=[]; U="http://localhost:8765/"
        async def dev(who,w=1000,h=900):
            cx=await br.new_context(viewport={"width":w,"height":h},permissions=["clipboard-read","clipboard-write"]); await cx.expose_function("srv",lambda op,a:call(op,who,a)); await cx.add_init_script(FAKE); pg=await cx.new_page(); pg.on("pageerror",lambda e:E.append(str(e)[:300])); return pg
        a=await dev("a"); await a.goto(U); await a.wait_for_timeout(900)
        async def up(g,u,pw): 
            await g.click("[data-open=signup]"); await g.fill("[name=user]",u); await g.fill("[name=pass]",pw); await g.fill("[name=pass2]",pw); await g.click("dialog [type=submit]"); await g.wait_for_selector(".code"); c=await g.inner_text(".code"); await g.check("[name=saved]"); await g.click("dialog [type=submit]"); await g.wait_for_timeout(200); return c.strip()
        old=await up(a,"zoe","first-pass"); uid=DB["logins/zoe"]["uid"]; cr=DB["logins/zoe"]["created"]; DB["tools/character-sheet/Uzoe/hero"]={"json":"{}"}
        print("script"); r=await sh("zoe"); ok("without the project: refused",[r.returncode,"--project" in r.stderr],[1,True]); r=await sh("zoe;ls","--project","the-tavern-8b770"); ok("odd username: refused",r.returncode,1); r=await sh("nobody","--project","the-tavern-8b770"); ok("unknown player",[r.returncode,"No account" in r.stderr],[1,True]); r=await sh("zoe","--project","the-tavern-8b770",token="bad"); ok("somebody else's Google account: refused",[r.returncode,"nothing was changed" in r.stderr],[1,True])
        before=json.dumps([DB["logins/zoe"],USERS]); FAIL["auth"]=True; r=await sh("zoe","--project","the-tavern-8b770"); ok("refused by Firebase: nothing changed",[r.returncode,json.dumps([DB["logins/zoe"],USERS])==before],[1,True]); FAIL["auth"]=False
        FAIL["fs"]=True; r=await sh("zoe","--project","the-tavern-8b770"); ok("stopped halfway: says to run it again",[r.returncode,"again" in r.stderr],[1,True]); FAIL["fs"]=False
        r=await sh("zoe","--project","the-tavern-8b770"); ok("works",r.returncode,0); tmp=re.search(r"Temporary password:\s+(\S+)",r.stdout)[1]; ok("   a readable password",bool(re.fullmatch(r"([A-Z2-9]{4}-){2}[A-Z2-9]{4}",tmp))); L=DB["logins/zoe"]; ok("   same player, same characters, old code removed",[L["uid"],L["created"],"r" in L,L.get("t"),"tools/character-sheet/Uzoe/hero" in DB],[uid,cr,False,1,True]); ok("   the password isn't stored",tmp in json.dumps(DB),False); ok("   the project is billed to the owner",all(x[2]=="the-tavern-8b770" for x in SEEN))
        for nm,w,h in (("computer",1000,900),("tablet",820,1180)):
            print("site",nm); 
            if nm=="tablet": r=await sh("zoe","--project","the-tavern-8b770"); tmp=re.search(r"Temporary password:\s+(\S+)",r.stdout)[1]
            z=await dev("z"+nm,w,h); await z.goto(U); await z.wait_for_timeout(800)
            async def sign(pw): await z.click("[data-open=signin]"); await z.fill("[name=user]","Zoe"); await z.fill("[name=pass]",pw); await z.click("dialog [type=submit]"); await z.wait_for_timeout(1200)
            await sign("first-pass"); ok("old password refused","Wrong password" in await z.inner_text("dialog")); await z.click("[data-go=recover]"); ok("who to ask","Ask the person who runs this site" in await z.inner_text("dialog")); await z.fill("[name=user]","zoe"); await z.fill("[name=code]",old); await z.fill("[name=pass]","whatever1"); await z.click("dialog [type=submit]"); await z.wait_for_timeout(900); ok("old code refused","doesn't match" in await z.inner_text("dialog")); await z.click("[data-close]")
            await sign(tmp); ok("temporary password: asks for a new one","Choose your own password" in await z.inner_text("dialog")); await z.screenshot(path=f"/tmp/pw1_{nm}.png")
            await z.click("[data-close]"); await z.reload(); await z.wait_for_timeout(1200); ok("closed: asked again at the next visit",[await z.locator("dialog[open]").count(),await z.locator("[name=old]").count()],[1,1])
            await z.fill("[name=old]",tmp); await z.fill("[name=pass]",tmp); await z.fill("[name=pass2]",tmp); await z.click("dialog [type=submit]"); await z.wait_for_timeout(300); ok("the temporary one can't stay","different" in await z.inner_text("dialog"))
            mine="brand-new-"+nm; await z.fill("[name=pass]",mine); await z.fill("[name=pass2]",mine); await z.click("dialog [type=submit]"); await z.wait_for_selector(".code"); new=(await z.inner_text(".code")).strip(); await z.check("[name=saved]"); await z.click("dialog [type=submit]"); ok("   saved, with a new code",["t" in DB["logins/zoe"],"r" in DB["logins/zoe"]],[False,True]); await z.reload(); await z.wait_for_timeout(1000); ok("   not asked again",await z.locator("dialog[open]").count(),0)
            call("signOut","z"+nm,[]); await z.reload(); await z.wait_for_timeout(800); await sign(tmp); ok("the temporary one is dead","Wrong password" in await z.inner_text("dialog")); await z.click("[data-go=recover]"); await z.fill("[name=user]","zoe"); await z.fill("[name=code]",new); await z.fill("[name=pass]","third-pass"); await z.click("dialog [type=submit]"); await z.wait_for_timeout(1300); ok("the new code works",await z.locator("dialog[open]").count(),0); ok("no sideways scroll",await z.evaluate("()=>document.documentElement.scrollWidth<=innerWidth"))
        print("owner page"); b=await dev("b",820,1180); await b.goto(U); await b.wait_for_timeout(800); await up(b,"boss","boss-pass"); await b.goto(U+"admin/"); await b.wait_for_timeout(2500); ok("players listed",await b.evaluate("()=>[...document.querySelectorAll('#pwU option')].map(o=>o.textContent)"),["Choose a username","boss","zoe"]); ok("nothing to copy before a choice",await b.locator("#pwGo").is_visible(),False); await b.select_option("#pwU","zoe"); await b.click("#pwCopy"); c=await b.evaluate("()=>navigator.clipboard.readText()"); ok("the command",c,'curl -fsS "http://localhost:8765/reset-password.mjs" -o ~/reset-password.mjs && node ~/reset-password.mjs zoe --project the-tavern-8b770'); await b.locator("#pwBox").scroll_into_view_if_needed(); await b.screenshot(path="/tmp/pw2.png"); ok("the file is served",(await b.request.get(U+"reset-password.mjs")).status,200)
        ok("errors",E,[]); print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
