/* The Tavern: a player's own content for the character sheet (subclasses, species, lineages, backgrounds, feats, spells, items, class options, creatures).
   MCL.K                 the kinds: {key:[one, several]}
   MCL.clean(o)          one entry with every field checked, or null. Also what protects the sheet from a broken or hostile file
   MCL.blank(k, ctx)     an empty entry to fill in by hand
   MCL.read(k, text, ref)  a pasted text -> {L:[entries], chk:[what is left to look at, one list per entry]} or {err}
   MCL.file(text, ref, k)  a file: entries saved by the sheet, a simple JSON list, or a text
   MCL.marks(t)          what a rules text does at the table: action, uses, free spell, resistance…
   ref: {spells:[names], classes:{id:name}, feats:[names], weapons:[names], armors:[names], skills:[[key,name]]}
   Nothing leaves the page: the entries are saved with the player's characters. No rules text is stored in this file. */
(function(){
"use strict";
const FMT="dnd2024-own",LIST="dnd2024-own-list",ABS=["str","dex","con","int","wis","cha"],ABF={strength:"str",dexterity:"dex",constitution:"con",intelligence:"int",wisdom:"wis",charisma:"cha"};
const DMG=["acid","bludgeoning","cold","fire","force","lightning","necrotic","piercing","poison","psychic","radiant","slashing","thunder"];
const SCH={Ab:"Abjuration",Co:"Conjuration",Di:"Divination",En:"Enchantment",Ev:"Evocation",Il:"Illusion",Ne:"Necromancy",Tr:"Transmutation"};
const K={sub:["Subclass","Subclasses"],species:["Species","Species"],lin:["Lineage","Lineages"],bg:["Background","Backgrounds"],feat:["Feat","Feats"],spell:["Spell","Spells"],item:["Item","Items"],opt:["Class option","Class options"],beast:["Creature","Creatures"]};
const CAT={origin:"Origin feat",general:"General feat",style:"Fighting Style feat",epic:"Epic Boon"};
const MK={A:"Armor",P:"Potion",R:"Ring",O:"Rod",S:"Scroll",T:"Staff",N:"Wand",W:"Weapon",I:"Wondrous Item",w:"Weapon, not magic",a:"Armor, not magic",g:"Gear, not magic"},MR={C:"Common",U:"Uncommon",R:"Rare",V:"Very Rare",L:"Legendary",A:"Artifact","?":"Rarity varies"};
const FXN=["ac","save","atk","dmg","sdc","satk","sdmg","sv"],FXT=["xd","xt","res","imm","vul","sab","hd"];
const nk=s=>String(s||"").toLowerCase().normalize("NFD").replace(/[^a-z0-9]/g,""),slug=s=>nk(s).slice(0,28)||"x";
/* short texts lose the signs of HTML: some are shown or used as they are */
const str=(v,n)=>{v=String(v===undefined||v===null?"":v).replace(/\r/g,"");return ((n||200)>200?v:v.replace(/[<>"|]/g,"")).slice(0,n||200)};
const nm=v=>{const s=str(v,60).replace(/\s+/g," ").trim();return s in {}||s==="__proto__"?"":s};
const int=(v,a,b,d)=>{const n=Math.round(Number(v));return Number.isFinite(n)?Math.min(b,Math.max(a,n)):d},dec=(v,b)=>{const n=Number(v);return Number.isFinite(n)?Math.min(b,Math.max(0,n)):0};
const arr=(v,n)=>(Array.isArray(v)?v:[]).slice(0,n),one=(v,L,d)=>L.includes(v)?v:d;
const types=v=>[...new Set(String(Array.isArray(v)?v.join(" "):v||"").toLowerCase().match(/[a-z]+/g)||[])].filter(x=>DMG.includes(x));

/* ---------- checking ---------- */
/* a feature: l level, n title, t text; a action (b, r, a, f), u uses (a number, "pb" or an ability), rs rest, c spell cast without a slot, k spell always known, r and m damage types, v speed */
function feature(x){if(!x||typeof x!=="object")return null;const f={l:int(x.l,1,20,1),n:str(x.n,80).trim(),t:str(x.t,9000).trim()};if(!f.n&&!f.t)return null;
  f.a=one(x.a,["b","r","a","f"],"");f.u=x.u==="pb"||ABS.includes(x.u)?x.u:int(x.u,0,20,0)||"";f.rs=x.rs==="short"?"short":"long";f.c=nm(x.c);f.k=nm(x.k);f.r=types(x.r);f.m=types(x.m);f.v=int(x.v,-30,60,0);if(x.o)f.o=1;return f}
const feats=L=>arr(L,60).map(feature).filter(Boolean).sort((a,b)=>a.l-b.l);
function clean(o){
  if(!o||typeof o!=="object"||!K[o.k])return null;const n=nm(o.n);if(!n)return null;
  const d={f:FMT,v:1,k:o.k,id:"",n,src:str(o.src,80).trim(),u:int(o.u,0,1e14,0)||Date.now()},k=o.k,names=(L,m)=>[...new Set(arr(L,m).map(nm).filter(Boolean))],keys=(L,m)=>[...new Set(arr(L,m).map(x=>str(x,24).replace(/[^a-z_0-9]/g,"")).filter(Boolean))];
  if(k==="sub"){d.cls=str(o.cls,26).replace(/[^a-z_0-9]/g,"");if(!d.cls)return null;d.t=str(o.t,3000).trim();d.feats=feats(o.feats);d.sp=arr(o.sp,20).filter(Array.isArray).map(x=>[int(x[0],1,20,3),names(x[1],8)]).filter(x=>x[1].length);
    d.th=o.th&&ABS.includes(o.th.ab)&&/^[a-z]{3,10}$/.test(o.th.L||"")?{ab:o.th.ab,L:o.th.L}:null}
  else if(k==="species"||k==="lin"){if(k==="lin"){d.of=nm(o.of);d.ed=str(o.ed,8);if(!d.of)return null}
    Object.assign(d,{t:str(o.t,3000).trim(),size:str(o.size,80).trim(),speed:int(o.speed,0,120,k==="lin"?0:30),dv:int(o.dv,0,300,0),res:types(o.res),imm:types(o.imm),sk:keys(o.sk,6),hpl:int(o.hpl,0,3,0),nat:Array.isArray(o.nat)&&int(o.nat[0],0,25,0)?[int(o.nat[0],10,25,13),one(o.nat[1],ABS,"")]:null,feats:feats(o.feats)})}
  else if(k==="bg")Object.assign(d,{t:str(o.t,5000).trim(),ab:arr(o.ab,6).filter(a=>ABS.includes(a)),sk:keys(o.sk,4),feat:str(o.feat,60).trim(),tool:/^\*(art|mus|game)$/.test(o.tool)?o.tool:nm(o.tool),eq:arr(o.eq,30).filter(Array.isArray).map(x=>[nm(x[0]),int(x[1],1,999,1)]).filter(x=>x[0]),gp:int(o.gp,0,999,0)});
  else if(k==="feat")Object.assign(d,{cat:one(o.cat,Object.keys(CAT),"general"),pre:str(o.pre,160).trim(),ab:arr(o.ab,6).filter(a=>ABS.includes(a)),rep:!!o.rep,ini:!!o.ini,hpl:int(o.hpl,0,5,0),ac:int(o.ac,0,5,0),sk:int(o.sk,0,6,0),t:str(o.t,3000).trim(),feats:feats(o.feats)});
  else if(k==="spell")Object.assign(d,{lvl:int(o.lvl,0,9,1),s:SCH[o.s]?o.s:"Ev",c:!!o.c,r:!!o.r,ct:str(o.ct,200).trim()||"Action",rg:str(o.rg,80).trim(),cp:str(o.cp,300).trim(),du:str(o.du,80).trim()||"Instantaneous",t:str(o.t,9000).trim(),up:str(o.up,2000).trim(),cl:keys(o.cl,20)});
  else if(k==="item"){Object.assign(d,{mk:one(o.mk,Object.keys(MK),"I"),mr:one(o.mr,Object.keys(MR),"?"),att:o.att===true||o.att==="1"?"1":str(o.att,80).trim(),wt:dec(o.wt,5000),val:dec(o.val,1e7),base:str(o.base,400).trim(),t:str(o.t,9000).trim(),fx:{}});
    const f=o.fx&&typeof o.fx==="object"?o.fx:{};FXN.forEach(x=>{const v=int(f[x],-20,30,0);if(v)d.fx[x]=v});FXT.forEach(x=>{const v=str(f[x],60).trim();if(v)d.fx[x]=v});["res","imm","vul"].forEach(x=>{if(d.fx[x]){const t=types(d.fx[x]).join(", ");if(t)d.fx[x]=t;else delete d.fx[x]}});if(d.fx.xt)d.fx.xt=types(d.fx.xt)[0]||"";if(d.fx.sab&&!ABS.includes(d.fx.sab)||!d.fx.sab!==!d.fx.sv){delete d.fx.sab;delete d.fx.sv}
    ["xd","hd"].forEach(x=>{if(d.fx[x]&&!/^[+-]?\d*d?\d+(\s*[+-]\s*\d+)?$/.test(d.fx[x]))delete d.fx[x]});
    if(d.mk==="w")d.w={g:one(o.w&&o.w.g,["SM","SR","MM","MR"],"SM"),dmg:/^\d+(d\d+)?$/.test(o.w&&o.w.dmg)?o.w.dmg:"1d6",type:types(o.w&&o.w.type)[0]||"slashing",props:str(o.w&&o.w.props,160).trim(),mas:str(o.w&&o.w.mas,10).replace(/[^a-z]/g,"")};
    if(d.mk==="a")d.arm={k:one(o.arm&&o.arm.k,["L","M","H","S"],"L"),ac:int(o.arm&&o.arm.ac,0,25,11),str:int(o.arm&&o.arm.str,0,20,0),st:o.arm&&o.arm.st?1:0}}
  else if(k==="opt")Object.assign(d,{g:one(o.g,["inv","meta"],"inv"),lv:int(o.lv,1,20,o.g==="meta"?2:1),cost:int(o.cost,0,9,1),rep:!!o.rep,c:nm(o.c),t:str(o.t,3000).trim()});
  else if(k==="beast"){d.t=str(o.t,20000);const m=o.m;if(!m||typeof m!=="object"||!Array.isArray(m.ab))return null;d.m=JSON.parse(JSON.stringify(m,(x,v)=>x==="__proto__"?undefined:typeof v==="string"?v.slice(0,6000):v));d.m.n=n}
  d.id=/^my_[a-z]+_[a-z0-9_]{1,60}$/.test(o.id||"")&&o.id.startsWith("my_"+k+"_")?o.id:idOf(d);return d}
const idOf=d=>"my_"+d.k+"_"+(d.k==="sub"?slug(d.cls).slice(0,14)+"_":d.k==="lin"?slug(d.of).slice(0,14)+"_":"")+slug(d.n);
function blank(k,x){x=x||{};const b={k,n:x.n||"",src:""};
  if(k==="sub")Object.assign(b,{cls:x.cls||"fighter",feats:[],sp:[],th:null});if(k==="species"||k==="lin")Object.assign(b,{of:x.of||"",ed:x.ed||"",speed:k==="lin"?0:30,size:"Medium",feats:[],res:[],imm:[],sk:[]});
  if(k==="bg")Object.assign(b,{ab:[],sk:[],feat:"",tool:"",eq:[],gp:0,t:""});if(k==="feat")Object.assign(b,{cat:x.cat||"general",ab:[],feats:[]});
  if(k==="spell")Object.assign(b,{lvl:x.lvl===undefined?1:x.lvl,s:"Ev",ct:"Action",rg:"",cp:"V, S",du:"Instantaneous",t:"",up:"",cl:x.cl||[]});if(k==="item")Object.assign(b,{mk:x.mk||"I",mr:"U",att:"",wt:0,val:0,base:"",fx:{},t:""});
  if(k==="opt")Object.assign(b,{g:x.g||"inv",lv:x.g==="meta"?2:1,cost:1,t:"",c:""});if(k==="beast")b.t="";return b}

/* ---------- what a text does ---------- */
const COND=/\b(until|while|when|whenever|if|choose|chosen|for \d|for one|your choice|associated|determined|next)\b/i;
const sent=t=>String(t).replace(/\s+/g," ").split(/(?<=[.!?])\s+/);
function marks(t,ref){const T=String(t||"").replace(/\s+/g," "),o={};let m;const SP=ref&&ref.spells||[];
  const k=[["b",/\b(?:as|take|use|using) (?:a|this|your) bonus action/i],["r",/\b(?:take|use|using) (?:a|this|your) reaction|\bas a reaction/i],["a",/\b(?:as|take|use|using) (?:an?|your) (?:(?:magic|utilize) )?action\b/i]].map(([x,re])=>[x,T.search(re)]).filter(x=>x[1]>=0).sort((a,b)=>a[1]-b[1])[0];
  const once=/once (?:per|on each of your) turns?|no more than once per turn/i.test(T);if(k)o.a=k[0];else if(once)o.a="f";if(once)o.o=1;
  if(/short or long rest|short rest/i.test(T))o.rs="short";
  if(m=/number of times equal to (?:twice )?your (strength|dexterity|constitution|intelligence|wisdom|charisma) modifier/i.exec(T))o.u=ABF[m[1].toLowerCase()];
  else if(/number of times equal to your proficiency bonus/i.test(T))o.u="pb";
  else if(m=/you can use this (?:feature|trait|benefit|ability) (once|twice|three times)/i.exec(T))o.u={once:1,twice:2,"three times":3}[m[1].toLowerCase()];
  else if(/\bonce you (?:use|cast|do|have|take)[^.]{0,90}, you can'?t [^.]*(?:until|unless) you finish|can'?t use (?:it|this (?:feature|trait|benefit)) again until you finish|regain the ability to do so when you finish/i.test(T))o.u=1;
  /* spells: the names are looked up in the spell list, longest first */
  const near=re=>{const x=re.exec(T);if(!x)return "";const r=T.slice(x.index+x[0].length,x.index+x[0].length+60).toLowerCase();return SP.filter(n=>r.startsWith(n.toLowerCase())).sort((a,b)=>b.length-a.length)[0]||""};
  const free=near(/\bcast (?:the )?(?=[A-Za-z])/i);if(free&&/without (?:expending )?(?:a|using a) spell slot|once with this|with this trait|without a slot|at will/i.test(T)){o.c=free;if(!o.u&&!/at will/i.test(T))o.u=1}
  const kn=near(/\byou (?:always )?know the (?=[A-Za-z])/i)||(/always have (?:the )?/i.test(T)?near(/\balways have (?:the )?(?=[A-Za-z])/i):"");if(kn)o.k=kn;
  sent(T).forEach(s=>{if(COND.test(s.replace(/^While wearing [^,]+,|^While holding [^,]+,/i,"")))return;
    if(m=/\b(?:have|gain|grants?(?: you)?) resistance to ((?:(?!immun)[^.])*)damage/i.exec(s))o.r=types(m[1]);
    if(m=/\bimmun(?:e|ity) to ((?:(?!resist)[^.])*)damage/i.exec(s))o.m=types(m[1]);
    if(m=/\byour (?:walking )?speed increases by (\d+)/i.exec(s))o.v=+m[1]});
  if(!o.r||!o.r.length)delete o.r;if(!o.m||!o.m.length)delete o.m;if(!o.u)delete o.rs;return o}
const mk=(l,n,t,ref)=>Object.assign({l,n,t},marks(t,ref));

/* ---------- reading a text ---------- */
const HEAD=/^l[eé]v[a-z.]{1,3}\s+(\d{1,2})\s*[:;.–—-]\s*(\S.*)$/i,SMALL=/^(of|the|a|an|and|to|in|with|for|or|by|on|at|from)$/i;
const tidy=t=>String(t).replace(/\r/g,"").replace(/[‘’`´]/g,"'").replace(/[“”]/g,'"').replace(/\u00ad/g,"").replace(/[\u00a0\u2009\u202f\t]/g," ").replace(/\u2212/g,"-").replace(/^[ ]*[•▪◦*·]\s*/gm,"");
const lines=t=>tidy(t).split("\n").map(x=>x.replace(/ {2,}/g," ").trim());
const title=t=>t===t.toUpperCase()&&/[A-Z]{3}/.test(t)?t.toLowerCase().split(" ").map((w,i)=>i&&SMALL.test(w)?w:w.replace(/(^|[-(])([a-z])/g,(x,a,b)=>a+b.toUpperCase())).join(" "):t;
/* a line that is only a title: short, no end of sentence, words with a capital */
const isTitle=x=>{if(!x||x.length>60||/[.,:;!?]$/.test(x)||/^\d/.test(x))return false;const w=x.split(" ");return w.length<8&&w.every(q=>/^["'(]?[A-Z0-9+]/.test(q)||SMALL.test(q))&&/^[A-Z]/.test(x)};
/* "Name. text": a few words with a capital before the first point */
const LEAD=/^((?:[A-Z][\w'+/-]*)(?: (?:of|the|and|to|a|an|in|with|or|for|from|\d\+?|[A-Z][\w'+/-]*)){0,6}(?: \([^)]{1,60}\))?)\s?[.:]\s+(?=\S)/,NOLEAD=/^(?:You|The|This|While|When|As|If|Each|It|An?|Once|These|On|At|Hit|DC|Trigger|Response|Note|See)\b(?!.* )/;
const lead=x=>{const m=LEAD.exec(x);return m&&!NOLEAD.test(m[1])&&m[1].length<70?[m[1],x.slice(m[0].length)]:null};
const para=L=>{let s="";L.forEach(x=>{if(!x){if(s&&!/\n$/.test(s))s+="\n";return}s+=(s&&!/\n$/.test(s)?/[a-z]-$/.test(s)?"":/[.!?:]$/.test(s)&&/^[A-Z]/.test(x)&&lead(x)?"\n":" ":"")+x});return s.trim()};
const ord=t=>{const m=/\b(\d{1,2})(?:st|nd|rd|th)[ -]level\b|\blevel (\d{1,2})\b/i.exec(sent(t).slice(0,2).join(" "));const n=m?Number(m[1]||m[2]):0;return n>=1&&n<=20?n:0};
/* the features of a subclass or species: "Level 3: Name", a title alone above its text, or "Name. text" */
function features(L,ref,min,inline){const F=[];let cur=null;const push=(l,n)=>{cur={l,n:title(n).replace(/[.:]$/,""),b:[]};F.push(cur)};
  L.forEach((x,i)=>{let m=HEAD.exec(x);if(m){push(+m[1],m[2]);return}
    if(m=/^(\d{1,2})(?:st|nd|rd|th)[ -]level .{0,40}(feature|trait|ability)s?$/i.exec(x)){if(cur&&!cur.b.filter(Boolean).length)cur.l=+m[1];return}
    const nx=L.slice(i+1).find(Boolean);if(isTitle(x)&&nx&&!isTitle(nx)&&(x.length<46)&&(!cur||!cur.b.filter(Boolean).length||/[.!?)"]$/.test(cur.b.filter(Boolean).pop()))){push(0,x);return}
    m=inline&&lead(x);if(m){push(0,m[0]);cur.b.push(m[1]);return}
    if(cur)cur.b.push(x)});
  return F.map(f=>{const t=para(f.b);return mk(Math.max(min,f.l||(inline&&!/^(?:starting at|when you reach|at|beginning at|once you reach)\b/i.test(t)?0:ord(t))||min),f.n,t,ref)}).filter(f=>f.n)}
const cut=(L,re)=>{const i=L.findIndex(x=>re.test(x));return i<0?["",-1]:[L[i].replace(re,"").trim(),i]};
const abil=t=>[...new Set((String(t).match(/strength|dexterity|constitution|intelligence|wisdom|charisma/gi)||[]).map(x=>ABF[x.toLowerCase()]))];
const skills=(t,ref)=>(ref.skills||[]).filter(([,n])=>new RegExp("\\b"+n+"\\b","i").test(t)).map(x=>x[0]);
const firstName=L=>{const i=L.findIndex(Boolean);return i>=0&&L[i].length<=60&&!/[.!?]$/.test(L[i])?[title(L[i]).replace(/[:]$/,""),i]:["",-1]};
const needName=(d,c)=>{if(!d.n)c.unshift("The name wasn't found: type it.")};

const R={
  sub(t,ref,x){let L=lines(t);const c=[],d=blank("sub",x),all=L.join(" ");let [n,i]=firstName(L);d.n=n;L=L.slice(i+1);
    const C=Object.entries(ref.classes||{}),has=re=>C.find(([,q])=>new RegExp(re.replace("@",q),"i").test(all));const cl=has("\\b@ (?:subclass|feature|level\\b)")||has("\\blevel \\d+ @\\b|\\b\\d+(?:st|nd|rd|th)[ -]level @\\b")||(!x||!x.cls?has("\\b@\\b"):null);if(cl)d.cls=cl[0];else if(!x||!x.cls)c.push("The class wasn't found: choose it.");
    const SP=new Map((ref.spells||[]).map(s=>[nk(s),s])),sp={};L=L.filter(q=>{const m=/^(\d{1,2})(?:st|nd|rd|th)?\s*[:.]?\s+(.+)$/.exec(q);if(!m||+m[1]>20)return true;const N=m[2].replace(/\s*\([^)]*\)/g,"").split(/,|;/).map(s=>nk(s)).filter(Boolean),ok=N.filter(s=>SP.has(s));if(!ok.length||ok.length<N.length/2)return true;const l=Math.max(3,+m[1]);sp[l]=(sp[l]||[]).concat(ok.map(s=>SP.get(s)));if(ok.length<N.length)c.push("Level "+m[1]+" spells: "+m[2].split(/,|;/).filter(s=>!SP.has(nk(s.replace(/\([^)]*\)/g,"")))).map(s=>s.trim()).join(", ")+" not in the spell list. Add "+(N.length-ok.length>1?"them":"it")+" as a spell first, then type the name here.");return false});
    d.sp=Object.entries(sp).map(([l,N])=>[+l,N]);L=L.filter(q=>!/^(?:\w+ )?(?:level|class level)\s+(?:prepared )?spells?$/i.test(q));const a=L.findIndex(q=>HEAD.test(q)||isTitle(q));d.t=para(L.slice(0,a<0?undefined:a));d.feats=a<0?[]:features(L.slice(a),ref,3);
    if(!d.feats.length)c.push("No feature was found: add them below, or put each title alone on its line.");if(/\b(?:1st|2nd)[ -]level\b|\blevel [12]\b/i.test(all)&&d.feats.length)c.push("Written for the 2014 rules? Features of levels 1 and 2 are placed at level 3, like every 2024 subclass.");
    if(/spellcasting/i.test(d.feats.map(f=>f.n).join(" "))&&/(?:wizard|cleric|druid|sorcerer) (?:spell )?(?:list|cantrips|spells)/i.test(all)){const q=/(wizard|cleric|druid|sorcerer) (?:spell )?(?:list|cantrips|spells)/i.exec(all)[1].toLowerCase(),b=/(intelligence|wisdom|charisma) (?:is|as) your spellcasting ability|spellcasting ability (?:is|for)[^.]*?(intelligence|wisdom|charisma)/i.exec(all);d.th={L:q,ab:b?ABF[(b[1]||b[2]).toLowerCase()]:q==="wizard"?"int":q==="sorcerer"?"cha":"wis"}}
    needName(d,c);return [[d,c]]},
  species(t,ref,x,k){let L=lines(t);const c=[],d=blank(k||"species",x);let [n,i]=firstName(L);d.n=n.replace(/ (?:traits|species)$/i,"");L=L.slice(i+1).filter(q=>!/^.{0,40}\btraits$/i.test(q));
    const key=(re,f)=>{const [v,j]=cut(L,re);if(j>=0){f(v);L.splice(j,1)}};key(/^Creature Type\s*[:.]\s*/i,v=>{if(v&&!/^(?:You are a )?humanoid/i.test(v))d.t=v.length<60?"Creature type: "+v:v});key(/^Size\s*[:.]\s*/i,v=>{d.size=/medium[^.]*small|small[^.]*medium/i.test(v)?"Medium or Small":(/tiny|small|medium|large/i.exec(v)||["Medium"])[0].replace(/^./,q=>q.toUpperCase())});
    key(/^Speed\s*[:.]\s*/i,v=>{const m=/(\d+)\s*(?:feet|ft)/i.exec(v);if(m)d.speed=+m[1];const o=/\b(fly|swim|climb|burrow)(?:ing)?\s*(?:speed)?[^.\d]*(?:(\d+)|equal)/i.exec(v);if(o)c.push("It also has a "+o[1].toLowerCase()+" speed: it stays in the text.")});
    const F=features(L,ref,1,true),keep=[];const all=F.map(f=>f.t).join(" ");let m;
    F.forEach(f=>{if(/^(Age|Alignment|Languages?)$/i.test(f.n))return;if(/^Ability Score Increases?$/i.test(f.n)){c.push("2014 rules: "+f.t.slice(0,160)+" The sheet leaves it out, because 2024 puts these bonuses in the background.");return}
      if(/darkvision/i.test(f.n+" "+f.t)&&(m=/(\d{2,3})[ -]?(?:feet|foot|ft)/i.exec(f.t))&&/darkvision/i.test(f.n)){d.dv=Math.max(d.dv||0,+m[1]);if(f.t.length<420)return}
      if(f.r){d.res.push(...f.r);delete f.r}if(f.m){d.imm.push(...f.m);delete f.m}
      if(m=/hit point maximum increases by (\d)[^.]*(?:,? and it increases by \1|every time|whenever|each time)/i.exec(f.t))d.hpl=+m[1];
      if(m=/(?:base (?:AC|armor class)|your (?:AC|armor class)) (?:is|equals|of|becomes) (\d\d)(?: (?:\+|plus) your (dexterity|constitution) modifier)?/i.exec(f.t))d.nat=[+m[1],m[2]?ABF[m[2].toLowerCase()]:""];
      if(m=/\b(?:have|gain) proficiency (?:in|with) the ([A-Z][\w ]+?) skills?/i.exec(f.t))if(!/\bor\b|choice|choose/i.test(m[1])){const s=skills(m[1],ref);if(s.length)d.sk.push(...s)}
      if(m=/\byour speed (?:is|increases to) (\d+) feet/i.exec(f.t))d.speed=+m[1];
      keep.push(f);
      /* spells that come at character levels 3 and 5 */
      const S3=[];sent(f.t).forEach(s=>{const l=/\b(?:level|levels) (\d+)|\b(\d+)(?:st|nd|rd|th) level/i.exec(s),q=l&&marks(s.replace(/\bcast (?:the )?/i,"cast ")+" with this trait.",ref).c;if(q&&Number(l[1]||l[2])>1&&!S3.some(y=>y.c===q)&&!F.some(y=>y!==f&&y.c===q))S3.push({l:Number(l[1]||l[2]),n:f.n+": "+q,t:s,c:q,u:1,rs:/short/i.test(f.t)?"short":"long"})});if(S3.length&&f.l<2){if(S3.some(y=>y.c===f.c)){delete f.c;delete f.u;delete f.rs}keep.push(...S3)}});
    d.feats=keep;d.res=[...new Set(d.res)];d.imm=[...new Set(d.imm)];d.sk=[...new Set(d.sk)];if(!keep.length&&!d.dv)c.push("No trait was found: add them below, or start each one with its name and a point.");if(/proficiency in (?:one|two|the .{3,60} or )/i.test(all))c.push("A skill of your choice: mark it in Skills on the Play tab.");needName(d,c);return [[d,c]]},
  lin(t,ref,x){return R.species(t,ref,x,"lin")},
  bg(t,ref,x){let L=lines(t);const c=[],d=blank("bg",x);let [n,i]=firstName(L);d.n=n.replace(/^background:?\s*/i,"");L=L.slice(i+1);let T=L.join("\n");
    const KEYS="Ability Scores?|Feat|Skill Proficienc(?:y|ies)|Tool Proficienc(?:y|ies)|Languages?|Equipment|Feature(?=:)|Suggested Characteristics",get=k=>{const m=new RegExp("(?:^|\\n|(?<=[a-z).]))(?:"+k+")\\s*[:.]\\s*([\\s\\S]*?)(?=(?:\\n|(?<=[a-z).]))(?:"+KEYS+")\\s*[:.]|$)","i").exec(T);return m?m[1]:""};
    d.ab=abil(get("Ability Scores?"));const fe=get("Feat").replace(/\s*\(see[^)]*\)/i,"").split("\n")[0].replace(/\.$/,"").trim();d.feat=fe;d.sk=skills(get("Skill Proficienc(?:y|ies)").split("\n")[0],ref);
    const tl=get("Tool Proficienc(?:y|ies)").split("\n")[0].replace(/\.$/,"").trim();d.tool=/gaming set/i.test(tl)?"*game":/musical instrument/i.test(tl)?"*mus":/artisan/i.test(tl)?"*art":/^none|^choose/i.test(tl)?"":tl.split(/,| and /)[0].trim();
    const eq=get("Equipment").replace(/\n/g," "),A=(/\(A\)\s*([\s\S]*?)(?:;?\s*or\s*\(B\)|$)/i.exec(eq)||[0,eq])[1];const gp=/(\d+)\s*(?:GP|gold)/i.exec(A);d.gp=gp?+gp[1]:0;
    d.eq=A.replace(/,?\s*(?:and )?(?:a )?(?:belt )?(?:pouch )?(?:containing )?\d+\s*(?:GP|gold)[^,]*/i,"").split(/,(?![^(]*\))/).map(s=>s.replace(/^\s*and /,"").trim().replace(/\.$/,"")).filter(Boolean).map(s=>{const m=/^(\d+) (.+)$/.exec(s),a=/^(?:an?|the|one|a set of) (.+)$/i.exec(s);return [m?m[2]:a?a[1].replace(/^./,q=>q.toUpperCase()):s,m?+m[1]:1]}).filter(s=>s[0].length<61).slice(0,20);
    const f=/(?:^|\n)Feature:\s*([^\n]+)\n([\s\S]*?)(?=\nSuggested Characteristics|$)/i.exec(T);const first=T.search(new RegExp("(?:^|\\n)(?:"+KEYS+")\\s*[:.]","i"));d.t=[first>0?para(T.slice(0,first).split("\n")):"",f?f[1].trim()+". "+para(f[2].split("\n")):""].filter(Boolean).join("\n");
    if(!d.ab.length)c.push("No ability scores were found. Leave the boxes empty to allow all six (2014 rules).");if(!d.sk.length)c.push("The skills weren't found: tick them.");if(!fe)c.push("No feat: you choose the Origin feat yourself.");else if(!(ref.feats||[]).some(q=>nk(q)===nk(fe)||nk(q)===nk(fe.replace(/\s*\(.*$/,""))))c.push("“"+fe+"” isn't in the feat list: add it as a feat too, and the background will find it.");needName(d,c);return [[d,c]]},
  feat(t,ref,x){const H=/^(?:\(?(Origin|General|Fighting Style|Epic Boon)(?: feat)?\b(?!\.)[^.]{0,120}|Prerequisites?\s*:\s*.{2,120})$/i,L=lines(t),S=blocks(L,H);return S.map(B=>{const c=[],d=blank("feat",x);let [n,i]=firstName(B);d.n=n.replace(/\s*\[.*$/,"");B=B.slice(i+1);const j=B.findIndex(q=>H.test(q));
      if(j>=0&&j<3){const q=B[j],m=/origin|general|fighting style|epic boon/i.exec(q);if(m)d.cat={origin:"origin",general:"general","fighting style":"style","epic boon":"epic"}[m[0].toLowerCase()];d.pre=((/prerequisites?\s*:?\s*([^)]*)/i.exec(q)||[])[1]||"").trim();B.splice(j,1)}else c.push("The kind of feat wasn't found: check it.");
      const a=B.findIndex(q=>lead(q)||isTitle(q)),F=a<0?[]:features(B.slice(a),ref,1,true);d.t=para(a<0?B:B.slice(0,a)).replace(/^You gain the following benefits?[.:]\s*/i,"");
      const all=d.t+" "+F.map(f=>f.n+". "+f.t).join(" "),up=/increase (?:your |one )?([^.]{0,140}?) (?:score )?by 1\b/i.exec(all);if(up)d.ab=/ability score|score of your choice/i.test(up[1])&&!abil(up[1]).length?ABS.slice():abil(up[1]);
      d.feats=F.filter(f=>!/^Ability Score Increase$/i.test(f.n)&&!/^Repeatable$/i.test(f.n));d.rep=/\bRepeatable\b|take this feat (?:more than once|multiple times)/i.test(all);if(/add your proficiency bonus[^.]*initiative|initiative[^.]*add your proficiency bonus/i.test(all))d.ini=true;
      let m;if(/hit point maximum increases by (?:an amount equal to )?twice your (?:character )?level/i.test(all))d.hpl=2;if(m=/proficiency in any combination of (\w+) (?:skills|tools)/i.exec(all))d.sk={two:2,three:3,four:4}[m[1]]||0;
      if(!d.feats.length&&d.t)d.feats=[mk(1,d.n,d.t,ref)],d.t="";needName(d,c);return [d,c]})},
  spell(t,ref,x){const N="(?:level (\\d)|(\\d)(?:st|nd|rd|th)?[- ]level)",SC="(abjuration|conjuration|divination|enchantment|evocation|illusion|necromancy|transmutation)",H=new RegExp("^(?:"+N+" "+SC+"|"+SC+" cantrip)\\b.*$","i");
    const S=blocks(lines(t).map(q=>q.replace(new RegExp("("+SC+" cantrip|"+N+" "+SC+")([^\\n]*?)(?=Casting Time)","i"),(z,...a)=>{const p=a[a.length-2];return (p>0&&/[a-z)']/.test(q[p-1])?"\n":"")+z+"\n"})).join("\n").split("\n"),H);
    return S.map(B=>{const c=[],d=blank("spell",x);let [n,i]=firstName(B);d.n=n;const j=B.findIndex(q=>H.test(q));if(j>=0){const m=H.exec(B[j]);d.lvl=m[4]?0:Number(m[1]||m[2]);d.s=Object.keys(SCH).find(q=>SCH[q].toLowerCase()===(m[3]||m[4]).toLowerCase());if(/ritual/i.test(B[j]))d.r=true;const p=/\(([^)]*)\)/.exec(B[j]);if(p)d.cl=cls(p[1],ref);B=B.slice(Math.max(i,j)+1)}else{c.push("The level and school weren't found: check them.");B=B.slice(i+1)}
      let T=B.join("\n").trim(),m=/Casting Time\s*:?\s*([\s\S]*?)\s*Range(?:\/Area)?\s*:?\s*([\s\S]*?)\s*Components?\s*:?\s*([\s\S]*?)\s*Duration\s*:?\s*([\s\S]*)$/i.exec(T);
      if(m){const f=s=>s.replace(/\s+/g," ").trim();d.ct=f(m[1]).replace(/^1 action$/i,"Action").replace(/^1 bonus action/i,"Bonus Action").replace(/^1 reaction/i,"Reaction");d.rg=f(m[2]);d.cp=f(m[3]);if(/\britual\b/i.test(d.ct))d.r=true;
        const q=/^(Concentration,? ?(?:up to )?(?:an? |one |\d+ )?(?:minutes?|hours?|rounds?|days?)?|Instantaneous(?: or [^\n.]{3,40})?|Until dispelled(?: or triggered)?|Special|(?:up to )?\d+ (?:minutes?|hours?|rounds?|days?))/i.exec(m[4])||/^([^\n]{0,60})/.exec(m[4]);d.du=f(q[1]);T=m[4].slice(q[0].length).trim();d.c=/^concentration/i.test(d.du)}
      else c.push("Casting Time, Range, Components and Duration weren't all found: fill them in.");
      T=T.replace(/(?:^|\n)\s*(?:Spell Lists?|Classes?)\s*[:.]\s*([^\n]+)/i,(z,a)=>{const q=cls(a,ref);if(q.length)d.cl=q;return ""});
      const u=/(?:^|\n|(?<=[.)]) ?)(?:Using a Higher-Level Spell Slot|At Higher Levels|Cantrip Upgrade)\s*[.:]\s*([\s\S]*)$/i.exec(T);if(u){d.up=(d.lvl?"":"Cantrip Upgrade. ")+para(u[1].split("\n"));T=T.slice(0,u.index)}d.t=para(T.split("\n"));
      if(!d.t)c.push("The text of the spell is empty.");if(!d.cl.length)c.push("No class was found: tick the classes that can prepare it.");needName(d,c);return [d,c]})},
  item(t,ref,x){const H=/^(Armor|Potion|Ring|Rod|Scroll|Staff|Wand|Weapon|Wondrous Item|Shield)\b[^.]{0,160}\b(common|uncommon|rare|legendary|artifact|varies|unknown)\b.*$/i;
    return blocks(lines(t),H).map(B=>{const c=[],d=blank("item",x);let [n,i]=firstName(B);d.n=n;B=B.slice(i+1);let j=B.findIndex(q=>H.test(q)),wb="";
      if(j>=0){const q=B[j],k=H.exec(q)[1].toLowerCase();d.mk=k==="shield"?"A":Object.keys(MK).find(z=>/[A-Z]/.test(z)&&MK[z].toLowerCase()===k);d.mr={c:"C",u:"U",r:"R",v:"V",l:"L",a:"A"}[((/\b(very rare|uncommon|common|rare|legendary|artifact)\b/i.exec(q)||["?"])[0][0]).toLowerCase()]||"?";if(/varies/i.test(q))d.mr="?";
        const a=/\(\s*requires attunement\s*([^)]*)\)/i.exec(q);if(a)d.att=a[1].trim()||"1";const b=/^\w+(?: item)?\s*\(([^)]*)\)/i.exec(q);wb=k==="shield"?"shield":b&&!/attunement/i.test(b[1])?b[1]:"";B.splice(0,j+1)}
      else c.push("The line with the kind and rarity wasn't found: choose them.");
      d.base=base(wb,d.mk,ref);if(wb&&!d.base)c.push("“"+wb+"”: choose what it is made from.");let T=para(B);let m;
      T=T.replace(/\s*\bWeight\s*:?\s*([\d.,½¼]+)\s*(?:lbs?|pounds?)\.?/i,(z,a)=>{d.wt=a==="½"?.5:a==="¼"?.25:Number(a.replace(",","."))||0;return ""});d.t=T.trim();d.fx=fxOf(T);if(d.mk==="T"&&d.fx.atk)d.base=d.base||"Quarterstaff";if(!d.t)c.push("The text of the item is empty.");needName(d,c);return [d,c]})},
  opt(t,ref,x){const L=lines(t),c=[],d=blank("opt",x);const [n,i]=firstName(L);d.n=n;let B=L.slice(i+1),m;if(/\bsorcery points?\b|metamagic/i.test(t))d.g="meta";else if(/warlock|invocation|pact/i.test(t))d.g="inv";if(d.g==="meta"){d.lv=2;if(m=/cost:?\s*(\d)|spend (\d) sorcery|(\d) sorcery points?/i.exec(t))d.cost=+(m[1]||m[2]||m[3])}
    B=B.filter(q=>{if(/^Prerequisites?\s*:/i.test(q)){if(m=/level (\d+)|(\d+)(?:st|nd|rd|th)[ -]level/i.exec(q))d.lv=+(m[1]||m[2]);return !/level/i.test(q)||/pact of|,/.test(q)}return !/^Cost\s*:/i.test(q)});d.t=para(B);d.rep=/Repeatable/i.test(t);if(/without expending a spell slot|at will/i.test(t))d.c=marks(t,ref).c||"";needName(d,c);if(!d.t)c.push("The text is empty.");return [[d,c]]},
  beast(t){const S=window.SBP;if(!S)return [];return S.all(t,[]).map(r=>{if(!r||!r.m)return null;return [{k:"beast",n:r.m.n,m:r.m,t:S.text(r.m)},r.chk.map(q=>q.m)]}).filter(Boolean)}
};
const cls=(t,ref)=>Object.entries(ref.classes||{}).filter(([,n])=>new RegExp("\\b"+n.replace(/[^\w ]/g,".")+"\\b","i").test(t)).map(q=>q[0]);
/* several entries in one text: each starts on the title above the line that H recognizes */
function blocks(L,H){const at=[];L.forEach((x,i)=>{if(!H.test(x))return;let j=i-1;while(j>=0&&!L[j])j--;if(j>=0&&L[j].length<=60&&!/[.!?]$/.test(L[j])&&!H.test(L[j]))at.push(j)});if(at.length<2)return [L];return at.map((a,q)=>L.slice(a,at[q+1]))}
function base(b,k,ref){b=String(b||"").toLowerCase().replace(/\s+/g," ");/* "Half Plate Armor" alone isn't also "Plate Armor" */const alone=L=>n=>{const big=L.filter(m=>m!==n&&m.includes(n));return !big.length||big.reduce((t,m)=>t.split(m.toLowerCase()).join(" "),b).includes(n.toLowerCase())};if(!b)return "";const W=(ref.weapons||[]).filter(n=>new RegExp("\\b"+n.toLowerCase()+"\\b").test(b)),A=(ref.armors||[]).filter(n=>b.includes(n.toLowerCase())||b.includes(n.toLowerCase().replace(/ armor$/,""))&&n!=="Plate Armor"||n==="Plate Armor"&&/(?<!half )plate/.test(b));
  if(k==="W"||k==="T"||k==="O"){if(/any (?:simple or martial|weapon|melee or ranged)|^any$/.test(b))return "@any";if(/any (?:simple |martial )?melee|melee weapon/.test(b))return "@melee";if(/any sword/.test(b))return (ref.weapons||[]).filter(n=>/sword|Rapier|Scimitar/.test(n)).join(",");if(/any axe/.test(b))return (ref.weapons||[]).filter(n=>/axe/i.test(n)).join(",");return W.filter(alone(W)).join(",")}
  if(k==="A"){if(/shield/.test(b))return "Shield";if(/medium or heavy/.test(b))return /hide/.test(b)?"@MHx":"@MHx";if(/any|light, medium|armor \(/.test(b)||/^(?:light|medium|heavy)/.test(b))return "@LMH";return A.filter(n=>n!=="Shield").filter(alone(A)).join(",")}return ""}
/* the numbers an item puts on the sheet by itself: only what always applies while it is worn or held */
function fxOf(T){const f={};let m;T=T.replace(/,? ?\bwhile (?:you(?: are|'re)? |it is )?(?:wear|hold|carry|attuned|worn|held|on your person)[^.,]*(?=[.,])/gi,"");
  sent(T).forEach(s=>{if(/\b(?:until|for \d+ (?:minutes?|hours?|rounds?)|charges?|bonus action|magic action|reaction|instead|against|unless|expend|thrown|throw|if|choose|roll a|some or all|next)\b/i.test(s))return;
    const re=/\+(\d) bonus to ([^.;]*)/gi;while((m=re.exec(s))){const v=+m[1],q=m[2];if(/(?<!spell )attack (?:rolls )?and damage rolls|(?<!spell )attack rolls and damage rolls/i.test(q))f.atk=f.dmg=v;if(/\bAC\b|armor class/i.test(q))f.ac=v;if(/saving throws\b(?! DC)/i.test(q))f.save=v;if(/spell attack/i.test(q))f.satk=v;if(/spell save DC|saving throw DCs?/i.test(q))f.sdc=v}
    if(m=/spell save DC and spell attack (?:bonus|rolls)[^.]*increase by (\d)/i.exec(s))f.sdc=f.satk=+m[1];
    if(m=/your (strength|dexterity|constitution|intelligence|wisdom|charisma) (?:score )?(?:is|becomes|changes to) (\d\d)/i.exec(s)){f.sab=ABF[m[1].toLowerCase()];f.sv=+m[2]}
    if((m=/extra (\d+d\d+) (\w+) damage/i.exec(s))&&types(m[2]).length&&!/\b(?:undead|fiend|dragon|giant|once|first|20)\b/i.test(s)){f.xd=m[1];f.xt=types(m[2])[0]}
    if(/\byou (?:have|gain)|grants? you|immune to/i.test(s)){const k=marks(s);if(k.r)f.res=k.r.join(", ");if(k.m&&/\byou\b/i.test(s))f.imm=k.m.join(", ")}});return f}

function read(k,t,ref,x){t=String(t||"").slice(0,400000);if(!t.trim())return {err:"Paste a text first."};if(!R[k])return {err:"Choose what you want to add."};
  if(/^\s*[[{]/.test(t))return file(t,ref,k,x);let L;try{L=R[k](t,ref||{},x||{})}catch(e){return {err:"This text couldn't be read. Write it by hand, or copy only the part you need."}}
  L=L.filter(q=>q&&q[0]);if(!L.length)return {err:k==="beast"?"No stat block was found: I look for AC, HP, Speed and the six ability scores.":"Nothing was found in this text."};return {L:L.map(q=>q[0]),chk:L.map(q=>q[1])}}
/* simple JSON lists: [{name, description, …}], with the usual names of the fields */
const flat=v=>v===undefined||v===null?"":typeof v==="string"||typeof v==="number"?String(v):Array.isArray(v)?v.map(flat).filter(Boolean).join("\n"):typeof v==="object"?[v.name||v.title,flat(v.description||v.desc||v.text||v.entries||v.effect)].filter(Boolean).join(". "):"";
const pick=(o,...N)=>{for(const n of N){const q=Object.keys(o).find(z=>nk(z)===nk(n));if(q!==undefined&&o[q]!==null&&o[q]!==""&&o[q]!==undefined)return o[q]}return ""};
const KIND={subclass:"sub",subclasses:"sub",archetypes:"sub",species:"species",race:"species",races:"species",lineages:"lin",backgrounds:"bg",background:"bg",feats:"feat",feat:"feat",spells:"spell",spell:"spell",items:"item",magicitems:"item",item:"item",invocations:"opt",metamagic:"opt",monsters:"beast",creatures:"beast",beasts:"beast"};
function textOf(k,o){const g=(...N)=>flat(pick(o,...N)),n=g("name","title","nom"),D=g("description","desc","text","entries","rules","effect","fulltext"),T=pick(o,"traits","features","benefits","abilities"),tr=Array.isArray(T)?T.map(x=>typeof x==="string"?x:(x.level||x.lvl?"Level "+(x.level||x.lvl)+": "+flat(x.name||x.title)+"\n":flat(x.name||x.title)+". ")+flat(x.description||x.desc||x.text||x.entries)).join("\n"):T&&typeof T==="object"?Object.entries(T).map(([a,b])=>a+". "+flat(b)).join("\n"):flat(T);
  if(k==="spell"){const l=g("level","lvl"),z=/cantrip|^0$/i.test(l)?g("school")+" cantrip":"Level "+(/\d/.exec(l)||["1"])[0]+" "+g("school");return [n,z+(/true|yes/i.test(String(pick(o,"ritual")))?" (ritual)":""),"Casting Time: "+g("casting_time","castingTime","time"),"Range: "+g("range"),"Components: "+g("components")+(g("material")?" ("+g("material")+")":""),"Duration: "+(/true|yes/i.test(String(pick(o,"concentration")))&&!/conc/i.test(g("duration"))?"Concentration, ":"")+g("duration"),D,g("higher_level","higherLevel","at_higher_levels","upcast")?"At Higher Levels. "+g("higher_level","higherLevel","at_higher_levels","upcast"):"",g("classes","class","spell_lists")?"Classes: "+g("classes","class","spell_lists").replace(/\n/g,", "):""].join("\n")}
  if(k==="item"){const a=pick(o,"attunement","requires_attunement","requiresAttunement"),at=a===true||/^(true|yes|required|oui|1)$/i.test(String(a))?" (Requires Attunement)":/attunement/i.test(String(a))?" ("+String(a).replace(/[()]/g,"")+")":a&&typeof a==="string"&&!/^(no|none|false|non)$/i.test(a)?" (Requires Attunement "+a+")":"";return [n,(g("type","category","kind")||"Wondrous Item")+", "+(g("rarity")||"varies")+at,D,g("weight")?"Weight: "+g("weight").replace(/[^\d.]/g,"")+" lb":""].join("\n")}
  if(k==="feat"){const p=g("prerequisite","prerequisites");return [n,(g("category","type","kind")||"General")+" Feat"+(p?" (Prerequisite: "+p+")":""),D,tr].filter(Boolean).join("\n").replace(/ Feat Feat/i," Feat")}
  if(k==="species"||k==="lin")return [n,g("size")?"Size: "+g("size"):"",g("speed")?"Speed: "+g("speed"):"",tr,D].filter(Boolean).join("\n");
  if(k==="bg")return [n,"Ability Scores: "+g("ability_scores","abilityScores","abilities"),g("feat")?"Feat: "+g("feat"):"","Skill Proficiencies: "+g("skills","skill_proficiencies","skillProficiencies").replace(/\n/g,", "),"Tool Proficiency: "+g("tools","tool_proficiency","toolProficiency"),"Equipment: "+g("equipment").replace(/\n/g,", "),D].filter(Boolean).join("\n");
  return [n,D,tr].filter(Boolean).join("\n")}
function file(t,ref,k,x){let o;try{o=JSON.parse(t)}catch(e){if(/^\s*[[{]/.test(t))return {err:"This JSON file is damaged: it can't be read to the end."};return k?read(k,t,ref,x):{err:"Choose what this text describes first."}}
  const out={L:[],chk:[]},own=q=>{const d=clean(q);if(d){out.L.push(d);out.chk.push([])}};
  if(o&&(o.f===FMT||o.f===LIST)){(o.f===LIST?arr(o.list,2000):[o]).forEach(own);return out.L.length?out:{err:"This file has nothing the sheet can use."}}
  if(o&&o.f==="dnd2024-class")return {cls:t};if(o&&o.abil&&Array.isArray(o.classes))return {err:"This is a character. Load it from Notes and backup, under “Load a character”."};
  const G=[];if(Array.isArray(o))G.push([k,o]);else if(o&&typeof o==="object"){Object.entries(o).forEach(([a,v])=>{const z=KIND[nk(a)];if(Array.isArray(v)&&v.some(q=>q&&typeof q==="object"&&flat(pick(q,"name","title","nom"))))G.push([z||k,v]);else if(z&&v&&typeof v==="object"&&!Array.isArray(v))G.push([z,Object.entries(v).map(([n,q])=>Object.assign({name:n},q&&typeof q==="object"?q:{description:q}))])});if(!G.length&&flat(pick(o,"name","title","nom")))G.push([k,[o]])}
  if(G.some(g=>!g[0]))return {err:"Choose what this file contains first (spells, items, feats…)."};
  G.forEach(([z,L])=>arr(L,2000).forEach(q=>{if(!q||typeof q!=="object")return;if(q.f===FMT||K[q.k]&&q.n){own(q);return}if(!flat(pick(q,"name","title","nom")))return;const r=read(z,textOf(z,q),ref,x);if(r.L&&r.L[0]){r.L[0].n=r.L[0].n||flat(pick(q,"name","title","nom")).slice(0,60);r.L[0].src=r.L[0].src||flat(pick(q,"source","book")).slice(0,80);out.L.push(r.L[0]);out.chk.push(r.chk[0])}}));
  return out.L.length?out:{err:"No entry with a name was found in this file."}}
/* a short line for the lists of spells and the turn helper, in the words the sheet knows ("DEX save", "spell attack", "8d6 Fire") */
function brief(d){const T=d.t.replace(/\s+/g," "),o=[];let m;if(m=/(melee|ranged) spell attack/i.exec(T))o.push(m[1][0].toUpperCase()+m[1].slice(1).toLowerCase()+" spell attack");if(m=/(strength|dexterity|constitution|intelligence|wisdom|charisma) saving throw/i.exec(T))o.push(ABF[m[1].toLowerCase()].toUpperCase()+" save");if(m=/(\d+d\d+)(?: ?\+ ?\d+)? (\w+) damage/i.exec(T))if(types(m[2]).length)o.push(m[1]+" "+m[2][0].toUpperCase()+m[2].slice(1).toLowerCase());
  const s=T.length>190?T.slice(0,T.lastIndexOf(" ",185))+"…":T;return ((o.length?o.join(", ")+". ":"")+s).replace(/\|/g," ")}
const heal=d=>{const T=d.t.replace(/\s+/g," "),m=/regains? (?:a number of )?hit points equal to (\d+d\d+)( ?(?:\+|plus) your spellcasting ability modifier)?/i.exec(T);if(!m)return null;const u=/healing increases by (\d+d\d+)/i.exec(d.up);return {d:m[1],mod:m[2]?1:0,...(u?{up:u[1]}:{})}};
window.MCL={K,CAT,MK,MR,SCH,DMG,FMT,LIST,clean,blank,read,file,marks,features,brief,heal,types,nk,idOf};
})();
