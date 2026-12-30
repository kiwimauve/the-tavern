import asyncio,sys,datetime
from playwright.async_api import async_playwright
FAKE="""window.TAVERN_TEST_BACKEND=()=>Promise.resolve({onAuth:cb=>setTimeout(()=>cb(window.__U||null),60),
 get:p=>srv('get',p,null),set:(p,d)=>srv('set',p,d),del:p=>srv('del',p,null),list:p=>srv('list',p,null),count:p=>srv('count',p,null),update:(p,d)=>srv('upd',p,d),
 bump:(p,f)=>new Promise((ok,no)=>setTimeout(()=>srv('bump',p,f).then(ok,no),LAT))});"""
async def main():
    base=sys.argv[1] if len(sys.argv)>1 else "http://localhost:8765"
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); R=[]
        def ok(n,a,b=True): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a,"" if a==b else ("expected",b))
        async def ctx(DB,lat=600,user=None,**k):
            cx=await br.new_context(**(k or {"viewport":{"width":1200,"height":900}}))
            def srv(op,path,d):
                if op=="bump":
                    if DB.get("__fail"): raise Exception("offline")
                    x=DB.setdefault(path,{}); x[d]=x.get(d,0)+1
                elif op=="get": return DB.get(path)
                elif op=="list": return [{"id":q.split("/")[1],"data":v} for q,v in DB.items() if q.startswith(path+"/")]
                elif op=="count": return len([1 for q in DB if q.startswith(path+"/")])
            await cx.expose_function("srv",srv)
            await cx.add_init_script(f"window.LAT={lat};window.__U={user or 'null'};"+FAKE); return cx
        day=lambda n=0:(datetime.date.today()-datetime.timedelta(days=n)).isoformat()
        U="{uid:'u1',email:'owner1@players.tavern.local'}"
        DB={}; cx=await ctx(DB,user=U); pg=await cx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        await pg.goto(base+"/"); await pg.wait_for_timeout(300); await pg.goto(base+"/tools/character-sheet/"); await pg.wait_for_timeout(2500)
        st=DB.get("stats/"+day(),{}); print("   home then sheet very fast:",st); ok("visitor counted once",st.get("browsers"),1); ok("signed-in visitor counted once",st.get("members"),1); ok("sheet visit",st.get("v_character_sheet"),1)
        await pg.reload(); await pg.wait_for_timeout(1500); await pg.goto(base+"/"); await pg.wait_for_timeout(1500); await pg.goto(base+"/tools/combat-tracker/"); await pg.wait_for_timeout(1500); await pg.reload(); await pg.wait_for_timeout(1200)
        ok("a whole day of visits: once each",DB["stats/"+day()],{"browsers":1,"members":1,"v_character_sheet":1,"v_home":1,"v_combat_tracker":1})
        pg2=await cx.new_page(); await pg2.goto(base+"/"); await pg2.wait_for_timeout(1300); ok("second tab: nothing more",DB["stats/"+day()]["browsers"],1); await cx.close()
        DB={"__fail":1}; cx=await ctx(DB,100); pg=await cx.new_page(); await pg.goto(base+"/"); await pg.wait_for_timeout(700); DB.pop("__fail"); await pg.reload(); await pg.wait_for_timeout(700); ok("refused, then retried",DB["stats/"+day()],{"browsers":1,"v_home":1}); await cx.close()
        # owner page
        def fill():
            D={"admins/owner1":{"since":"x"},"logins/owner1":{},"logins/lia":{},"logins/max":{}}
            for n,v in {0:{"browsers":2,"members":3,"v_character_sheet":5,"v_home":2},1:{"browsers":4,"members":2,"v_home":3,"v_character_sheet":4,"signins":1},3:{"browsers":1,"v_combat_tracker":1,"signups":1},9:{"browsers":9,"v_home":9},20:{"browsers":15,"v_home":12}}.items(): D["stats/"+day(n)]=v
            return D
        for nm,w,h,m in (("computer",1200,1000,False),("phone",390,844,True)):
            DB=fill(); cx=await ctx(DB,50,U,viewport={"width":w,"height":h},is_mobile=m,has_touch=m); pg=await cx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); await pg.goto(base+"/admin/"); await pg.wait_for_timeout(1500)
            ev=pg.evaluate; tiles=lambda:ev("()=>[...document.querySelectorAll('.tile')].map(t=>t.querySelector('span').textContent+': '+t.querySelector('b').textContent)"); ax=lambda:ev("()=>[...document.querySelectorAll('svg .axis[text-anchor=end]')].map(t=>t.textContent)")
            print(nm); print("   ",await tiles(),"\n    axis",await ax()); sz=await ev("()=>Math.round(document.querySelector('svg .axis').getBoundingClientRect().height)"); ok("  chart text readable",sz>=11); await pg.locator("#hStats").scroll_into_view_if_needed(); await pg.screenshot(path=f"/tmp/st_{nm}.png",full_page=True)
            for r in ("7d","30d","12w"):
                await pg.click(f'#rangeSeg [data-r="{r}"]'); a=await ax(); lab=await ev("()=>{const L=[...document.querySelectorAll('svg .axis[text-anchor=middle]')].map(t=>t.getBoundingClientRect());return L.every((b,i)=>!i||b.left>=L[i-1].right)}"); ok(f"  {r}: whole numbers on the axis, labels apart",[all("." not in x for x in a),lab],[True,True])
            ok("  own visits not counted here",DB["stats/"+day()]["browsers"],2)
            if await pg.locator("#noStat").count():
                await pg.click('#rangeSeg [data-r="7d"]'); T=await tiles(); ok("  tiles",T,["Accounts in total: 3","Visitors today: 5","Visitors per day, on average: 1.4","Busiest day (%s): 5"%await ev("()=>fmtDay(dayKey(new Date()))"),"New accounts, 7 days: 1","Messages, 7 days: 0"])
                await pg.locator("#noStat").check(); b=dict(DB["stats/"+day()]); await pg.goto(base+"/"); await pg.wait_for_timeout(700); ok("  owner device left out",DB["stats/"+day()],b); await pg.goto(base+"/admin/"); await pg.wait_for_timeout(900); ok("  box remembered",await pg.locator("#noStat").is_checked(),True); await pg.locator("#noStat").uncheck(); await pg.goto(base+"/"); await pg.wait_for_timeout(700); ok("  counted again",DB["stats/"+day()]["v_home"],b["v_home"]+1)
            ok("  fits",await ev("()=>document.documentElement.scrollWidth<=innerWidth")); await cx.close()
        ok("no error",errs,[]); print(sum(R),"/",len(R)); await br.close()
asyncio.run(main())
