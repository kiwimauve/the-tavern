// A small Firestore stand-in that evaluates the real firestore.rules file. POST {op,p,d,u}; GET /ver for changes.
const http=require("http"),fs=require("fs");
String.prototype.size=function(){return this.length};String.prototype.matches=function(r){return new RegExp("^(?:"+r+")$").test(this)};
Array.prototype.size=function(){return this.length};Array.prototype.hasOnly=function(L){return this.every(x=>L.includes(x))};/* no toList(): a Set of the real rules has none */
const W=o=>o===null||typeof o!=="object"||Array.isArray(o)?o:new Proxy(o,{get(t,k){if(typeof k==="symbol")return t[k];if(k==="keys")return ()=>Object.keys(t);if(k==="get")return (a,b)=>a in t?W(t[a]):b;if(k==="size")return ()=>Object.keys(t).length;if(k==="__raw")return t;
  if(k==="diff")return b=>({affectedKeys:()=>{const r=b.__raw;return [...new Set([...Object.keys(t),...Object.keys(r)])].filter(q=>JSON.stringify(t[q])!==JSON.stringify(r[q]))}});if(!(k in t))throw new Error("missing "+k);return W(t[k])}});
const T=(v,t)=>t==="string"?typeof v==="string":t==="int"?Number.isInteger(v):t==="number"?typeof v==="number":t==="bool"?typeof v==="boolean":t==="list"?Array.isArray(v):(()=>{throw new Error("type "+t)})();
const IN=(a,b)=>Array.isArray(b)?b.includes(a):a in b.__raw;
let src=fs.readFileSync(process.argv[2],"utf8").replace(/\/\/ .*$/gm,"");let i=0;
const ws=()=>{while(/\s/.test(src[i]))i++},eat=s=>{ws();if(!src.startsWith(s,i))throw new Error("expected "+s+" at "+src.slice(i,i+60));i+=s.length};
function toJs(e){let o="",k=0;while(k<e.length){const m=/^(get|exists)\(\s*\//.exec(e.slice(k));if(m&&(k===0||!/[\w.]/.test(e[k-1]))){k+=m[0].length-1;let d=1,p="";while(d){const c=e[k];if(c==="(")d++;if(c===")"){d--;if(!d)break}p+=c;k++}k++;o+=m[1]+"_(`"+p.replace(/\$\(((?:[^()]|\([^()]*\))*)\)/g,"${$1}")+"`)"}else o+=e[k++]}
  return o.replace(/([\w.\[\]']+(?:\(\))?) is (string|int|number|bool|list)/g,"T($1,'$2')").replace(/('[^']*'|[\w.]+) in (\[[^\]]*\]|[\w.]+)/g,"IN($1,$2)")}
function block(){const b={rules:[],kids:[],fns:""};eat("{");for(;;){ws();if(src[i]==="}"){i++;return b}
  if(src.startsWith("match",i)){i+=5;ws();const m=/^\S+/.exec(src.slice(i));i+=m[0].length;const k=block();k.path=m[0];b.kids.push(k)}
  else if(src.startsWith("function",i)){const m=/^function (\w+)\(([^)]*)\)\s*\{\s*return ([\s\S]*?);\s*\}/.exec(src.slice(i));i+=m[0].length;b.fns+=`const ${m[1]}=(${m[2]})=>(${toJs(m[3])});`}
  else if(src.startsWith("allow",i)){const m=/^allow ([\w, ]+):\s*if ([\s\S]*?);/.exec(src.slice(i));i+=m[0].length;b.rules.push([m[1].split(",").map(s=>s.trim()),toJs(m[2])])}else throw new Error("? "+src.slice(i,i+80))}}
i=src.indexOf("match /databases");eat("match /databases/{database}/documents");const root=block();
let DB={},ver=0,stat={r:0,w:0};
function allowed(op,p,u,nd){const seg=p.split("/"),od=DB[p]===undefined?null:DB[p],req={auth:u?W({uid:u.uid,token:{email:u.email}}):null,resource:nd===undefined?null:{data:W(nd)}};
  const get_=q=>{const x=DB[q.replace("/databases/db/documents/","")];if(!x)throw new Error("no doc "+q);return {data:W(x)}},exists_=q=>DB[q.replace("/databases/db/documents/","")]!==undefined;
  const ops=[op,["get","list"].includes(op)?"read":"write"];let why=[];
  const walk=(b,rest,vars,fns)=>{fns+=b.fns;if(!rest.length)for(const [o,e] of b.rules)if(o.some(x=>ops.includes(x))){try{const names=Object.keys(vars);if(new Function("request","resource","get_","exists_","T","IN","database",...names,fns+"return ("+e+")")(req,od?{data:W(od)}:null,get_,exists_,T,IN,"db",...names.map(n=>vars[n]))===true)return true}catch(x){why.push(x.message)}}
    for(const k of b.kids){const ps=k.path.replace(/^\//,"").split("/"),v={...vars};if(/=\*\*/.test(k.path)){if(rest.length&&walk({...k,kids:[]},[],{...v},fns))return true;continue}if(ps.length>rest.length)continue;let hit=true;ps.forEach((s,n)=>{const m=/^\{(\w+)\}$/.exec(s);if(m)v[m[1]]=rest[n];else if(s!==rest[n])hit=false});if(hit&&walk(k,rest.slice(ps.length),v,fns))return true}return false};
  return walk(root,seg,{},"")||(allowed.why=why,false)}
const H={"Access-Control-Allow-Origin":"*","Access-Control-Allow-Headers":"*"};
function run({op,p,d,u}){const deny=()=>({err:"permission-denied",why:allowed.why,op,p});
  if(op==="get"){stat.r++;return allowed("get",p,u)?{d:DB[p]===undefined?null:DB[p]}:deny()}
  if(op==="list"){if(!allowed("list",p+"/x",u))return deny();const L=Object.keys(DB).filter(k=>k.startsWith(p+"/")&&k.split("/").length===p.split("/").length+1);stat.r+=L.length;return {d:L.map(k=>({id:k.split("/").pop(),data:DB[k]}))}}
  stat.w++;(stat.log=stat.log||[]).push(op+" "+p);if(op==="set"||op==="update"||op==="bump"){const o=DB[p];if(op==="update"&&!o)return {err:"not-found"};const n=op==="set"?d:op==="bump"?{...(o||{}),[d]:((o||{})[d]||0)+1}:{...o,...d};if(JSON.stringify(n).length>1048000)return {err:"invalid-argument"};if(!allowed(o?"update":"create",p,u,n))return deny();DB[p]=n;ver++;return {d:null}}
  if(op==="del"){if(DB[p]===undefined)return {d:null};if(!allowed("delete",p,u))return deny();delete DB[p];ver++;return {d:null}}
  if(op==="dump")return {d:DB,stat};if(op==="reset"){DB={};stat={r:0,w:0};return {d:null}}}
http.createServer((q,s)=>{if(q.method==="OPTIONS"){s.writeHead(204,H);s.end();return}let b="";q.on("data",c=>b+=c);q.on("end",()=>{let r;try{const o=JSON.parse(b||"{}");r=o.op==="ver"?{d:ver}:run(o);if(r.err&&process.env.LOG)console.log(JSON.stringify(r).slice(0,300))}catch(e){r={err:"internal",why:e.message}}s.writeHead(200,{...H,"Content-Type":"application/json"});s.end(JSON.stringify(r))})}).listen(8766);
console.log("ready");
