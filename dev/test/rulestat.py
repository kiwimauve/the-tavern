import json,subprocess,urllib.request
def go(rules):
    sv=subprocess.Popen(["node","/home/claude/test/fakefire.js",rules],stdout=subprocess.PIPE); sv.stdout.readline()
    def c(op,p,d=None,u=None): 
        r=json.loads(urllib.request.urlopen(urllib.request.Request("http://localhost:8766",json.dumps(dict(op=op,p=p,d=d,u=u)).encode())).read()); return r.get("err","ok")
    D="stats/2026-12-30"; o={}
    o["count"]=[c("bump",D,f) for f in ("browsers","v_home","browsers","members","v_character_sheet","v_combat_tracker","v_game_table","signins","signups","feedback","v_home")]
    cur={"browsers":2,"v_home":2,"members":1,"v_character_sheet":1,"v_combat_tracker":1,"v_game_table":1,"signins":1,"signups":1,"feedback":1}
    o["cheat"]=[c("set",D,{**cur,"browsers":4}),c("set",D,{**cur,"browsers":1}),c("set",D,{**cur,"browsers":3,"v_home":3}),c("set",D,{k:v for k,v in cur.items() if k!="members"}),c("bump",D,"other"),c("set","stats/2026-12-31",{"browsers":5}),c("set","stats/x",{"browsers":1}),c("get",D),c("del",D),c("set","rules/2",{"a":1})]
    o["seen"]=[c("get","rules/2"),c("get","rules/1")]; sv.kill(); sv.wait(); return o
R=[]
def ok(n,a,b): R.append(a==b); print(("ok  " if a==b else "KO  ")+n,a if a!=b else "")
n=go("/home/claude/the-tavern/firestore.rules"); X="permission-denied"
ok("every visit of the day is counted",n["count"],["ok"]*11); ok("nothing else gets through",n["cheat"],[X]*10); ok("owner page sees the version",n["seen"],["ok",X])
print(sum(R),"/",len(R))
import os
if os.path.exists("/tmp/old.rules"): print("before:",go("/tmp/old.rules")["count"])
