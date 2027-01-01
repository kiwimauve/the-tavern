/* The Tavern: reads the text of one stat block (2024 or 2014 layout, copied from a web page, a PDF or a scan) and turns it into a monster of the DM Combat Tracker.
   SBP.learn(monsters)  words and names of the SRD, used to repair scanned words
   SBP.read(text)       {m, fix:[what was repaired], chk:[{m:message, at:text to look at, to:proposed text}], out:[lines left out], ocr} or {err}
   SBP.text(m)          the same monster as clean text; SBP.read(SBP.text(m)).m gives m back
   Nothing leaves the page: the DM pastes a text of their own, and the monster is saved with their other monsters. */
(function(){
"use strict";
const SZ=["Tiny","Small","Medium","Large","Huge","Gargantuan"],HD={Tiny:4,Small:6,Medium:8,Large:10,Huge:12,Gargantuan:20},TY=["Aberration","Beast","Celestial","Construct","Dragon","Elemental","Fey","Fiend","Giant","Humanoid","Monstrosity","Ooze","Plant","Undead"];
const AB=["Str","Dex","Con","Int","Wis","Cha"],SK={Athletics:0,Acrobatics:1,"Sleight of Hand":1,Stealth:1,Arcana:3,History:3,Investigation:3,Nature:3,Religion:3,"Animal Handling":4,Insight:4,Medicine:4,Perception:4,Survival:4,Deception:5,Intimidation:5,Performance:5,Persuasion:5};
const XP={"0":10,"1/8":25,"1/4":50,"1/2":100,"1":200,"2":450,"3":700,"4":1100,"5":1800,"6":2300,"7":2900,"8":3900,"9":5000,"10":5900,"11":7200,"12":8400,"13":10000,"14":11500,"15":13000,"16":15000,"17":18000,"18":20000,"19":22000,"20":25000,"21":33000,"22":41000,"23":50000,"24":62000,"25":75000,"26":90000,"27":105000,"28":120000,"29":135000,"30":155000};
const SEC=["Traits","Actions","Bonus Actions","Reactions","Legendary Actions","Mythic Actions","Lair Actions"],SMALL=/^(of|the|to|a|an|and|with|in|from|for|or|by|on|at|vs)$/;
const crV=c=>c.includes("/")?1/Number(c.split("/")[1]):Number(c),pbOf=c=>{const v=crV(c);return v<5?2:v<9?3:v<13?4:v<17?5:v<21?6:v<25?7:v<29?8:9},mod=s=>Math.floor((s-10)/2),sg=n=>(n<0?"−":"+")+Math.abs(n),sgn=s=>/[−–-]/.test(s||"")?-1:1;
/* how close two words are: 0 = nothing in common, 1 = the same */
function near(a,b){a=a.toLowerCase();b=b.toLowerCase();const n=a.length,m=b.length;if(!n||!m)return 0;let p=Array.from({length:m+1},(_,j)=>j);for(let i=1;i<=n;i++){const q=[i];for(let j=1;j<=m;j++)q[j]=Math.min(p[j]+1,q[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));p=q}return 1-p[m]/Math.max(n,m)}
let W=new Set(),EN=new Set();
function learn(L){if(W.size)return;const add=t=>String(t).replace(/’/g,"'").split(/[^A-Za-z']+/).forEach(w=>{if(w)W.add(w.toLowerCase().replace(/^'+|'+$/g,""))});
  L.forEach(m=>{add(m.n);add(m.t);["sk","res","imm","vul","gear","sen","lang","sp"].forEach(k=>add(m[k]||""));m.s.forEach(q=>q[1].forEach(([n,t])=>{if(n&&!/:$/.test(n))EN.add(n.replace(/\s*\(.*$/,""));add(n);add(t)}))});
  add("abilities ability adventurer aligned alignment armor castle dimension disease exhaustion magical material mythic nonmagical proficiency recharge rechargeable resistance saving sword vulnerability weapon wielding telepathy")}
/* digits a scan mixes up with letters */
const DG={l:"1",I:"1","|":"1","]":"1","[":"1","!":"1",i:"1",O:"0",o:"0",S:"5",B:"8"},dg=t=>{const s=String(t).replace(/^[.,'’‘]+/,"").replace(/\s/g,"").replace(/[lI|\][!iOoSB]/g,c=>DG[c]);return /^\d+$/.test(s)?Number(s):null};
const N="[\\dlI|\\]OoS]";
function nums(s){return s.replace(new RegExp("([+−–-])\\s?[.,'’]?("+N+"{1,2})(?![A-Za-z\\d])","g"),(x,a,b)=>dg(b)===null?x:a+dg(b))
  .replace(new RegExp("(^|[\\s(/])[.,'’]?("+N+"{1,3})(?=[ -]?(?:ft\\b|foot\\b|feet\\b|minutes?\\b|hours?\\b|miles?\\b|days?\\b|rounds?\\b))","g"),(x,a,b)=>dg(b)===null?x:a+dg(b))
  .replace(new RegExp("\\bDC\\s?[.,'’]?("+N+"{1,2})(?![A-Za-z\\d])","g"),(x,b)=>dg(b)===null?x:"DC "+dg(b)).replace(/(^|[\s(])[lI|](?=\/(Day|[248]\b))/g,"$11").replace(/(^|[\s(])[lI|](?=d\d)/g,"$11").replace(/(\dd)[\]lI|]0/g,"$110").replace(/(\dd)[\]lI|]2/g,"$112").replace(/(\d)[lI|](?=\d)/g,"$11")}
const has=w=>W.has(w.toLowerCase().replace(/’/g,"'"))||W.has(w.toLowerCase().replace(/['’]s?$/,""));
function word(w){if(has(w)||w.length<2)return w;const T=[];
  if(/^[l1|]/.test(w))T.push("I"+w.slice(1).replace(/^[l1|](?=[l1|])/,"l"));if(/^C/.test(w))T.push("G"+w.slice(1));if(/^f(?=h)/.test(w))T.push("T"+w.slice(1));if(/^U/.test(w))T.push("H"+w.slice(1));
  [["o","a"],["a","o"],["rn","m"],["m","rn"],["I","l"],["l","I"],["1","l"],["c","e"],["e","c"],["5","s"],["i","l"],["h","b"],["t","l"],["f","t"],["q","g"],["y","v"],["lv","M"]].forEach(([a,b])=>{for(let i=w.indexOf(a);i>=0;i=w.indexOf(a,i+1))T.push(w.slice(0,i)+b+w.slice(i+a.length))});
  if(w.split("o").length>2)T.push(w.replace(/o/g,"a"));return T.find(has)||w}
/* words of a scan: repaired one by one, and put back together when the scan cut them in pieces */
function words(s,st){let P=s.split(/(\s+)/);for(let i=0;i<P.length;i+=2){const g=P[i].replace(/[^A-Za-z]/g,"");if(!g||has(g))continue;for(let k=2;k<=3;k++){const J=[];for(let j=0;j<k&&i+2*j<P.length;j++)J.push(P[i+2*j]);if(J.length<k)break;const t=J.join(""),h=/^\W*([A-Za-z]+)\W*$/.exec(t);if(h&&h[1].length>5&&has(h[1])&&J.some(x=>!has(x.replace(/[^A-Za-z]/g,"")))){P.splice(i,2*k-1,t);st.w++;break}}}
  return P.join("").replace(/[A-Za-z|][A-Za-z'’|]*/g,w=>{const x=word(w);if(x!==w)st.w++;return x}).replace(/\b(Saving)(Throw)\b/g,"$1 $2")}
const DX="([+−–-])";
const hyph=(a,b)=>{const x=/([A-Za-z]+)-$/.exec(a),y=/^([A-Za-z'’]+)/.exec(b);if(!x||!y)return a+b;if(has(x[1]+y[1]))return a.slice(0,-1)+b;return has(x[1])&&has(y[1])||!W.size?a+b:a.slice(0,-1)+b};
const joinL=L=>L.reduce((a,b)=>!a?b:/[A-Za-z\d]-$/.test(a)?hyph(a,b):a+" "+b,"");
/* 2014 wording -> the wording the roll buttons understand */
const conv=(t,old)=>t.replace(/(Melee or Ranged|Melee|Ranged) (?:Weapon |Spell )?Attack: ?([+−-]\d+) to hit/g,"$1 Attack Roll: $2").replace(/\b(acid|bludgeoning|cold|fire|force|lightning|necrotic|piercing|poison|psychic|radiant|slashing|thunder) damage/g,x=>x[0].toUpperCase()+x.slice(1)).replace(/DC (\d+) (Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma) saving throw/g,old?"$2 Saving Throw: DC $1":"$&");
const title=s=>s.toLowerCase().replace(/[a-zà-ÿ'’]+/g,(w,i)=>i&&SMALL.test(w)?w:w[0].toUpperCase()+w.slice(1)).replace(/-([a-z])/g,(x,c)=>/^(ti|toa|kreen)/.test(s.slice(s.indexOf(x)+1))?x:"-"+c.toUpperCase());
const odd=s=>s.split(/\s+/).some(w=>/[a-z][A-Z]/.test(w.replace(/^(Mc|Mac|D'|O')/,""))||/[A-Z]{2,}[a-z]/.test(w)||/[^A-Za-z'’\-(),+\d]/.test(w)||w.length>3&&!/[aeiouyAEIOUY]/.test(w)||/[bcdfghjklmnpqrstvwxz]{5}/i.test(w));
const KEYS=[["sk","Skills",/^Ski[l1I]{1,2}s\b/i],["sv","Saving Throws",/^Saving ?Throws?\b(?!:)/i],["vul","Vulnerabilities",/^(?:Damage )?Vu[l1I]nerabi[l1I]it(?:y|ies)\b/i],["res","Resistances",/^(?:Damage )?Resistances?\b/i],["ci","Condition Immunities",/^Condition [l1I]m[mrn]+unit(?:y|ies)\b/i],["imm","Immunities",/^(?:Damage )?[l1I|]m[mrn]+un[il1]t(?:y|ies)\b/i],["gear","Gear",/^[GC]ear\b/],["sen","Senses",/^Senses?\b/i],["lang","Languages",/^Languages?\b/i],["cr","CR",/^(?:CR|Cha[l1I]{2}enge(?: Rating)?)\s*(?=[\dlI|½¼⅛])/],["pb","",/^Proficiency Bonus\b/i],["skip","",/^(?:Habitat|Treasure|Environment|Source)\b\s*:/i]];
function secOf(l,min,ocr){const t=l.replace(/[.:]$/,"").trim();if(!t||t.length>22||/[.,;]/.test(t))return -1;for(let i=0;i<SEC.length;i++)if(t.toLowerCase()===SEC[i].toLowerCase()&&(i>=min||!/[a-z]/.test(t)||t===SEC[i]))return i;if(!ocr)return -1;
  const w=t.split(/\s+/),up=/[a-z][A-Z]|[A-Z]{2}/.test(t),fit=(a,b)=>near(a.replace(/[^A-Za-z]/g,""),b);
  if(w.length===1){if(up||fit(t,"Actions")>.7){if(/^T/.test(t)&&t.length>4&&t.length<9&&min<=0&&fit(t,"Traits")>=.33)return 0;if(/^A/.test(t)&&t.length>5&&t.length<10&&min<=1&&fit(t,"Actions")>=.4)return 1;if(/^R/.test(t)&&t.length>6&&t.length<12&&min<=3&&fit(t,"Reactions")>=.33)return 3}}
  if(w.length===2&&up&&/^A/i.test(w[1])&&fit(w[1],"Actions")>=.4){if(/^B/.test(w[0])&&min<=2)return 2;if(/^L/.test(w[0])&&min<=4)return 4}return -1}
function typeLine(l,ocr){const q=l.replace(/[^A-Za-z(),]/g,"").replace(/cood$/i,"good"),S=SZ.join("|"),k=new RegExp("^("+S+")(?:or("+S+"))?(?:(swarmof)("+S+"))?("+TY.join("|")+")(s?)","i").exec(q);
  if(k&&l.length<110){const T=TY.find(x=>x.toLowerCase()===k[5].toLowerCase()),cap=x=>x[0].toUpperCase()+x.slice(1).toLowerCase(),tag=/\(([^)]*)\)/.exec(l),rest=q.slice(k[0].length).replace(/\([^)]*\)/,"").replace(/^[,.]+/,""),al=[...rest.matchAll(/unaligned|any(?=al|non|ev|go|la|ch)|non|lawful|neutral|chaotic|good|evil|alignment/gi)].map(x=>cap(x[0]));if(!/^,?/.test(rest)||rest.length>60||(!al.length&&rest.length>3&&!ocr))return null;
    const clean=/^[A-Z][a-z]+(?: or [A-Z][a-z]+)?(?: Swarm of [A-Z][a-z]+| swarm of [A-Z][a-z]+)? [A-Za-z]+(?: \([^)]*\))?, (?:[A-Z][a-z]+[ -]?)*(?:Unaligned|Neutral|Good|Evil|Alignment)$/.test(l)||/ or |%/.test(l.split(",").slice(1).join(","));
    return clean&&l.includes(T)?l:cap(k[1])+(k[2]?" or "+cap(k[2]):"")+(k[3]?" Swarm of "+cap(k[4]):"")+" "+T+(k[3]?"s":"")+(tag?" ("+tag[1].trim()+")":"")+", "+(al.length?al.join(" ").replace(/Any Non /,"Any Non-"):"Unaligned")}
  const f=new RegExp("^("+S+")(.*?)(unaligned|neutral|good|evil|alignment)$","i").exec(q);if(f&&ocr&&q.length<50){const mid=f[2].replace(/(lawful|chaotic|neutral|any)$/i,"").replace(/[^A-Za-z]/g,""),T=TY.map(x=>[near(x,mid),x]).sort((a,b)=>b[0]-a[0])[0];if(T[0]>.6){const pre=/(lawful|chaotic|neutral|any)$/i.exec(f[2]),c=x=>x[0].toUpperCase()+x.slice(1).toLowerCase();return c(f[1])+" "+T[1]+", "+(pre?c(pre[0])+" ":"")+c(f[3])}}return null}
/* the average printed before the dice proves the dice: 11 (2d5 + a) can only be 2d6 + 4 */
const DIE=[4,6,8,10,12,20],avg=(n,d,b)=>Math.max(1,Math.floor(n*(d+1)/2+b)),dice=(n,d,b)=>n+"d"+d+(b?(b<0?" − ":" + ")+Math.abs(b):"");
function solve(A,n,d,s,b,M,hm){const rb=s?b:0;if(A&&n&&DIE.includes(d)&&rb!==null&&avg(n,d,rb*(s?sgn(s):1))===A)return {ok:1,A,n,d,b:rb*(s?sgn(s):1)};let L=[];
  const B=s?[...new Set([rb===null?null:rb*sgn(s),hm,...M].filter(x=>x!=null&&(!s||x!==0)))]:[0];
  (n?[n,...(A?[n+10,n-10,n===1?11:0].filter(x=>x>0):[])]:Array.from({length:20},(_,i)=>i+1)).forEach((q,i)=>DIE.forEach(e=>B.forEach(x=>{const c=(n&&i?1.6:0)+(e===d?0:DIE.includes(d)?1.1:.5)+(s&&rb!==null&&x===rb*sgn(s)?0:x===hm?.4:.7),v=avg(q,e,x);if(A&&v===A)L.push([c,{A,n:q,d:e,b:x}]);else if(e===d&&n&&!i&&(rb!==null&&x===rb*(s?sgn(s):1)))L.push([A&&String(v).length===String(A).length?1.4:1.2,{A:v,n:q,d:e,b:x}])})));
  L.sort((a,b)=>a[0]-b[0]);if(!L.length)return null;return {...L[0][1],sure:!L[1]||L[1][0]-L[0][0]>.25}}
function text(m){const kv=(k,v)=>v?k+" "+v+"\n":"",A=m.ab.map((a,i)=>AB[i]+" "+a[0]+" "+sg(a[1])+" "+sg(a[2]));
  return m.n+"\n"+m.t+"\nAC "+m.ac+"\nInitiative "+m.init+"\nHP "+m.hp+"\nSpeed "+m.sp+"\n"+A.slice(0,3).join("  ")+"\n"+A.slice(3).join("  ")+"\n"+kv("Skills",m.sk)+kv("Vulnerabilities",m.vul)+kv("Resistances",m.res)+kv("Immunities",m.imm)+kv("Gear",m.gear)+kv("Senses",m.sen)+kv("Languages",m.lang)+"CR "+m.crt+"\n"
    +m.s.map(([s,L])=>"\n"+s+"\n"+L.map(([n,t])=>(n?n+(/[:.]$/.test(n)?" ":". "):"")+t).join("\n")+"\n").join("")}
const isAC=x=>/^(?:AC|Armor C[l1I]ass)\s*:?\s*['.]?[\dlI|]/.test(x),isHP=x=>/^(?:HP|Hit Points)\s*:?\s*['’.(]?[\dlI|]/.test(x);
/* some web pages (aidedd.org) lose their line breaks when copied: "Medium Elemental, NeutralInitiative +3 (13)AC 16", "Str10+0+0Dex16+3+5". Initiative can also come before AC. */
const glue=s=>s.replace(new RegExp("^([A-Z][^\\n]*?[a-z)])(?=(?:"+SZ.join("|")+")(?: or [A-Z][a-z]+)? (?:[Ss]warm of [A-Z][a-z]+ )?(?:"+TY.join("|")+")s?\\b[^,\\n]{0,40},)","gm"),"$1\n")
  .replace(/([a-z)])(?=Initiative\s*[+−–-]?\d)/g,"$1\n").replace(/([a-z\d)])(?=(?:AC|Armor Class)\s?\d)/g,"$1\n").replace(/^Initiative[ ]*\n+(?=[+−–-]\d)/gm,"Initiative ").replace(/^(Initiative [^\n]*)\n+((?:AC|Armor Class)\s?\d[^\n]*)$/gm,"$2\n$1")
  .replace(/^(?:MOD\s?SAVE ?)+$/gm,"MOD SAVE").replace(/(Str|Dex|Con|Int|Wis|Cha) ?(\d{1,2})([+−–-]\d{1,2})([+−–-]\d{1,2})/gi," $1 $2 $3 $4 ").replace(/\b(XP \d{1,3})\s(?=\d{3}\b)/g,"$1,").replace(/(\(\d{1,3})\s(?=\d{3} XP\b)/g,"$1,");
/* a whole book or a page with several creatures: one text for each. The table of contents, if there is one, gives the right spelling of the names. */
function split(raw){const L=glue(String(raw||"").replace(/\r\n?/g,"\n")).split("\n").map(x=>x.trim()),ocr=true,P=[],toc=[];
  L.forEach((x,i)=>{const q=/^([A-Z][A-Za-z'’ ()-]{2,40}?)\s*[.…]{3,}[\s.…]*\d{1,3}\s*$/.exec(x);if(q)toc.push(q[1].trim());if(isAC(x)){let n=0,h=false;for(let j=i+1;j<L.length&&n<8&&!h;j++)if(L[j]){n++;h=isHP(L[j])}if(h)P.push(i)}});
  const A=P.map((a,k)=>{let t=a,n=0;for(let j=a-1;j>(k?P[k-1]+8:-1)&&n<9;j--)if(L[j]){n++;if(typeLine(L[j],ocr)){t=j;break}}if(t<a){let n2=0;for(let j=t-1;j>=0&&j>(k?P[k-1]+8:-1);j--)if(L[j]){t=j;if(++n2>=1)break}}return t});
  return {toc:[...new Set(toc)],parts:A.map((a,k)=>L.slice(a,k+1<A.length?A[k+1]:Math.min(L.length,a+400)).join("\n"))}}
function all(raw,names){const Q=split(raw),T=[...new Set([...(names||[]),...Q.toc])],R=Q.parts.map(p=>{try{return read(p,{bulk:1,names:T})}catch(e){return {err:String(e)}}});return R}
function read(raw,opt){opt=opt||{};
  let s=String(raw||"").replace(/\r\n?/g,"\n").replace(/\u00ad\n?/g,"").replace(/[\u00a0\u2007\u2009\u202f\t]/g," ").replace(/ﬁ/g,"fi").replace(/ﬂ/g,"fl").replace(/ﬀ/g,"ff").replace(/ﬃ/g,"ffi").replace(/[\u2010\u2011]/g,"-").replace(/[\u200b\ufeff]/g,"").replace(/^[ >#]*(?:[◆•●▪]\s*)?/gm,"").replace(/\*\*|__/g,"").replace(/(^|\s)[*_]+(?=\S)|(\S)[*_]+(?=\s|$)/gm,"$1$2").replace(/([A-Za-z])'(?=[a-z])/g,"$1’").replace(/([a-z]s)'(?=\s)/g,"$1’").replace(/ {2,}/g," ");
  s=glue(s);
  if(s.trim().length<40)return {err:"Paste the whole stat block: name, AC, HP, scores and actions."};if(s.length>60000)return {err:"This text is too long. Paste one creature at a time."};
  const ocr=/(^|\s)[l1|]nitiative|[+−-]\s?[.']?[lI|](?![A-Za-z])|(^|\s)l[fnts]\s|[l1|]mmunit|SavingThrow|\bC(?:rappled|argantuan)|\bd\]|\bl\d\b|\b[lI]d\d/m.test(s),old=/^(?:Armor Class|Challenge)\b|\d to hit\b/m.test(s),st={w:0},fix=[],chk=[],out=[];
  if(ocr)s=nums(s);
  // a text copied without its line breaks
  if(s.split("\n").filter(x=>x.trim()).length<9)s=s.replace(/\s+(?=(?:Armor Class|AC) \d)/,"\n").replace(new RegExp("^(.*?)\\s+(?=(?:"+SZ.join("|")+")(?: or \\w+)? (?:[Ss]warm of \\w+ )?(?:"+TY.join("|")+")s?\\b[^,\\n]{0,40},)","i"),"$1\n").replace(/\s+(?=(?:Skills|Saving Throws|Damage Resistances|Damage Immunities|Condition Immunities|Damage Vulnerabilities|Resistances|Vulnerabilities|Immunities|Gear|Senses|Languages) [A-Z+\d]|(?:CR|Challenge) [\d]|STR\b|Str \d)/g,"\n").replace(/\)\s+(?=(?:Traits|Actions) [A-Z])/,")\n").replace(/([.!?])\s+(?=(?:Actions|Bonus Actions|Reactions|Legendary Actions) [A-Z])/g,"$1\n").replace(/^(Traits|Actions|Bonus Actions|Reactions|Legendary Actions) (?=[A-Z])/gm,"$1\n")
    .replace(/([.!?”:])\s+(?=((?:[A-Z][\w’'-]+)(?: (?:[A-Z][\w’'-]+|of|the|to|and|in))*)(?: \([^)]*\))?\. (?:[A-Z]))/g,(x,a,nm)=>EN.has(nm)||/^\S+ \S+/.test(nm)?a+"\n":x).replace(/\s+(?=(?:At Will|\d\/Day(?: Each)?):)/g,"\n");
  s=s.replace(/^((?:AC|Armor Class)\b.*?)\s+(?=[l1I|]nitiative\b)/gm,"$1\n").replace(/(\d\S*|\))[ ]+(?=(?:HP ?['(]?\d|Hit Points \d|Speed \d))/g,"$1\n");
  let L=s.split("\n").map(x=>x.trim());
  const acs=[];L.forEach((x,i)=>{if(isAC(x)&&L.slice(i+1,i+12).some(isHP))acs.push(i)});
  const ac=acs[0];if(ac==null)return {err:L.some(x=>/^(CA|Classe d’armure)\b/i.test(x))?"Only stat blocks in English can be read.":"No “AC” and “HP” lines found. Paste the whole stat block, from its name to its last action."};
  const tl=(a,b)=>{for(let i=a;i>=b;i--)if(L[i]&&typeLine(L[i],ocr))return i;return -1};let ti=tl(ac-1,Math.max(0,ac-14));
  if(acs[1]){let e=tl(acs[1]-1,Math.max(ac+3,acs[1]-14));if(e<0)e=acs[1];for(let k=e-1;k>ac+8&&k>e-4;k--)if(L[k]){if(!/[.!?:,]$/.test(L[k]))e=k;break}L=L.slice(0,e);chk.push({m:"There is more than one creature in this text. Only the first one is read."})}
  const hi=L.findIndex((x,i)=>i>ac&&isHP(x)),si=L.findIndex((x,i)=>i>ac&&/^[Ss5]peed\b/.test(x)),ii=L.findIndex((x,i)=>i>ac&&i<ac+12&&/^[l1I|]nitiative\b/i.test(x));
  let h0=Math.max(ac,hi,si,ii)+1;if(si>=0)while(L[h0]&&/^(Fly|Swim|Climb|Burrow|\(hover|hover|ft)/i.test(L[h0]))L[si]+=" "+L[h0++];
  if(ti<0)for(let i=ac+1;i<Math.min(L.length,ac+16)&&ti<0;i++)if(L[i]&&typeLine(L[i],ocr))ti=i;
  // head lines (Skills ... CR), each with the lines that continue it
  const V={},key=x=>KEYS.find(k=>k[2].test(x));let b0=-1,ab=[],cur=null,end=L.length;for(let i=h0;i<L.length;i++){const x=L[i];if(!x)continue;if(i===ti)continue;const k=key(x);if(k&&(V.cr==null||["sk","sv","vul","res","ci","imm","gear","sen","lang","pb","skip"].includes(k[0])&&i<b0+3)){cur=k[0];V[cur]=(V[cur]?V[cur]+" ":"")+x.replace(k[2],"").replace(/^[\s:]+/,"");if(cur==="cr")b0=i+1;continue}
    if(V.cr!=null)break;const z=secOf(x,0,ocr);if(z>=0&&(cur||ab.length>5)&&(z||/^t/i.test(x))){b0=i;break}if(cur)V[cur]=/[A-Za-z]-$/.test(V[cur])?hyph(V[cur],x):V[cur]+" "+x;else ab.push(x)}
  if(b0<0)b0=end;
  const m={n:"",t:"",ac:"",init:"",hp:"",sp:""};
  // name and type
  let nm="";const nameOk=x=>x&&/[A-Za-z]{2}/.test(x)&&x.length<60&&!/[.!?;]$/.test(x)&&!/^(?:Habitat|Treasure|Source)\b/.test(x);for(let i=(ti>=0&&ti<ac?ti:ac)-1;i>=0;i--){if(!L[i])continue;if(nameOk(L[i]))nm=L[i];break}
  if(!nm){const j=ab.findIndex(x=>/^[A-Za-z][A-Za-z'’ -]{3,40}$/.test(x)&&!/^(MOD|SAVE|MOD SAVE|STR|DEX|CON|INT|WIS|CHA)\b/i.test(x)&&!/^[A-Z][A-Za-z]{2}$/.test(x));if(j>=0)nm=ab.splice(j,1)[0]}
  nm=nm.replace(/\|/g,"/").replace(/\s*\(\s*CR.*$/i,"").replace(/[:,]+$/,"").trim();const o0=odd(nm);if(nm&&(!/[a-z]/.test(nm)||o0))nm=title(nm);
  m.t=ti>=0?typeLine(L[ti],ocr):"";if(!m.t){m.t="Medium Monstrosity, Unaligned";chk.push({m:"The line with the size and the type wasn't found. Correct it.",at:m.t})}else if(ocr&&/\(/.test(m.t))m.t=words(m.t,st);
  const size=m.t.split(" ")[0];
  m.ac=String(dg((/[\dlI|OS]{1,2}/.exec(L[ac].replace(/^(?:AC|Armor C[l1I]ass)\s*:?\s*['.]?/,""))||["10"])[0])||10);
  // scores
  const T=ab.join(" ").replace(/\b(MOD|SAVE|SAV)\b/gi," ").replace(/[|](?=\s)/g," ").replace(/([+−–-])\s+(?=\d)/g,"$1").replace(/\(\s*([+−–-]?\d+)\s*\)/g," $1 ").split(/\s+/).filter(Boolean),sc=[],Mo=[],Sv=[],left=[];let a=-1;
  const lab=(t,q)=>{const u=t.replace(/[^A-Za-z|]/g,"");if(u.length<2||u.length>12||!/^[A-Za-z|1]+[.:]?$/.test(t))return -1;const e=AB.findIndex((k,i)=>u.toLowerCase()===k.toLowerCase()||u.toLowerCase()===["strength","dexterity","constitution","intelligence","wisdom","charisma"][i]);if(e>=0)return e;if(!ocr||u.length>5)return -1;const c=u[0].toUpperCase();return c==="S"?0:c==="D"?1:c==="W"?4:c==="C"?(/^co/i.test(u)?2:5):/^[Il|L]/.test(u)?3:-1};
  const six=[];T.forEach((t,i)=>{const e=lab(t);if(e>=0)six.push([i,e])});const row=six.length>=6&&six.slice(0,6).every((x,j)=>x[1]===j&&x[0]===six[0][0]+j);
  if(row){const R=T.slice(six[5][0]+1).map(x=>x.replace(/[^\d+−–-]/g,"")).filter(Boolean),sgd=x=>/^[+−–-]/.test(x),val=x=>sgn(x)*Number(x.replace(/\D/g,""));if(R.slice(0,12).filter(sgd).length>=6)for(let j=0,q=0;j<R.length&&q<6;j++){if(!sgd(R[j]))sc[q]=Number(R[j]);else if(sc[q]!=null)Mo[q++]=val(R[j])}else R.slice(0,6).forEach((x,j)=>sc[j]=Number(x));const g=R.filter(sgd);if(R.filter(x=>!sgd(x)).length===6&&g.length===12&&!sgd(R[5])){g.slice(0,6).forEach((x,j)=>Mo[j]=val(x));g.slice(6).forEach((x,j)=>Sv[j]=val(x))}}
  else T.forEach(t=>{const e=lab(t);if(e>=0&&!(e===3&&a>=0&&sc[a]==null&&t.length<2)){a=e;return}const q=/^([+−–-])[.,'’]?([\dlI|OoS]{1,2})[.,]?$/.exec(t);if(q&&dg(q[2])!==null){const v=sgn(q[1])*dg(q[2]);if(a>=0&&sc[a]!=null&&Mo[a]==null)Mo[a]=v;else if(a>=0&&Mo[a]!=null&&Sv[a]==null)Sv[a]=v;else left.push(v);return}const v=dg(t.replace(/[.,]$/,""));if(v!==null&&a>=0&&sc[a]==null&&v>0&&v<=30)sc[a]=v});
  // CR and Proficiency Bonus
  let crS=(V.cr||"").replace("½","1/2").replace("¼","1/4").replace("⅛","1/8"),ck=/^\s*([\dlI|]{1,2}(?:\s?\/\s?\d)?)/.exec(crS),cr=ck?ck[1].replace(/\s/g,"").replace(/[lI|]/g,"1"):"",xk=/(?:XP\s*([\d,.]+))|([\d,.]+)\s*XP/.exec(crS),xp=xk?Number((xk[1]||xk[2]).replace(/\D/g,"")):null,pk=/PB\s*\+?\s*(\d)/.exec(crS)||/\+?(\d)/.exec(V.pb||"");
  if(!(cr in XP)){const c=Object.keys(XP).find(k=>XP[k]===xp);if(c)fix.push("CR "+c+" (from its "+xp.toLocaleString("en-US")+" XP)");else chk.push({m:"The Challenge Rating wasn't found.",at:"CR 1"});cr=c||"1"}
  else if(xp!=null&&xp!==XP[cr]&&cr!=="0"){const c=Object.keys(XP).find(k=>XP[k]===xp);if(c&&(!pk||pbOf(c)===Number(pk[1]))&&(!pk||pbOf(cr)!==Number(pk[1]))){fix.push("CR "+cr+" → "+c);cr=c}else chk.push({m:"CR "+cr+" gives "+XP[cr].toLocaleString("en-US")+" XP, the text says "+xp.toLocaleString("en-US")+".",at:"CR "+cr})}
  if(xp==null)xp=XP[cr];const pb=pk&&(!ocr||Math.abs(Number(pk[1])-pbOf(cr))<1)?Number(pk[1]):pbOf(cr),lair=/or ([\d,]+) in [l1I]air/i.exec(crS);
  m.cr=cr;m.xp=xp;m.crt=cr+" (XP "+xp.toLocaleString("en-US")+(lair?", or "+lair[1]+" in lair":"")+"; PB +"+pb+")";
  // scores: score, modifier and save prove each other
  const Mfree=left.slice();const sv14=[];(V.sv||"").split(",").forEach(x=>{const q=/([A-Za-z]{3})[a-z]*\s*([+−-]?)\s*(\d+)/.exec(x);if(q){const i=AB.findIndex(k=>k.toLowerCase()===q[1].toLowerCase());if(i>=0)sv14[i]=sgn(q[2])*Number(q[3])}});
  m.ab=AB.map((k,i)=>{let S=sc[i],M=Mo[i];if(S==null&&M==null){chk.push({m:k+" wasn't found: 10 for now.",at:k+" 10 +0 +0"});return [10,0,0]}
    if(S==null){S=10+2*M;chk.push({m:k+": the score couldn't be read. "+sg(M)+" means "+S+" or "+(S+1)+".",at:k+" "+S})}
    else if(M!=null&&mod(S)!==M){const c=[10+2*M,11+2*M].filter(x=>x>0&&x<=30),q=c.find(x=>{const p=String(x),r=String(S);return p.length===r.length&&[...p].filter((d,j)=>d!==r[j]).length===1&&/56|65|38|83|17|71|08|80|69|96/.test([...p].map((d,j)=>d!==r[j]?d+r[j]:"").join(""))});
      if(ocr&&Sv[i]!=null&&(Sv[i]===M||Sv[i]===M+pb)&&c.length){const n=q||c[0];chk.push({m:k+": "+S+" doesn't go with "+sg(M)+". It must be "+c.join(" or ")+".",at:k+" "+n});S=n}else{chk.push({m:k+" "+S+" gives "+sg(mod(S))+", the text says "+sg(M)+".",at:k+" "+S});}}
    return [S,mod(S),null]});
  m.ab.forEach((x,i)=>{if(sv14[i]!=null)x[2]=sv14[i];else if(Sv[i]!=null)x[2]=Sv[i];else if(x[2]==null&&Mo[i]==null){const j=Mfree.indexOf(x[1]);if(j>=0)Mfree.splice(j,1)}});
  {const g=[];m.ab.forEach((x,i)=>{if(x[2]!=null)return;const j=Mfree.findIndex(v=>v===x[1]+pb||v===x[1]);if(j>=0){x[2]=Mfree.splice(j,1)[0];if(x[2]!==x[1])g.push(AB[i]+" "+sg(x[2]))}else x[2]=x[1]});if(g.length)chk.push({m:"The scan mixed up the columns. Check these saving throws: "+g.join(", ")+".",at:g[0].slice(0,3)+" "});
   m.ab.forEach((x,i)=>{if(x[2]!==x[1]&&x[2]!==x[1]+pb&&sv14[i]==null)chk.push({m:AB[i]+": a save of "+sg(x[2])+" is unusual. "+sg(x[1])+" or "+sg(x[1]+pb)+" is expected.",at:AB[i]+" "+x[0]})})}
  const M=m.ab.map(x=>x[1]);
  // initiative
  {const q=ii>=0?/([+−–-])\s*['’.]?(\d+)(?:\s*\(\s*['’.]?([\dlI]+)\)?)?/.exec(L[ii]):null;let v=q?sgn(q[1])*Number(q[2]):M[1],p=q&&q[3]?dg(q[3]):null;if(ocr&&p!=null&&p!==10+v){const P=[0,1,2].map(k=>M[1]+k*pb);if(P.includes(v))p=null;else if(P.includes(p-10)){fix.push("Initiative "+sg(v)+" → "+sg(p-10));v=p-10;p=null}else chk.push({m:"Initiative "+sg(v)+" ("+p+"): the second number should be "+(10+v)+".",at:"Initiative "+sg(v),keep:p})}m.init=sg(v)+" ("+(p!=null&&p!==10+v?p:10+v)+")"}
  // hit points: the size gives the die, Constitution the bonus
  {const h=L[hi].replace(/^(?:HP|Hit Points)\s*:?\s*['’.]?/,"")+(/\(/.test(L[hi])&&!/\)/.test(L[hi])?" "+(L[hi+1]||""):""),q=new RegExp("^("+N+"{1,3})(?:\\s?\\(\\s*("+N+"{0,3})\\s?d\\s?("+N+"{1,2})(?:\\s*"+DX+"\\s*([^)\\s]{1,3}))?)?").exec(h);
    if(!q)chk.push({m:"The Hit Points couldn't be read.",at:"HP 1"}),m.hp="1";else{const A=dg(q[1]),n=q[2]?dg(q[2]):null,d=q[3]?dg(q[3]):null,b=q[4]?dg(q[5]):0;
      if(d===null)m.hp=String(A);else if(n&&DIE.includes(d)&&b!==null&&avg(n,d,b*sgn(q[4]))===A)m.hp=A+" ("+dice(n,d,b*sgn(q[4]))+")";
      else{const e=HD[size]||8,C=M[2];let B=null;for(let k=1;k<=80;k++){const v=avg(k,e,k*C),x=(v===A?2:0)+(k===n?1:0)+(b!==null&&Math.abs(k*C)===b?1:0);if(!B||x>B.x)B={x,k,v}}
        const w=q[0]+(q[0].includes("(")?")":"");if(B.x>=2){m.hp=B.v+" ("+dice(B.k,e,B.k*C)+")";(B.x>2?fix:chk).push(B.x>2?"HP "+w+" → "+m.hp:{m:"HP was “"+w+"”. With its size and Constitution it should be "+m.hp+".",at:"HP "+m.hp})}else{m.hp=(A||1)+(n&&DIE.includes(d)?" ("+dice(n,d,(b||0)*sgn(q[4]))+")":"");chk.push({m:"HP “"+w+"”: the average and the dice don't match.",at:"HP "+m.hp})}}}}
  m.sp=(si>=0?L[si].replace(/^\S+\s*:?\s*/,""):"30 ft.").replace(/\bft(?![.\w])/g,"ft.").replace(/\(hove[^\s,)]*\)?/,"(hover)").replace(/([a-z.])\s*,\s*/g,"$1, ").replace(/, (fly|swim|climb|burrow)/g,(x,w)=>", "+w[0].toUpperCase()+w.slice(1)).trim();
  if(!/^\d+ ?(ft|feet)/.test(m.sp))chk.push({m:"Check the Speed.",at:"Speed "+m.sp});
  // the other lines of the head
  const cl=t=>{t=t.replace(/\s+/g," ").trim();if(ocr)t=words(t,st);return t.replace(/\s+([,;])/g,"$1")};
  if(V.sk)m.sk=cl(V.sk).split(/,\s*|(?<=\d)\s+(?=[A-Z])/).filter(Boolean).map(x=>{const q=/^(.*?)\s*([+−–-])\s*(\d+)(.*)$/.exec(x.trim());if(!q)return x.trim();let k=Object.keys(SK).map(y=>[near(y,q[1]),y]).sort((a,b)=>b[0]-a[0])[0];const n=k[0]>.6?k[1]:q[1],v=sgn(q[2])*Number(q[3]),i=SK[n];if(ocr&&i!=null&&![M[i]+pb,M[i]+2*pb,M[i]].includes(v))chk.push({m:n+" "+sg(v)+" is unusual: "+sg(M[i]+pb)+" or "+sg(M[i]+2*pb)+" is expected.",at:n+" "+sg(v)});return n+" "+sg(v)+q[4]}).join(", ");
  const up=t=>t.replace(/(^|[,;]\s*)([a-z])/g,(x,p,c)=>p+c.toUpperCase());
  ["vul","res"].forEach(k=>{if(V[k])m[k]=up(cl(V[k]))});if(V.imm||V.ci)m.imm=[V.imm,V.ci].filter(Boolean).map(x=>up(cl(x))).join("; ");if(V.gear)m.gear=cl(V.gear);
  {let t=V.sen?up(cl(V.sen)):"";const q=/Pass[il1]ve Percept[il1]on\s*[.'’]?(\d+)/i.exec(t),pv=/Perception ([+−]\d+)/.exec(m.sk||""),pe=10+(pv?sgn(pv[1])*Number(pv[1].slice(1)):M[4]);t=t.replace(/[;,]?\s*Pass[il1]ve Percept[il1]on.*$/i,"").replace(/[;,]\s*$/,"").replace(/\bft(?![.\w])/g,"ft.").trim();if(q&&Number(q[1])!==pe)chk.push({m:"Passive Perception "+q[1]+": "+pe+" is expected"+(pv?" with Perception "+pv[1]:"")+".",at:"Passive Perception "+q[1],to:"Passive Perception "+pe});m.sen=(t?t+"; ":"")+"Passive Perception "+(q?q[1]:pe)}
  m.lang=V.lang?cl(V.lang).replace(/^[-—–]$/,"—"):"—";
  // traits and actions
  const S=[];let sec=0,E=null,spell=false,pre="",blank=false;const sect=k=>{let x=S.find(y=>y[0]===SEC[k]);if(!x)S.push(x=[SEC[k],[]]);return x[1]},push=(n,t)=>{E={n,L:t?[t]:[]};sect(sec).push(E)};
  const W3=x=>x.match(/[A-Za-z’']{3,}/g)||[],body=L.slice(b0),AW=body.flatMap(W3),known=AW.filter(x=>has(word(x))).length/(AW.length||1);
  const junk=x=>{if(/^[+−–-]?\d{1,3}$/.test(x))return true;if(!ocr)return !/[A-Za-z]/.test(x);const w=W3(x),g=x.replace(/[^A-Za-z]/g,"");if(g.length/x.replace(/\s/g,"").length<.45&&!/\d+d\d|\d+\/Day|ft|DC/.test(x))return true;if(x.length<=4&&!/[.;,:)]$/.test(x)&&!has(g))return true;if(!/[a-z]/.test(x)&&x.length>11)return true;return known>.6&&w.length>1&&w.filter(y=>has(word(y))).length/w.length<.4&&!/^[A-Z][^.]{2,40}\.\s*[A-Zf]/.test(x)};
  const ENT=/^([A-Z][^.:!?]{0,58}?(?:\s?\([^)]{1,60}\))?)\.\s*(?=["“‘(A-Z]|fh|l[fnt]\b|$)/;
  let stop=false,gap=0,skip=false;const RULE=/\b(?:target|damage|DC \d|saving throw|Hit Points?|condition|attack rolls?|Advantage|Disadvantage|Attack|Speed|Failure|Success|Hit:|Emanation|Cone|spell|space|within \d+ feet|turn|Round|action|Reaction)\b/;
  body.forEach(x=>{if(!x){blank=true;gap++;return}const far=gap>1;gap=0;if(stop){out.push(x);return}if(/^(?:(?:View More )?Related Content|Previous|Next)$/i.test(x)){stop=true;out.push(x);return}if(/^(?:Hab[il1]tau?t?\s*[:;]|.{0,60}Treasure\s*[:;])/i.test(x)){stop=true;for(let k=0;k<3&&E&&E.L.length;k++){const z=E.L[E.L.length-1];if(E.L.length>1&&/[.!?)]$/.test(E.L[E.L.length-2])&&!/[.]$/.test(z)&&!RULE.test(z)){out.push(E.L.pop())}else break}out.push(x);return}if(ocr)x=x.replace(/^[l1|](?=[lmn][a-z])/,"I");const z=secOf(x,S.length||E?sec:0,ocr);if(z>=0){sec=z;sect(z);E=null;skip=false;spell=false;pre="";blank=false;return}
    if(junk(x)){out.push(x);return}
    const sp=/^((?:At Will|\d+\/Day(?: Each)?|\d+\/Rest(?: Each)?|Cantrips? \([^)]*\)|\d(?:st|nd|rd|th)[ -][Ll]evel[^:]{0,30}))\s*:\s*(.*)$/i.exec(x);
    if(sp&&E){push(sp[1].replace(/^at will/i,"At Will").replace(/\/day/i,"/Day")+":",sp[2]);spell=true;pre=x;blank=false;return}
    const rl=!ocr&&E&&/^(\d(?:–\d)?)\. +(.*)$/.exec(x);if(rl){push(rl[1],rl[2]);pre=x;blank=false;return}
    const q=ENT.exec(x),done=!pre||/[.!?:)”"]$/.test(pre)||spell||blank&&!ocr;
    if(q&&done){const w=q[1].replace(/\(.*$/,"").trim().split(/\s+/);if(w.length<9&&w.every((y,i)=>SMALL.test(y)&&i||/^["“(]?[A-Z\d+]/.test(y))&&!/^(Hit|Failure|Success|Trigger|Response|DC|Melee|Ranged)$/.test(q[1])){push(q[1],x.slice(q[0].length));skip=false;spell=false;pre=x;blank=false;return}}
    if(ocr&&far&&E&&/[.!?)]$/.test(pre)&&!RULE.test(x)){out.push(x);skip=true;return}if(skip&&!RULE.test(x)){out.push(x);return}skip=false;
    if(!E){if(!S.length&&sec===0&&!/[a-z]{3}/.test(x)){out.push(x);return}push("",x)}else E.L.push(x);pre=x;blank=false});
  m.s=S.filter(x=>x[1].length).map(([k,Q])=>[k,Q.map(e=>{let n=e.n.trim(),t=joinL(e.L).replace(/\s+/g," ").trim();
    if(ocr){t=words(t,st);const c=/^(.*?)(\s*\(.*\))?$/.exec(n);if(n&&!/:$/.test(n)){let b=words(c[1],st);if(!EN.has(b)){const y=[...EN].map(v=>[near(v,b),v]).sort((p,r)=>r[0]-p[0])[0];if(y&&y[0]>.84&&y[0]<1&&b.split(" ").some(w=>!has(w))){st.w++;b=y[1]}}n=b+(c[2]?words(c[2],st):"")}}
    n=n.replace(/\(\s*Recharge(?: after)?\s*(\d)\s*[-–−]\s*(\d)\s*\)/i,(x,a,b)=>{let A=Number(a);if(A>=6||A===Number(b))A=5;return "(Recharge "+A+"–6)"}).replace(/\(\s*Recharge\s*5\s*\)/i,ocr?"(Recharge 6)":"(Recharge 5)");
    t=conv(t,old).replace(/\bUit:/g,"Hit:").replace(/\b(Hit|Failure|Success|Trigger|Response) :/g,"$1:").replace(/(Attack Roll|Saving Throw)\s*[:;.]\s*/g,"$1: ");
    const hit=/Attack Roll: ([+−–-])\s?(\d+)/.exec(t),hm=hit?sgn(hit[1])*Number(hit[2])-pb:null,wh=n?n.replace(/\s*\(.*$/,"")+": ":"";
    t=t.replace(new RegExp("(^|[\\s:])("+N+"(?: ?"+N+"){0,2}) ?\\(\\s*("+N+"{0,2})\\s?d\\s?("+N+"{1,2})(?:\\s*"+DX+"\\s*([^)\\s]{1,3}))?\\s*\\)","g"),(x,p,A,n1,d,s1,b)=>{const r=solve(dg(A),n1?dg(n1):null,dg(d),s1,s1?dg(b):0,M,hm);if(!r){chk.push({m:wh+"“"+x.trim()+"” couldn't be understood.",at:x.trim()});return x}const y=r.A+" ("+dice(r.n,r.d,r.b)+")";if(!r.ok){if(r.sure&&ocr)fix.push(wh+x.trim()+" → "+y);else chk.push({m:wh+"“"+x.trim()+"”: the average and the dice don't match. "+y+" is the closest.",at:y})}return p+y});
    if(hit){const v=sgn(hit[1])*Number(hit[2]);if(!M.includes(v-pb)){const c=[...new Set(M.map(y=>y+pb))].sort((y,z)=>Math.abs(y-v)-Math.abs(z-v))[0];chk.push({m:wh+sg(v)+" to hit doesn't fit its scores.",at:"Attack Roll: "+sg(v),to:"Attack Roll: "+sg(c)})}t=t.replace(hit[0],"Attack Roll: "+sg(v))}
    const dc=/Saving Throw: DC (\d+)/.exec(t);if(dc&&!M.includes(Number(dc[1])-8-pb)&&ocr)chk.push({m:wh+"DC "+dc[1]+" is unusual. With its scores it would be "+[...new Set(M.map(y=>y+8+pb))].filter(y=>y>9).sort((y,z)=>Math.abs(y-dc[1])-Math.abs(z-dc[1])).slice(0,2).join(" or ")+".",at:"DC "+dc[1]});
    return [n,t]})]).filter(x=>x[1].length);
  if(!m.s.some(x=>x[0]!=="Traits"))chk.push({m:"No action was found. Each one needs a line that starts with its name and a full stop, like “Bite. Melee Attack Roll: +5…”, under a line with only “Actions”."});
  // name: the rules text says what the creature is
  {const C={},all=m.s.flatMap(x=>x[1].map(e=>e[1])).join(" ");for(const q of all.matchAll(/\bthe ((?:[a-z][a-z’-]+ ){1,2}?)(?:makes?|casts?|takes|moves|teleports|regains|can|has|uses|dies|exhales|fails|doesn)\b/gi)){const w=q[1].trim().toLowerCase();if(!/^(target|creature|spell|same|first|target.*|creature.*|attack.*|effect|next|area|object|ground)$/.test(w))C[w]=(C[w]||0)+1}const w=Object.keys(C).sort((x,y)=>C[y]-C[x])[0],tw=w&&title(w),low=nm.toLowerCase();
    const NL=opt.names||[];let hitN=null;if(NL.length&&(ocr||!nm)){const c=NL.map(x=>{const xl=x.toLowerCase();return [near(nm,x)+(w&&(xl===w?.75:xl.split(/[ -]/).includes(w)||xl.includes(w)?.55:0)),x]}).sort((x,y)=>y[0]-x[0]);if(c[0]&&(c[0][0]>=.9||c[0][0]>=.72&&c[0][0]-(c[1]?c[1][0]:0)>.08))hitN=c[0]}
    if(hitN){if(nm!==hitN[1]&&hitN[0]<1.1&&near(nm,hitN[1])<.75)chk.unshift({m:"The name reads “"+nm+"”. Taken for “"+hitN[1]+"”.",at:hitN[1]});nm=hitN[1]}
    else if(!nm){nm=tw||"New monster";chk.unshift({m:"The name wasn't found. Correct the first line.",at:nm})}
    else if(ocr&&w&&!low.includes(w)&&(o0||!nm.split(/\s+/).every(has))){chk.unshift({m:"The name reads “"+nm+"”, and its text says “the "+w+"”. Correct the first line.",at:nm,to:near(tw,nm.split(" ").length>tw.split(" ").length?nm.split(" ").slice(-tw.split(" ").length).join(" "):nm)>.3&&nm.split(" ").length>tw.split(" ").length?(nm.split(" ").slice(0,-tw.split(" ").length).every(has)?nm.split(" ").slice(0,-tw.split(" ").length).join(" ")+" "+tw:undefined):tw})}
    else if(o0&&ocr)chk.unshift({m:"Check the name: “"+nm+"”.",at:nm})}
  m.n=nm.slice(0,60);
  if(ocr){const q=[...(m.sp+", "+m.sen).matchAll(/(?:[A-Z][a-z]+ )?50 ft\./g)].map(x=>x[0]);if(q.length)chk.push({m:"A scan often turns 6 into 5. Compare with your book: "+q.join(", ")+".",at:q[0]})}
  if(st.w)fix.push(st.w+" word"+(st.w>1?"s":"")+" repaired");
  const R={n:m.n,t:m.t,ac:m.ac,init:m.init,hp:m.hp,sp:m.sp,ab:m.ab,cr:m.cr,xp:m.xp,crt:m.crt,sen:m.sen,lang:m.lang};["sk","res","imm","vul","gear"].forEach(k=>{if(m[k])R[k]=m[k]});R.s=m.s;return {m:R,fix,chk,out,ocr}}
window.SBP={learn,read,text,split,all};
})();
