/* The Tavern: reads the rules of one class from a file the player owns (a text, or a PDF turned into JSON page by page) and turns it into a class of the character sheet.
   CLI.read(text, ref)  {d: the class, chk:[what is left to look at]} or {err}.  ref: {spells:[{name,lvl}], prep:{class:"2,3,…"}, skills:[[key,name]], tools:[names]} from the sheet
   CLI.clean(d)         the same class with every field checked (also reads a class saved by the sheet), or null
   CLI.powers(f, cls)   what one feature does at the table: uses, Bonus Action, Reaction, free spell…
   No rules text is stored in this file: nothing leaves the page, the class is saved with the player's characters. */
(function(){
"use strict";
const SCH=["Abjuration","Conjuration","Divination","Enchantment","Evocation","Illusion","Necromancy","Transmutation"],SC2={Abjuration:"Ab",Conjuration:"Co",Divination:"Di",Enchantment:"En",Evocation:"Ev",Illusion:"Il",Necromancy:"Ne",Transmutation:"Tr"};
const AB={strength:"str",dexterity:"dex",constitution:"con",intelligence:"int",wisdom:"wis",charisma:"cha"};
const FMT="dnd2024-class",SMALL=/^(of|the|a|an|and|to|in|with|for|or|by|on|at|from)$/i,PBL=L=>2+Math.floor((L-1)/4);
const nk=s=>String(s||"").toLowerCase().normalize("NFD").replace(/[^a-z0-9]/g,""),/* short texts lose the signs of HTML: some are shown as they are */
str=(v,n)=>{v=String(v===undefined||v===null?"":v).replace(/\r/g,"");return ((n||400)>400?v:v.replace(/[<>"]/g,"")).slice(0,n||400)},int=(v,a,b,d)=>{const n=Math.round(Number(v));return Number.isFinite(n)?Math.min(b,Math.max(a,n)):d};
/* how close two words are: 0 = nothing in common, 1 = the same */
function near(a,b){a=a.toLowerCase();b=b.toLowerCase();const n=a.length,m=b.length;if(!n||!m)return 0;let p=Array.from({length:m+1},(_,j)=>j);for(let i=1;i<=n;i++){const q=[i];for(let j=1;j<=m;j++)q[j]=Math.min(p[j]+1,q[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));p=q}return 1-p[m]/Math.max(n,m)}
const best=(t,L,min)=>{let r=null,v=min;for(const x of L){const s=near(nk(t),nk(x));if(s>v){v=s;r=x}}return r};
const title=t=>String(t).replace(/[‘’]/g,"'").replace(/\s+/g," ").trim().split(" ").map((w,i)=>i&&SMALL.test(w)?w.toLowerCase():w.split("-").map(p=>p.charAt(0).toUpperCase()+p.slice(1).toLowerCase()).join("-")).join(" ");
const slug=t=>nk(t).slice(0,24);

/* what one part of a feature does, written as values instead of read in its text (see bare) */
function mech(p){if(!p||typeof p!=="object")return null;const r={n:str(p.n,60),k:["a","b","r","f"].includes(p.k)?p.k:"",once:!!p.once,grp:str(p.grp,60)},u=p.u,by=u&&Array.isArray(u.by)?u.by.slice(0,8).filter(Array.isArray).map(x=>[int(x[0],1,20,1),int(x[1],1,30,1)]):[],abs=Object.values(AB),ty=x=>str(x,14).toLowerCase().replace(/[^a-z]/g,"");
  if(u&&typeof u==="object"){r.u={rs:["short","short1"].includes(u.rs)?u.rs:"long"};if(abs.includes(u.ab)){r.u.ab=u.ab;r.u.x=int(u.x,1,2,1)}else if(by.length)r.u.by=by;else if(u.pb)r.u.pb=1;else r.u.x=int(u.x,1,20,1);if(u.slot)r.u.slot=1}
  if(p.d)r.d=str(p.d,110);if(p.slot)r.slot=1;["free","know"].forEach(k=>{if(p[k])r[k]=str(p[k],60)});if(Array.isArray(p.back))r.back=[str(p.back[0],60),p.back[1]==="short"?"short":"short1"];
  if(p.att)r.att=int(p.att,4,7,4);if(p.speed)r.speed=int(p.speed,5,60,5);if(Array.isArray(p.res))r.res=p.res.slice(0,13).map(ty);if(["H","R","W"].includes(p.train))r.train=p.train;if(Array.isArray(p.tools))r.tools=p.tools.slice(0,6).map(x=>str(x,40));
  if(p.atk&&/^\d{1,2}d\d{1,2}$/.test(p.atk.dmg))r.atk={r:!!p.atk.r,dmg:p.atk.dmg,type:ty(p.atk.type)};return r}
/* the same class without any text of its book: levels, names, spells and what each feature does. This is the only form of a class that the site may hold */
function bare(o){const d=clean(o);if(!d)return null;
  const go=F=>{const O=[...new Set(F.flatMap(f=>powers(f).opts||[]))],out=[];
    F.forEach(f=>{const w=powers(f,O.length?O:null),r={l:f.l,n:f.n,t:"",m:w.parts.map(p=>{const q=Object.assign({},p);delete q.t;return mech(q)})};if(w.opts&&(f.o||/choose one of the following/.test(f.t)))r.o=w.opts;
      const L=/^Ability Score Improvement/i.test(f.n)?((/again at [\w ]*levels? ([\d, and]+)/i.exec(f.t)||["",""])[1].match(/\d+/g)||[]).map(Number).filter(l=>l>f.l&&l<=20):[];out.push(r);L.forEach(l=>out.push(Object.assign({},r,{l})))});return out.sort((a,b)=>a.l-b.l)};
  d.feats=go(d.feats);Object.values(d.subs).forEach(s=>{s.feats=go(s.feats)});d.nsp.forEach(s=>{s.p=[]});d.u=1;return d}

/* the text of a book put into a class that has none: the values of the class stay, each feature gets its text. Returns {d, chk} */
function fill(o,src){const d=clean(o),miss=[];if(!d||!src)return null;
  const go=(F,G,w)=>F.forEach(f=>{const g=G.find(x=>x.l===f.l&&nk(x.n)===nk(f.n)&&x.t)||G.find(x=>x.l===f.l&&x.t&&near(nk(x.n),nk(f.n))>.8)||(/^Ability Score/.test(f.n)?G.find(x=>/^Ability Score/.test(x.n)&&x.t):null);if(g)f.t=g.t;else miss.push((w?w+", ":"")+f.n)});
  go(d.feats,src.feats,"");Object.entries(d.subs).forEach(([n,s])=>{const k=Object.keys(src.subs).find(x=>nk(x)===nk(n));go(s.feats,k?src.subs[k].feats:[],n)});
  d.nsp.forEach(s=>{const q=src.nsp.find(x=>nk(x.n)===nk(s.n));if(q)s.p=q.p});d.u=Date.now();return {d,chk:miss.length?["No text found for: "+miss.join("; ")+". You can paste it from the list of features."]:[]}}

/* ---------- a class, checked field by field: also what protects the sheet from a broken file ---------- */
function clean(o){
  if(!o||typeof o!=="object"||o.f!==FMT||!str(o.n).trim())return null;
  const arr=(v,n)=>(Array.isArray(v)?v:[]).slice(0,n),tab=(v,lo,hi)=>{const a=arr(v,20).map(x=>int(x,lo,hi,0));let p=0;for(let i=0;i<20;i++){p=a[i]===undefined?p:a[i];a[i]=p}return a};
  const feats=L=>arr(L,60).filter(x=>x&&typeof x==="object").map(x=>{const f={l:int(x.l,1,20,1),n:str(x.n,80).trim(),t:str(x.t,9000).trim()};if(x.q)f.q=1;if(Array.isArray(x.m))f.m=x.m.slice(0,12).map(mech).filter(Boolean);if(f.m&&Array.isArray(x.o)&&x.o.length)f.o=x.o.slice(0,8).map(y=>str(y,60));return f}).sort((a,b)=>a.l-b.l);
  const names=(L,n)=>[...new Set(arr(L,n).map(x=>str(x,60).trim()).filter(Boolean))];
  const d={f:FMT,v:1,id:"x_"+(slug(o.n)||"class"),n:str(o.n,40).trim(),src:str(o.src,120).trim()||"Imported class",u:int(o.u,0,1e14,0)||Date.now(),hd:[6,8,10,12].includes(Number(o.hd))?Number(o.hd):8,
    prim:Object.values(AB).includes(o.prim)?o.prim:"",sv:arr(o.sv,2).filter(a=>Object.values(AB).includes(a)),cast:Object.values(AB).includes(o.cast)?o.cast:"",slots:["full","half"].includes(o.slots)?o.slots:"",
    prep:tab(o.prep,0,30),cant:tab(o.cant,0,10),swP:o.swP==="level"?"level":o.swP==="long1"?"long1":"long",swC:o.swC==="long"?"long":"level",
    cols:arr(o.cols,6).filter(c=>c&&c.n).map(c=>({n:str(c.n,40),v:arr(c.v,20).map(x=>str(x,12))})),
    sk:[int((o.sk||[])[0],0,6,2),arr((o.sk||[])[1],18).map(x=>str(x,20))],tools:names(o.tools,8),toolN:int(o.toolN,0,3,0),arm:str(o.arm,4).replace(/[^LMHS]/g,""),arm2:str(o.arm2,4).replace(/[^LMHS]/g,""),wpn:str(o.wpn,120),
    eq:arr(o.eq,20).filter(Array.isArray).map(x=>[str(x[0],60),int(x[1],1,99,1)]),eqGp:int(o.eqGp,0,999,0),gp:int(o.gp,0,999,0),
    spells:names(o.spells,400),feats:feats(o.feats),subs:{}};
  if(!d.cast){d.slots="";d.prep=d.prep.map(()=>0)}
  if(o.subs&&typeof o.subs==="object")Object.keys(o.subs).slice(0,20).forEach(k=>{const s=o.subs[k]||{},n=str(k,60).trim();if(!n||n==="__proto__")return;d.subs[n]={feats:feats(s.feats),sp:arr(s.sp,12).filter(Array.isArray).map(x=>[int(x[0],1,20,3),names(x[1],8)])}});
  d.nsp=arr(o.nsp,30).filter(x=>x&&x.n).map(x=>({n:str(x.n,60),lvl:int(x.lvl,0,9,1),s:Object.values(SC2).includes(x.s)?x.s:"Tr",c:!!x.c,r:!!x.r,t:str(x.t,80),rg:str(x.rg,60),cp:str(x.cp,160),du:str(x.du,60),p:arr(x.p,8).filter(Array.isArray).map(p=>[str(p[0],60),str(p[1],3000)])}));
  return d}

/* ---------- reading a text ---------- */
/* one list of lines, each with its page and block; the numbers and letters that a scan finds in the pictures are left out */
function linesOf(o){
  const out=[];let b=0;
  const add=(t,pg,box)=>{b++;String(t).replace(/[‘’`]/g,"'").replace(/[“”]/g,'"').replace(/\u00ad/g,"").replace(/^(LEVEL \d{1,2}: (?:[A-Z][A-Z'-]+ )+)(?=[A-Z][a-z])/gm,"$1\n").split("\n").forEach((x,i)=>{x=x.replace(/\s+/g," ").trim();if(x)out.push({t:x,pg,b,box,i})})};
  if(typeof o==="string"){o.split(/\n\s*\n/).forEach(p=>add(p,1,null));return out}
  o.forEach(p=>{const B=Array.isArray(p.text_blocks)&&p.text_blocks.length?p.text_blocks:[{text:p.text||""}];
    B.forEach(q=>{const x=q.bbox,t=String(q.text||"").trim();if(!t||x&&(x[3]-x[1]<8||x[2]-x[0]<8)||x&&t.length<4&&!/\d/.test(t)||/^CHAPTER \d+/i.test(t)&&t.length<80)return;add(t,p.pdf_page||p.page||1,x&&x.length===4?x:null)})});
  return out}
/* lines joined into a text: words cut at the end of a line, lone signs left by the scan */
function join(L){let s="";const T=L.map(x=>typeof x==="string"?x:x.t);
  T.forEach((x,i)=>{if(/^[^A-Za-z0-9(]{1,3}$/.test(x)||/^[b-zB-HJ-Z]$/.test(x)||/^\d$/.test(x)&&!/^([A-Z"(]|(feet|foot|ft|miles?|minutes?|hours?|days?|rounds?|charges?)\b)/.test(T[i+1]||""))return;
    if(/[a-z]-$/.test(s)&&/^[a-z]/.test(x))s=s.slice(0,-1)+x;else s+=(s?/[A-Za-z]-$/.test(s)?"":" ":"")+x});
  return s.replace(/\bO (Hit Points|feet)/g,"0 $1").replace(/\bSpeed is O\b/g,"Speed is 0").replace(/([+−-]\d)([a-z]{3})/g,"$1 $2").replace(/\s+([.,;:)])/g,"$1").replace(/ {2,}/g," ").trim()}
const HEAD=/^l[eé]v[a-z.]{1,3}\s+(\d{1,2})\s*[:;.]\s*(\S.*)$/i;
/* a sentence that is only a few capitalized words is the name of a benefit: "Drain Magic Item." */
const SUBH=/(^|[.!?:)”"]\s+|\n)((?:[A-Z][\w'’+-]*)(?: (?:of|the|and|to|a|an|in|with|or|for|\d\+|[A-Z][\w'’+-]*)){0,6})( \([^)]{2,60}\))?\. ?(?=[A-Z])/g;
const NOTSUB=/^(Rest|Long Rest|Short Rest|DC|Hit|AC|Trigger|Response)$/;
function split(t){const out=[],re=new RegExp(SUBH.source,"g");let m,last=0,n="";while((m=re.exec(t))){if(NOTSUB.test(m[2]))continue;out.push([n,t.slice(last,m.index+m[1].length).trim()]);n=m[2];last=re.lastIndex}out.push([n,t.slice(last).trim()]);return out.filter(([a,b],i)=>a||b||!i)}
/* the text as shown: each benefit on its own line */
const pretty=t=>split(t).map(([n,x])=>(n?n+". ":"")+x).filter(Boolean).join("\n");

function read(txt,ref){
  let o=txt,chk=[];const src=typeof txt==="string"?txt.trim():"";
  if(typeof txt==="string"&&/^[[{]/.test(src)){try{o=JSON.parse(src)}catch(e){return {err:"This JSON file is damaged: it can't be read to the end."}}}
  if(o&&o.f===FMT){const d=clean(o);return d?{d,chk:toCheck(d,ref)}:{err:"This class file has no class name."}}
  let P=null;
  if(typeof o==="object"){P=Array.isArray(o)?o:Array.isArray(o.pages)?o.pages:null;if(!P||!P.some(p=>p&&(p.text||p.text_blocks)))return {err:"This JSON has no pages of text and is not a class saved by the sheet. Copy the text of the class from your book and paste it here instead."};P=P.filter(p=>p&&typeof p==="object")}
  /* the class: "As a …, you gain the following class features" */
  const GAIN=/As an? ([A-Z][A-Za-z-]+(?: [A-Z][a-z]+)?), you gain the following\s+class features/;
  let name="",L;
  if(P){const tx=p=>(p.text||p.text_blocks.map(b=>b.text).join("\n")).replace(/\s+/g," "),i=P.findIndex(p=>GAIN.test(tx(p)));if(i<0)return {err:'No class found: I look for the sentence "As a …, you gain the following class features".'};
    name=GAIN.exec(tx(P[i]))[1];let j=i;const ch=P[i].chapter;while(j+1<P.length&&j-i<40&&(ch===undefined||P[j+1].chapter===ch)&&!GAIN.test(tx(P[j+1])))j++;L=linesOf(P.slice(i,j+1))}
  else{const m=GAIN.exec(String(o).replace(/\s+/g," "));if(!m)return {err:'No class found: I look for the sentence "As a …, you gain the following class features".'};name=m[1];L=linesOf(String(o))}
  const all=L.map(x=>x.t).join("\n"),flat=all.replace(/-\n(?=[a-z])/g,"").replace(/\s+/g," "),d={f:FMT,n:name,src:typeof o==="object"&&o.title?str(o.title,120):"",sk:[2,[]],tools:[],feats:[],subs:{},cols:[]};
  const at=(re,from)=>{for(let i=from||0;i<L.length;i++)if(re.test(L[i].t))return i;return -1};
  const SP=ref.spells,spell=t=>{t=String(t).replace(/[*†]+$/,"").trim();if(t.length<3)return null;const k=nk(t);let s=SP.find(x=>nk(x.name)===k);if(!s&&t.length>5){const n=best(t,SP.map(x=>x.name),.86);s=n&&SP.find(x=>x.name===n)}return s||null};

  /* core traits */
  {const a=at(/TRAITS\b/i),b=at(/^BECOMING /i,a),T=join(L.slice(Math.max(0,a),b>a?b:a+60));let m;
    if(m=/D\s?(6|8|10|12)\s+per/i.exec(T))d.hd=+m[1];else chk.push(["core","The Hit Die wasn't found: d8 is used."]);
    if(m=/Primary Ability\s+(\w+)/i.exec(T))d.prim=AB[m[1].toLowerCase()]||"";
    if(m=/Saving Throw\s+(?:Proficiencies\s+)?(\w+) and (\w+)/i.exec(T))d.sv=[m[1],m[2]].map(x=>AB[x.toLowerCase()]).filter(Boolean);else chk.push(["core","The saving throws weren't found."]);
    if(m=/Choose (\d|any)[^A-Z]*([\s\S]{10,260})/i.exec(T)){const w=m[2].split(/Weapon |Tool Prof|Armor Train/)[0];d.sk=[+m[1]||2,ref.skills.filter(([k,n])=>w.toLowerCase().replace(/[^a-z ]/g,"").includes(n.toLowerCase())).map(x=>x[0])]}
    if(d.sk[1].length<4)chk.push(["core","The skill list may be incomplete: "+d.sk[1].length+" found."]);
    d.wpn=/Simple and Martial weapons/i.test(T)?"Simple and Martial weapons":/Simple weapons/i.test(T)?"Simple weapons":"";
    const tl=T.split(/Starting Equipment|Choose A or B/i)[0];d.tools=ref.tools.filter(n=>nk(tl).includes(nk(n)));const an=/(one|two|three) (?:other )?types? ?of ?Artisan's Tools/i.exec(tl);d.toolN=an?{one:1,two:2,three:3}[an[1].toLowerCase()]:0;
    const lt=s=>(/light/i.test(s)?"L":"")+(/medium/i.test(s)?"M":"")+(/heavy/i.test(s)?"H":"")+(/shield/i.test(s)?"S":"");d.arm=(m=/Armor Training([\s\S]{0,90}?)(?=Choose|Starting|$)/i.exec(T))?lt(m[1]):"";
    d.arm2=(m=/training with ([^.]{5,70})\./i.exec(flat))?lt(m[1]):"";
    if(m=/\(A\)([\s\S]*?)(?:;?\s*or\s*)?(?:\(B\)|$)\s*(\d+)?\s*(?:GP)?/i.exec(T)){d.gp=+m[2]||0;d.eq=[];m[1].replace(/;\s*or\s*$/,"").split(/,\s*(?:and )?|\s+and\s+(?=\d+ GP)/).map(x=>x.trim().replace(/[;.]$/,"")).filter(Boolean).forEach(x=>{let q;if(q=/^(\d+) GP$/i.exec(x)){d.eqGp=+q[1];return}q=/^(\d+) (.+)$/.exec(x);d.eq.push(q?[q[2].replace(/s$/,""),+q[1]]:[x,1])})}}

  const TF={};
  /* level table: rows start with the Proficiency Bonus, +2 to +6 */
  {let h=-1,e=-1;for(let i=0;i<L.length;i++)if(/^Class Features$/i.test(L[i].t)){h=i;break}
    if(h>=0){const s0=(()=>{for(let i=h;i>=0;i--)if(/^Proficiency$/i.test(L[i].t))return i;return Math.max(0,h-8)})(),tops=[],bots=[];
      for(let i=s0+1;i<h;i++)if(/^[A-Z][a-z]+$/.test(L[i].t)&&!/^(Level|Bonus|Proficiency)$/.test(L[i].t))tops.push(L[i].t);let i=h+1;for(;i<L.length&&!/^[\d\]\[|]/.test(L[i].t);i++)if(/^[A-Z][a-z]+$/.test(L[i].t))bots.push(L[i].t);
      const wd=/[A-Za-z]{4,}/,cols=bots.map(b=>/^Cantrips$/i.test(b)?b:((tops.shift()||"")+" "+b).trim()),rows=[];let lv=1;
      const num=t=>{t=t.replace(/^[‘'"]|[.,:;]$/g,"");if(/^[-—–=_~]+$/.test(t))return 0;t=t.replace(/^[Zz]$/,"2").replace(/^[lI|\]]$/,"1").replace(/^S$/,"5");return /^\d{1,2}$/.test(t)?+t:null};
      const isPb=(t,n)=>{const m=/^\+?\s?([2-6])\D?$/.exec(t);return !!m&&+m[1]===PBL(n)&&(/^\+/.test(t)||/[A-Z]$/.test(t))};
      for(;i<L.length&&lv<=20;i++){if(!isPb(L[i].t,lv))continue;let j=i+1,v=[],fn=wd.test(L[j].t)?L[j].t:"";j++;while(j<L.length&&num(L[j].t)===null&&j<i+6){if(wd.test(L[j].t))fn+=" "+L[j].t;j++}TF[lv]=fn.replace(/\bof([A-Z])/g,"of $1").replace(/[^\w', -]/g,"").trim().split(/, ?/).filter(Boolean);for(;j<L.length&&v.length<cols.length;j++){const n=num(L[j].t);v.push(n)}rows.push(v);lv++;e=j}
      if(rows.length===20){cols.forEach((n,c)=>{let raw=rows.map(r=>r[c]),v,bad=0,p=0;if(/Prepared/i.test(n)){const rs=Object.values(ref.prep).map(s=>s.split(",").map(Number)).map(s=>[s,raw.filter((x,i)=>x===s[i]).length]).sort((a,b)=>b[1]-a[1])[0];if(rs&&rs[1]>=13){raw=rs[0].slice()}}
          v=raw.map(x=>{if(x===null||x<p){bad++;return p}p=x;return x});if(bad)chk.push(["cols",'The column "'+n+'" of the level table had '+bad+" unreadable value"+(bad>1?"s":"")+": check it."]);
          if(/^Cantrips$/i.test(n))d.cant=v;else if(/Prepared/i.test(n))d.prep=v;else d.cols.push({n,v:v.map(x=>x?String(x):"—")})})}
      else chk.push(["cols","The level table was read up to level "+(rows.length||0)+" only: check cantrips and prepared spells."])}
    else chk.push(["cols","The level table wasn't found: fill in cantrips and prepared spells."])}

  /* spellcasting */
  {let m=/(Intelligence|Wisdom|Charisma) is your spellcasting ability/i.exec(flat)||/Spellcasting Ability\. (Intelligence|Wisdom|Charisma)/i.exec(flat);const sp=/SPELLCASTING/i.test(all)&&(d.prep||[]).some(Boolean);
    if(sp){d.cast=m?AB[m[1].toLowerCase()]:d.prim;d.slots=new RegExp("half (?:of )?your "+name+" levels","i").test(flat)?"half":"full";d.swC=/Long Rest, you can replace one of your cantrips/i.test(flat)?"long":"level";d.swP=/you can change your list of pre/i.test(flat)?"long":/Long Rest, you can replace one/i.test(flat)?"long1":"level"}}

  /* spell list: a spell name followed by its school. The rows are taken out of the text, the rest of their page stays */
  const S0=at(/SPELL LIST$/i),list=new Set(),news=new Set(),drop=new Set(),isSch=t=>!!best(t.split(" ")[0],SCH,.6),NOISE=/^([CGMR]|[CGMR], ?[RM]|[^A-Za-z]{1,3}|[a-z=]{1,3}|_+|oo)$/;
  if(S0>=0){const pgs={};for(let i=S0;i<L.length;i++)if(isSch(L[i].t)&&L[i-1]&&spell(L[i-1].t))pgs[L[i].pg]=(pgs[L[i].pg]||0)+1;
    for(let i=S0;i<L.length;i++){if((pgs[L[i].pg]||0)<4&&P||drop.has(i))continue;const t=L[i].t,w=/^(.+?) (Abjuration|Conjuration|Divination|Enchantment|Evocation|Illusion|Necromancy|Transmutation)\b/.exec(t),nx=(L[i+1]||{}).t||"";let s=SCH.includes(t)&&drop.has(i-1)?null:spell(w?w[1]:t);if(!s&&!w&&t.length>3&&nx&&/^[a-z]/.test(nx)&&spell(t+" "+nx)){s=spell(t+" "+nx);drop.add(i+1)}
      if(/^(Spell|School|Special)$/.test(t)||/^\(?LEVEL [\dO] [A-Z]+( SPELLS\)?)?$|^LEVEL \d [A-Z]+ SPELLS|^CANTRIPS$/i.test(t)){drop.add(i);continue}
      if(!s&&/^[A-Z][a-z']+( [A-Z][a-z']+)+\*?$/.test(t)&&isSch(nx)&&/^(Evoc|Conj|Abj|Trans|Div|Ill|Nec|Ench)/.test(nx)){const f=SP.filter(x=>nk(x.name).startsWith(nk(t)));if(f.length!==1){news.add(t.replace(/\*$/,""));drop.add(i);drop.add(i+1);if(NOISE.test((L[i+2]||{}).t||""))drop.add(i+2);continue}}
      /* a long name on two lines */
      if(!s&&/^[A-Z][a-z]+'s? [A-Z]/.test(t)){const f=SP.filter(x=>nk(x.name).startsWith(nk(t)));if(f.length===1){const rest=f[0].name.slice(t.length).trim();if(L.slice(i+1,i+3).some(y=>isSch(y.t.replace(/^\W+/,""))))s=f[0];for(let j=i+1;j<i+7&&L[j];j++)if(nk(L[j].t)===nk(rest)){s=f[0];drop.add(j);break}}}
      if(!s||!w&&/,$/.test(t))continue;list.add(s.name);drop.add(i);let j=i+1;while(drop.has(j)&&j<i+3)j++;if(!w&&L[j]&&(isSch(L[j].t)||/^[A-Z][a-z]*[A-Z]/.test(L[j].t)&&!HEAD.test(L[j].t)||near(L[j].t,"Transmutation")>.4)){drop.add(j);j++}while(L[j]&&j<i+5&&NOISE.test(L[j].t)){drop.add(j);j++}}}
  d.spells=[...list];if(d.cast&&list.size<10)chk.push(["spells","Only "+list.size+" spells of the class list were recognized: type the others."]);

  /* subclasses: their names come from "The A, B, and C subclasses are detailed" */
  const sm=/The ([A-Z][A-Za-z', ]{2,200}? and [A-Z][A-Za-z' ]+?)\s+subclasses are detailed/.exec(flat)||/The ([A-Z][A-Za-z', ]{2,200}? and [A-Z][A-Za-z' ]+?)\s+subclass/.exec(flat),SN=sm?sm[1].split(/, ?(?:and )?| and /).map(x=>x.trim()).filter(Boolean):[];
  const S1=(()=>{const re=/^.{0,60}SUBCLASSES$|^[\w' -]{0,30}subclasses$/i;let r=-1;for(let i=Math.max(0,S0);i<L.length;i++)if(re.test(L[i].t)){r=i;break}return r})();const starts=[];let from=S1<0?Math.max(0,S0):S1;
  SN.forEach(n=>{const up=n.toUpperCase(),a=new RegExp("^(An? )?"+n.replace(/ /g,"\\s+")+"s?\\b(?!,| spells)","i");for(let i=from+1;i<L.length;i++){const t=L[i].t;if(drop.has(i))continue;if((t===n||t.toUpperCase()===up&&t.replace(/[^A-Z]/g,"").length>t.length/2)&&!/SUBCLASS/i.test((L[i+1]||{}).t||"")||new RegExp("^An? "+n+"\\b").test(t)&&a.test(t)||new RegExp("^"+n+"s are the").test(t)){starts.push([n,i]);from=i;return}}starts.push([n,-1])});
  if(!SN.length)chk.push(["subs","No subclass was found: add them by pasting their text in the class afterwards."]);
  const vocab={};flat.split(/[^A-Za-z']+/).forEach(w=>{if(w.length>3&&/^[A-Z]?[a-z']+$/.test(w)){const k=w.toLowerCase();vocab[k]=(vocab[k]||0)+1}});const VL=Object.keys(vocab).filter(k=>vocab[k]>1);
  /* one wrong letter in a title: "Macic" is "Magic" when the text has the word */
  const fixT=t=>title(t.replace(/[^\w' +-]/g," ")).split(" ").map(w=>{const k=w.toLowerCase();if(k.length<5||vocab[k]>4||/-/.test(w))return w;const b=VL.filter(x=>x.length===k.length&&vocab[x]>(vocab[k]||0)&&[...x].filter((c,i)=>c!==k[i]).length===1).sort((a,b)=>vocab[b]-vocab[a])[0];return b?b.charAt(0).toUpperCase()+b.slice(1):w}).join(" ");
  /* features between two lines of the text */
  function feats(a,b,sub){const out=[];let cur=null,wide=false;
    const NEWT=(x,i)=>{const p=L[i-1];if(!sub||!cur||!x.box||!p||!p.box||x.b===p.b||x.pg!==p.pg||x.i)return false;const g=x.box[1]-p.box[3];return Math.abs(x.box[0]-p.box[0])<120&&g>=14&&g<70&&/^[A-Z][a-z']+[ ,]|^[A-Z][a-z]+$/.test(x.t)};
    for(let i=a;i<b;i++){if(drop.has(i))continue;const x=L[i],m=HEAD.exec(x.t);
      if(m){cur={l:+m[1],n:fixT(m[2]),L:[]};out.push(cur);continue}
      if(!sub&&cur&&x.box&&!x.i&&L[i-1].box&&x.pg===L[i-1].pg&&x.box[1]-L[i-1].box[3]>=40&&/^[A-Z]{5,}/.test(x.t)){cur=null;continue} // a box beside the rules
      if(NEWT(x,i)||sub&&!cur&&/^(You gain the following|When you |Whenever )/.test(x.t)){cur={l:0,n:"",L:[],q:1};out.push(cur)}
      if(cur){if(/^\W*\w{0,6}LASS$/i.test(x.t)&&/[A-Z]{2}/.test(x.t)||sub&&x.t.toUpperCase()===sub.toUpperCase()&&x.t.replace(/[^A-Z]/g,"").length>x.t.length/2)continue;cur.L.push(x);if(x.box&&x.box[2]-x.box[0]>420&&L.filter(y=>y.b===x.b).length>12)cur.w=1}}
    return out}
  const first=starts.find(x=>x[1]>=0),endC=Math.min(S0>=0?S0:L.length,first?first[1]:L.length);
  const pack=(f,sub)=>{const t=pretty(join(f.L)).slice(0,9000),r={l:f.l,n:f.n,t};if(f.q||f.w)r.q=1;if(f.w)chk.push(["feat",(sub?sub+", ":"")+f.n+": two columns of the page are mixed in its text."]);return r};
  d.feats=feats(0,endC,"").map(f=>{const b=(TF[f.l]||[]).find(x=>nk(x).startsWith(nk(f.n))||near(nk(x),nk(f.n))>.8);if(b)f.n=title(b);return pack(f,"")});
  /* a feature that the level table announces, and whose text the scan lost */
  Object.keys(TF).forEach(l=>TF[l].forEach(x=>{if(/subclass|ability score|epic boon/i.test(x)||d.feats.some(f=>f.l===+l&&near(nk(f.n),nk(x))>.7))return;const n=title(x);if(/^[A-Z][A-Za-z' -]{4,40}$/.test(n)){d.feats.push({l:+l,n,t:"",q:1});chk.push(["feat","Level "+l+": the level table names \""+n+"\", but its text wasn't found. Type it from your book."])}}));
  const RAW={};starts.forEach(([n,i],k)=>{if(i<0){d.subs[n]={feats:[],sp:[]};chk.push(["subs","The text of "+n+" wasn't found."]);return}const nx=starts.slice(k+1).find(x=>x[1]>=0);let e=nx?nx[1]:at(/^(This new spells? appears|These new spells)/i,i);if(e<0)e=L.length;while(!nx&&/^SPELLS?$/i.test((L[e-1]||{}).t||""))e--;RAW[n]=feats(i,e,n)});
  const lvs=(()=>{const c={};Object.values(RAW).forEach(F=>new Set(F.filter(f=>f.l).map(f=>f.l)).forEach(l=>c[l]=(c[l]||0)+1));const n=Object.keys(RAW).length;return Object.keys(c).map(Number).filter(l=>c[l]>=Math.max(1,n/2.5)).sort((a,b)=>a-b)})();
  Object.entries(RAW).forEach(([n,F])=>{
    /* titles the scan lost: the level comes from the neighbours, the name from the text */
    for(let i=0;i<F.length;i++){if(F[i].l)continue;let j=i;while(j<F.length&&!F[j].l)j++;const p=i?F[i-1].l:lvs[0]||3,nx=j<F.length?F[j].l:21,left=lvs.filter(l=>l>p&&l<nx);for(let k=i;k<j;k++)F[k].l=left.length===j-i?left[k-i]:p}
    F.filter(f=>!f.n).forEach(f=>{const t=join(f.L);let m;if(m=/specified in the ([A-Z][\w' ]+ Spells) table/.exec(t))f.n=m[1];
      else{const o=Object.values(RAW).flat().find(x=>x!==f&&x.n&&x.l===f.l&&!x.q&&join(x.L).slice(0,40)===t.slice(0,40));if(o)f.n=o.n;else{m=/\b(?:your|an?|the) ([A-Z][a-z]+(?: [A-Z][a-z]+)+)/.exec(t.replace(/(Long|Short) Rest|Hit Points?|Bonus Action|Magic action|Artisan's Tools|\w+'s Tools|Arcane Focus|Attack Roll/g,"")) ;f.n=m?m[1]:"Feature"}}
      chk.push(["feat",n+", level "+f.l+": the title is missing in the text. I wrote \""+f.n+"\": check it."])});
    const sp=[];F.forEach(f=>{if(!/ Spells$/.test(f.n))return;const T=f.L.map(x=>x.t),k=T.findIndex(t=>/^Spells$/i.test(t)),R=[];if(k<0)return;T.slice(k+1).forEach(t=>{if(/^\d{1,2}$|^i\.?$/.test(t))R.push([+t||0,""]);else if(/^(\d{1,2}) (.+)/.test(t))R.push([+RegExp.$1,RegExp.$2]);else if(R.length)R[R.length-1][1]+=(R[R.length-1][1]?" ":"")+t});
      const std=[3,5,9,13,17];R.filter(r=>r[1]).forEach((r,i,A)=>{const nm=[];r[1].split(/,\s*/).forEach(x=>{const s=spell(x);if(s)nm.push(s.name);else if(x.trim()){nm.push(title(x));chk.push(["spells",n+': "'+title(x)+'" isn\'t in the spell list of the sheet.'])}});sp.push([A.length===5&&d.slots==="half"?std[i]:r[0]||3,nm])})});
    d.subs[n]={feats:F.map(f=>pack(f,n)),sp}});

  /* new spells described with the class */
  news.forEach(n=>{let i=-1;for(let j=0;j<L.length;j++)if(nk(L[j].t)===nk(n)&&/^Level \d|cantrip/i.test((L[j+1]||{}).t||""))i=j;const s=spell(n);if(s){list.add(s.name);return}
    if(i<0){chk.push(["spells",'"'+n+"\" is on the class list, but the sheet doesn't know this spell and its text wasn't found."]);return}
    const T=join(L.slice(i+1,i+90)),h=/^(?:Level (\d) (\w+)|(\w+) cantrip)/i.exec(T),g=(a,b)=>{const m=new RegExp(a+":\\s*([\\s\\S]*?)\\s*(?="+b+")","i").exec(T);return m?m[1].trim():""};
    const du=/Duration:\s*((?:Concentration, up to )?(?:Instantaneous|Until dispelled(?: or triggered)?|Special|\d+ (?:minutes?|hours?|days?|rounds?)))/i.exec(T),t=du?T.slice(du.index+du[0].length):T,body=t.split(/ (?:Tiny|Small|Medium|Large|Huge) (?:Construct|Beast|Fey|Fiend|Undead|Elemental|Dragon|Celestial|Aberration|Plant)/)[0].replace(/\s+(o )?[A-Z]{4,}( [A-Z]{4,})*\s*$/,"").trim();
    (d.nsp=d.nsp||[]).push({n,lvl:h&&h[1]?+h[1]:0,s:SC2[best((h&&(h[2]||h[3]))||"",SCH,.6)]||"Tr",c:!!du&&/^Conc/i.test(du[1]),r:/or Ritual/i.test(T.slice(0,200)),t:g("Casting Time","Range:"),rg:g("Range","Components:"),cp:g("Components","Duration:"),du:du?du[1]:"",p:split(body).filter(x=>x[1])});list.add(n)});
  d.spells=[...list].sort();
  const c=clean(d);if(!c)return {err:"The class couldn't be read."};if(!c.feats.length)return {err:"No features were found: I look for titles like \"Level 1: Spellcasting\"."};
  return {d:c,chk:chk.map(x=>x[1]).concat(toCheck(c,ref).filter(x=>!chk.some(y=>y[1]===x)))}}
function toCheck(d,ref){const out=[],K=new Set(ref.spells.map(s=>nk(s.name)).concat((d.nsp||[]).map(s=>nk(s.n)))),miss=[...new Set(d.spells.concat(Object.values(d.subs).flatMap(s=>s.sp.flatMap(x=>x[1]))))].filter(n=>!K.has(nk(n)));
  if(miss.length)out.push(miss.length+" spell"+(miss.length>1?"s aren't":" isn't")+" in the spell database of the sheet: "+miss.join(", ")+".");if(!Object.keys(d.subs).length)out.push("This class has no subclass.");return out}

/* ---------- what a feature does ---------- */
function powers(f,more){
  const T=String(f.t||"").replace(/\n/g," "),S=split(T),out=[];let opts=null,m;
  if(f.m)return {ex:/^Extra Attack$/i.test(f.n)?2:0,opts:f.o||null,parts:f.m.map(p=>Object.assign({},p,{t:!T?p.d||"":f.m.length<2?T:(S.find(x=>nk(x[0])===nk(p.n))||["",""])[1]}))};
  if(m=/choose one of the following [a-z ]{3,40}: ((?:[A-Z]\w+, )+(?:or|and) [A-Z]\w+)/.exec(T))opts=m[1].split(/, (?:or |and )?/);
  if(!opts&&more)opts=more;let grp="";
  S.forEach(([n,t])=>{if(opts&&opts.includes(n))grp=n;const p={n:n||"",t,grp:opts?grp:""};let m;
    /* the first kind of action named in the text */
    p.k=[["b",/\b(?:as|take|use) (?:a|this|your) Bonus Action/i],["r",/\btake (?:a|this) Reaction|\bas a Reaction|\buse (?:your|a) Reaction/i],["a",/\b(?:as|take) a (?:Magic|Utilize) action/i]].map(([k,re])=>[k,t.search(re)]).filter(x=>x[1]>=0).sort((a,b)=>a[1]-b[1]).map(x=>x[0])[0]||(/\bonce (?:per turn|on each of your turns)/i.test(t)?"f":"");
    p.once=/once (?:per|on each of your) turns?|no more than once per turn/i.test(t);
    const rs=/Short or Long Rest/i.test(t)?"short":"long",ab=/equal to (twice )?your (Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma) modifier/i,nT=/number of times equal to (twice )?your (Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma) modifier/i.exec(t);
    if(nT)p.u={ab:AB[nT[2].toLowerCase()],x:nT[1]?2:1,rs};
    else if(/number of times equal to your Proficiency Bonus/i.test(t))p.u={pb:1,rs};
    else if(/\bonce you [^.]{3,60}, you can't [^.]*(?:until|unless) you finish/i.test(t))p.u={x:1,rs};
    if(p.u&&/(?:Long|Short) Rest or (?:expend|spend) a (?:level \d\+? )?spell slot/i.test(t))p.u.slot=1;
    if(!p.u&&/\bexpend (?:a|one) (?:level (\d)\+? )?spell slot/i.test(t)&&p.k)p.slot=1;
    if(m=/\bcast ([A-Z][\w']*(?: (?:of|the|and|from|with|to|[A-Z][\w']*))*) without expending a spell slot/.exec(t))p.free=m[1];
    if(m=/\bYou know the ([A-Z][\w']*(?: [A-Z][\w']*)*) cantrip/.exec(t))p.know=m[1];
    if(m=/finish a Short Rest, you regain (one|all) expended uses? of your ([A-Z][\w' ]+?)(?: feature| if|\.)/.exec(t))p.back=[m[2],m[1]==="all"?"short":"short1"];
    if(m=/attune to (?:up to )?(four|five|six|seven) magic items/i.exec(t))p.att={four:4,five:5,six:6,seven:7}[m[1].toLowerCase()];
    if(m=/^Your Speed increases by (\d+) feet/.exec(t))p.speed=+m[1];
    if(/^You gain Resistance to /.test(t))p.res=(/^You gain Resistance to ([^.]*)/.exec(t)[1].match(/\b(Acid|Bludgeoning|Cold|Fire|Force|Lightning|Necrotic|Piercing|Poison|Psychic|Radiant|Slashing|Thunder)\b/g)||[]).map(x=>x.toLowerCase());
    if(m=/(?:proficiency|training) with (Heavy armor|Martial Ranged weapons|Martial weapons)/.exec(t))p.train={"Heavy armor":"H","Martial Ranged weapons":"R","Martial weapons":"W"}[m[1]];
    if(m=/gain proficiency with ([^.]+)\./.exec(t)){const L=m[1].split(/,? and (?:the )?|, /).filter(x=>/(Tools|Supplies|Kit)$/.test(x));if(L.length)p.tools=L}
    if(m=/counts as an? (?:Simple|Martial) (Melee|Ranged) weapon[\s\S]{0,120}?deals (\d+d\d+) (\w+) damage/.exec(t))p.atk={r:m[1]==="Ranged",dmg:m[2],type:m[3].toLowerCase()};
    out.push(p)});
  return {ex:/^Extra Attack$/i.test(f.n)?2:0,opts,parts:out}}
window.CLI={read,clean,bare,fill,powers,split,FMT,slug,near,nk};
})();
