"use strict";
const APP_VERSION="1.15.0";
const PV=/[?&]view=players/.test(location.search); // the second window, for the players
const $=id=>document.getElementById(id);
const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const num=v=>{const n=parseFloat(String(v).replace("−","-"));return isFinite(n)?n:0};
const uid=()=>"t"+Date.now().toString(36)+Math.random().toString(36).slice(2,6);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const SIZES={Tiny:.5,Small:1,Medium:1,Large:2,Huge:3,Gargantuan:4};
const CONDS=["Blinded","Charmed","Deafened","Exhaustion","Frightened","Grappled","Incapacitated","Invisible","Paralyzed","Petrified","Poisoned","Prone","Restrained","Stunned","Unconscious"];
const CAB={Blinded:"Bl",Charmed:"Ch",Deafened:"De",Exhaustion:"Ex",Frightened:"Fr",Grappled:"Gr",Incapacitated:"In",Invisible:"Iv",Paralyzed:"Pa",Petrified:"Pt",Poisoned:"Po",Prone:"Pr",Restrained:"Re",Stunned:"St",Unconscious:"Un"};
const KIND={pc:"Player",mon:"Monster",npc:"NPC",custom:"Creature",obj:"Object"};
const RING={pc:"#d9a441",mon:"#c0463b",npc:"#4a9d8f",custom:"#4a9d8f",obj:"#8a8f99"};
const COLORS=[["#e4572e","Fire"],["#3f88c5","Cold"],["#8bbf3f","Acid"],["#9b5de5","Force"],["#f2c14e","Radiant"]];
const ART=/*ART*/{};

/* ---------- storage: maps are too big for localStorage, so everything goes in IndexedDB (memory only if the browser refuses it) ---------- */
const mem={};let dbP=null,noDb=false;
function idb(){return dbP||(dbP=new Promise(res=>{try{const r=indexedDB.open("tavern-table",1);r.onupgradeneeded=()=>r.result.createObjectStore("kv");
  r.onsuccess=()=>{r.result.onversionchange=()=>{r.result.close();location.reload()};res(r.result)};r.onerror=()=>{noDb=true;res(null)};r.onblocked=()=>{noDb=true;res(null)}}catch(e){noDb=true;res(null)}}))}
async function kv(mode,f){const d=await idb();if(!d)return undefined;return new Promise((res,rej)=>{const t=d.transaction("kv",mode),q=f(t.objectStore("kv"));t.oncomplete=()=>res(q&&q.result);t.onerror=t.onabort=()=>rej(t.error)})}
const kGet=async k=>{if(k in mem)return mem[k];try{return await kv("readonly",s=>s.get(k))}catch(e){return undefined}};
const kSet=async(k,v)=>{try{if(await idb()){await kv("readwrite",s=>s.put(v,k));return true}}catch(e){toast("This device is out of room: the change is kept only until you close the page")}mem[k]=v;return false};
const kDel=async k=>{delete mem[k];try{await kv("readwrite",s=>s.delete(k))}catch(e){}};

/* ---------- state ----------
   st.maps: {id,name,img,w,h,g:{s,ox,oy,show,tone},fogOn,fogV,tok:{creature id:{x,y,sz,h}},own:[creatures of the table itself],areas:[],turn:{r,id}}
   Positions and sizes are in squares, from the corner of the grid; g is in pixels of the picture. */
let st={v:1,updated:0,cur:"",link:true,diag:"5",names:true,maps:[]},pics={};
const M=()=>st.maps.find(m=>m.id===st.cur)||(st.cur==="-"?null:st.maps[0])||null; // "-": this game has no map yet
let tool="move",sel=null,selArea=null,meas=null,here=false,RM=null; // here: this window shows the players' view; RM: this person plays in someone else's game
let ao={k:"sphere",ft:20,c:0},fo={mode:"reveal",ft:10,box:false},go={n:0};
let saveT;
function save(){st.updated=Date.now();clearTimeout(saveT);saveT=setTimeout(()=>{kSet("state",JSON.parse(JSON.stringify(st)));cloudQ("state")},300);tellP();if(!PV&&!RM)envTick()}
async function boot(){const s=await kGet("state");if(s&&s.maps)st=Object.assign(st,s);pics=(await kGet("pics"))||{};if(!M())st.cur=st.cur==="-"&&st.maps.length?"-":"";else st.cur=M().id}

/* ---------- pictures ---------- */
const IMG={};
function loadImg(k,url){if(IMG[k])return IMG[k];const i=new Image();i.ok=false;i.onload=()=>{i.ok=true;paint()};i.onerror=()=>{i.bad=true;paint()};i.src=url;return IMG[k]=i}
const imgWait=new Set();
function mapImg(m){if(!m||!m.img||m.gone)return null;const i=IMG[m.img];if(i){if(i.bad){delete IMG[m.img];m.gone=true}return i.ok?i:null}if(m.lib){loadImg(m.img,libUrl(m.lib));return null}if(!imgWait.has(m.img)){imgWait.add(m.img);kGet("img:"+m.img).then(async u=>{if(!u&&!PV)u=RM?await rmImg(m):await cloudImg(m);if(u)loadImg(m.img,u);else m.gone=true;imgWait.delete(m.img);paint();if(!PV)drawUi()})}return null}
const readUrl=f=>new Promise((res,rej)=>{const u=URL.createObjectURL(f),i=new Image();i.onload=()=>res([i,u]);i.onerror=()=>{URL.revokeObjectURL(u);rej(new Error("not a picture"))};i.src=u});
function shrink(i,max,px,cap,q0){let w=i.naturalWidth,h=i.naturalHeight,s=Math.min(1,max/Math.max(w,h),Math.sqrt(px/(w*h))),q=q0;for(let n=0;n<14;n++){const c=document.createElement("canvas");c.width=Math.max(1,Math.round(w*s));c.height=Math.max(1,Math.round(h*s));const x=c.getContext("2d");x.fillStyle="#1d1813";x.fillRect(0,0,c.width,c.height);x.drawImage(i,0,0,c.width,c.height);const u=c.toDataURL("image/jpeg",q);if(u.length<=cap)return {u,w:c.width,h:c.height};if(q>.62)q-=.08;else s*=.85}throw new Error("too big")}
/* number of squares across: from a name like "cave 30x20.jpg", then from the usual sizes of a square in pixels */
function guessCols(name,w,h){const r=/(\d{1,3})\s*[x×]\s*(\d{1,3})/i.exec(name);if(r){const a=+r[1],b=+r[2];if(a>3&&b>3){if(Math.abs(a/b-w/h)<.06*w/h)return {n:a,sure:true};if(Math.abs(b/a-w/h)<.06*w/h)return {n:b,sure:true}}}
  for(const p of [140,70,100,150,200,128,64,72,50,256])if(w%p===0&&h%p===0&&w/p>=8&&w/p<=120)return {n:w/p,sure:true};return {n:Math.max(8,Math.round(30*Math.min(1,w/h))),sure:false}}
async function addMapFile(f,into){if(!f)return;if(!/^image\//.test(f.type||"image/")){toast("That file isn't a picture. Use a JPG, PNG or WebP map.");return}
  let i,u;try{[i,u]=await readUrl(f)}catch(e){toast("This browser can't read that picture. Try a JPG or a PNG.");return}
  let o;try{o=shrink(i,3600,12e6,2.6e6,.88)}catch(e){toast("That picture is too big for this device");return}finally{URL.revokeObjectURL(u)}
  const id=uid(),g=guessCols(f.name||"",i.naturalWidth,i.naturalHeight);await kSet("img:"+id,o.u);
  if(into){const old=into.img,k=o.w/into.w;into.img=id;delete into.lib;delete into.alt;into.g.s*=k;into.g.ox*=k;into.g.oy*=k;into.w=o.w;into.h=o.h;into.up=0;delete into.gone;if(old)kDel("img:"+old);save();cloudQ("img:"+into.id);close_();fit();drawUi();return}
  newMap({name:(f.name||"Map").replace(/\.[a-z0-9]+$/i,"").replace(/[_-]+/g," ").trim().slice(0,60)||"Map",img:id,w:o.w,h:o.h,cols:g.n});
  const M0=M();toast("Looking for a grid in your picture…");for(let i=0;i<40&&!mapImg(M0);i++)await new Promise(r=>setTimeout(r,100));const q=M()===M0?gridAuto(M0):null;if(q){gridUse(M0,q);M0.g.show=false;save();drawUi();toast("Your picture already has a grid: ours was matched to it, "+Math.round(M0.w/M0.g.s*10)/10+" × "+Math.round(M0.h/M0.g.s*10)/10+" squares, and hidden. Check it with Grid");return}
  if(!g.sure){setTool("grid");toast("Line the grid up with your map: set the squares across, or draw a box over a few squares")}}
function newMap(o){const s=o.w/o.cols,m={id:uid(),name:o.name,img:o.img||"",w:o.w,h:o.h,bg:o.bg||"",g:{s,ox:0,oy:0,show:o.grid!==false,tone:o.tone||"dark"},fogOn:!!o.fog,fogV:0,tok:{},own:[],areas:[],turn:{r:0,id:null},made:Date.now()};if(o.lib){m.lib=o.lib;m.env=o.env;if(o.alt)m.alt=o.alt;if(o.start)m.start=o.start}
  if(st.game)m.game=st.game.g;st.maps.push(m);openMap(m.id);if(o.img&&!o.lib)cloudQ("img:"+m.id);return m}

/* ---------- creatures: the Combat Tracker's fight, then the table's own tokens ---------- */
let TRK=null,trk=null; // TRK: the tracker's functions, trk: its last state
const linked=()=>st.link&&trk&&trk.list.length>0;
const ownC=c=>({id:c.id,name:c.name,kind:c.kind,ref:"",init:c.init??null,hp:c.hp,max:c.max,temp:c.temp||0,ac:c.ac??null,pp:c.pp??null,conc:!!c.conc,dead:!!c.dead,ds:c.ds,eff:c.eff||[],def:c.def,sb:c.sb,efl:c.efl||"",fxq:c.fxq||[],exh:0,conds:CONDS.filter(k=>c.cond&&c.cond[k]),cdur:c.cdur||{},size:c.size||"Medium",speed:c.speed||0,own:true});
function creatures(){const m=M();if(!m)return [];const o=m.own.map(ownC),byI=(a,b)=>(b.init??-99)-(a.init??-99);return linked()?trk.list.concat(o):o.sort(byI)}
const getC=id=>creatures().find(c=>c.id===id)||null;
const turnNow=()=>{const m=M();return linked()?{r:trk.round,id:trk.cur}:m?{r:m.turn.r,id:m.turn.r?m.turn.id:null}:{r:0,id:null}};
const szOf=c=>{const m=M(),t=m&&m.tok[c.id];return t&&t.sz||SIZES[c.size]||1};
const hpSt=c=>c.dead?"dead":c.max>0?c.hp<=0?"down":c.hp/c.max<=.25?"low":c.hp/c.max<=.5?"mid":"":"";
const baseName=c=>(c.ref||c.name).toLowerCase();
/* the portrait of a character sheet kept in this browser, by name */
let sheets=[];
function readSheets(){sheets=[];try{const r=JSON.parse(localStorage.getItem("dnd-2024-roster-v1")||"null");Object.keys(r&&r.list||{}).forEach(k=>{try{const s=JSON.parse(localStorage.getItem("dnd-2024-sheet-v2:"+k)||"null");if(s&&s.name&&!s.example)sheets.push({cid:k,name:String(s.name),por:/^data:image\//.test(s.portrait||"")?s.portrait:"",dv:Math.max(0,...(String(s.traits||"").match(/Darkvision (\d+)/gi)||[]).map(x=>num(x.replace(/\D+/,"")))),hp:num(s.hp),max:num(s.hpMax),sum:r.list[k].sum||""})}catch(e){}})}catch(e){}}
/* for the players: the name of a monster must not be read in the key of its picture */
function pubPic(c){const k=picOf(c);if(c.kind!=="mon"||st.names||k.slice(0,2)!=="p:")return k;let h=7;for(const x of k)h=(h*31+x.charCodeAt(0))>>>0;const a="p:#"+h.toString(36),u=pics[k.slice(2)];if(small[a]!==u){small[a]=u;setTimeout(tellPics,0)}return a}
function picOf(c){const b=baseName(c),k=TokenPic.find(c,pics);if(k)return "p:"+k;if(c.kind==="pc"){const s=small["s:"+b]||sheets.find(x=>x.por&&x.name.toLowerCase()===b);if(s)return "s:"+b}return ART[c.ref||c.name]?"a:"+ART[c.ref||c.name]:""}
const small={}; // small square copies, shown on the tokens and sent to the players' window
function picImg(k){if(!k)return null;if(k[0]==="a")return loadImg(k,"../character-sheet/beasts/"+k.slice(2)+".webp");const n=k.slice(2);if(k[0]==="p")return pics[n]||small[k]?loadImg(k+(pics[n]||"").length,pics[n]||small[k]):null;
  if(small[k])return loadImg("m"+k,small[k]);if(PV)return null;const s=sheets.find(x=>x.name.toLowerCase()===n);if(!s)return null;const i=loadImg("raw"+k,s.por);if(i.ok){small[k]=square(i,160);tellPics();return loadImg("m"+k,small[k])}return null}
function square(i,n){const c=document.createElement("canvas");c.width=c.height=n;const w=i.naturalWidth,h=i.naturalHeight,s=Math.min(w,h);const x=c.getContext("2d");x.fillStyle="#2a231b";x.fillRect(0,0,n,n);x.drawImage(i,(w-s)/2,Math.max(0,(h-s)*.2),s,s,0,0,n,n);return c.toDataURL("image/jpeg",.85)}

/* ---------- fog of war: a small mask over the picture, opaque where it is hidden ---------- */
let fogC=document.createElement("canvas"),fogX=fogC.getContext("2d",{willReadFrequently:true}),fogBits=null,fogFor="";
function fogSize(m){const k=Math.min(1,1200/Math.max(m.w,m.h));fogC.width=Math.max(1,Math.round(m.w*k));fogC.height=Math.max(1,Math.round(m.h*k))}
function fogScan(){fogBits=fogX.getImageData(0,0,fogC.width,fogC.height).data;paint()}
function fogPut(url,cb){if(!url){fogScan();cb&&cb();return}const i=new Image();i.onload=()=>{fogX.globalCompositeOperation="copy";fogX.drawImage(i,0,0,fogC.width,fogC.height);fogX.globalCompositeOperation="source-over";fogScan();cb&&cb()};i.src=url}
async function fogLoad(){const m=M();fogBits=null;if(!m)return;fogFor=m.id;fogSize(m);let f=await kGet("fog:"+m.id);if((!f||f.v<m.fogV)&&!PV){const r=await cloudFog(m);if(r)f=r}if(fogFor!==m.id)return;
  if(m.fogOn&&!f){fogX.fillStyle="#000";fogX.fillRect(0,0,fogC.width,fogC.height);fogScan()}else fogPut(f&&f.d,()=>{envK="";envTick()});tellFog()}
function fogSave(){const m=M();m.fogV=Date.now();kSet("fog:"+m.id,{v:m.fogV,d:fogC.toDataURL("image/png")});cloudQ("fog:"+m.id);save();fogScan();tellFog()}
const w2f=(m,x,y)=>[(m.g.ox+x*m.g.s)/m.w*fogC.width,(m.g.oy+y*m.g.s)/m.h*fogC.height]; // squares -> mask pixels
function fogAt(x,y){const m=M();if(!m.fogOn||!fogBits)return m.fogOn;const [a,b]=w2f(m,x,y),i=Math.floor(a),j=Math.floor(b);if(i<0||j<0||i>=fogC.width||j>=fogC.height)return true;return fogBits[(j*fogC.width+i)*4+3]>120}
function fogDab(x0,y0,x1,y1){const m=M(),[a,b]=w2f(m,x0,y0),[c,d]=w2f(m,x1,y1),r=fo.ft/10*m.g.s/m.w*fogC.width;fogX.globalCompositeOperation=fo.mode==="reveal"?"destination-out":"source-over";fogX.strokeStyle=fogX.fillStyle="#000";fogX.lineCap="round";fogX.lineWidth=r*2;fogX.beginPath();fogX.moveTo(a,b);fogX.lineTo(c,d+.01);fogX.stroke();fogX.globalCompositeOperation="source-over"}
function fogBox(x0,y0,x1,y1){const m=M(),[a,b]=w2f(m,Math.min(x0,x1),Math.min(y0,y1)),[c,d]=w2f(m,Math.max(x0,x1),Math.max(y0,y1));if(fo.mode==="reveal")fogX.clearRect(a,b,c-a,d-b);else{fogX.fillStyle="#000";fogX.fillRect(a,b,c-a,d-b)}}
function fogAll(hide){const m=M();undoPush(true);m.fogOn=hide||m.fogOn;fogX.clearRect(0,0,fogC.width,fogC.height);if(hide){fogX.fillStyle="#000";fogX.fillRect(0,0,fogC.width,fogC.height)}envK="";fogSave();drawUi()}
const hiddenFor=c=>{const t=M().tok[c.id];if(!t||c.kind==="pc")return false;const z=szOf(c);return !!t.h||M().fogOn&&fogAt(t.x+z/2,t.y+z/2)||envHidden(c,t,z)};

/* ---------- undo ---------- */
let UND=[];
function undoPush(fog){const m=M();UND.push({id:m.id,j:JSON.stringify({tok:m.tok,own:m.own,areas:m.areas,fogOn:m.fogOn,env:m.env,mv:m.mv}),fog:fog?fogC.toDataURL("image/png"):null});if(UND.length>25)UND.shift()}
function undoDrop(){UND.pop()}
function undo(){const u=UND.pop(),m=u&&st.maps.find(x=>x.id===u.id);if(!m){toast("Nothing left to undo");return}const o=JSON.parse(u.j);if(!o.env)delete m.env;if(!o.mv)delete m.mv;trapQ=null;Object.assign(m,o);if(st.cur!==m.id)openMap(m.id);if(selArea&&!m.areas.some(a=>a.id===selArea))selArea=null;
  if(u.fog)fogPut(u.fog,fogSave);save();drawUi()}

/* ---------- distances: 2024 rules, 5 ft per square, diagonals too unless the 5-10-5 option is on ---------- */
function feet(dx,dy){dx=Math.abs(dx);dy=Math.abs(dy);const a=Math.max(dx,dy),b=Math.min(dx,dy);return Math.round((st.diag==="10"?a+Math.floor(b/2):a)*5)}

/* ---------- areas of effect ---------- */
const AN={sphere:"Sphere",cone:"Cone",cube:"Cube",line:"Line"};
const areaCache=new Map();
function inArea(a,x,y){const L=a.ft/5;if(a.k==="sphere")return Math.hypot(x-a.x,y-a.y)<=L;if(a.k==="cube")return Math.abs(x-a.x)<=L/2&&Math.abs(y-a.y)<=L/2;
  const c=Math.cos(a.a),s=Math.sin(a.a),dx=x-a.x,dy=y-a.y,t=dx*c+dy*s,p=Math.abs(-dx*s+dy*c);return t>=0&&t<=L&&(a.k==="cone"?p<=t/2:p<=.5)}
function cellsOf(a){const k=[a.k,a.x,a.y,a.a,a.ft].join();if(areaCache.has(k))return areaCache.get(k);const L=a.ft/5+1,o=[],S=5;for(let x=Math.floor(a.x-L);x<=a.x+L;x++)for(let y=Math.floor(a.y-L);y<=a.y+L;y++){let n=0;for(let i=0;i<S;i++)for(let j=0;j<S;j++)if(inArea(a,x+(i+.5)/S,y+(j+.5)/S))n++;if(n>=S*S*.5)o.push([x,y])}
  if(areaCache.size>60)areaCache.clear();areaCache.set(k,o);return o}
function inIt(a){const m=M(),C=new Set(cellsOf(a).map(c=>c.join()));return creatures().filter(c=>{const t=m.tok[c.id];if(!t||c.kind==="obj")return false;const z=szOf(c);for(let x=Math.floor(t.x);x<t.x+z;x++)for(let y=Math.floor(t.y);y<t.y+z;y++)if(C.has(x+","+y))return true;return false})}

/* ---------- drawing ---------- */
const cv=$("cv"),cx=cv.getContext("2d");let cam={x:0,y:0,z:1},pq=0,W=0,H=0,dpr=1;
function paint(){if(!pq&&!swQ)pq=requestAnimationFrame(()=>{pq=0;draw()})}
function sizeCv(){const r=$("stage").getBoundingClientRect(),z0=W;dpr=Math.min(2,window.devicePixelRatio||1);W=r.width;H=r.height;cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);if(!z0&&W)fit();if(PV&&!camMine)fit();paint()}
function fit(){const m=PV||RM?pS&&pS.map:M();if(!m||!W)return;const ph=W<=760&&(!isP()||RM),P=isP(),pad=P?0:ph?8:20,t=P&&pS&&pS.round?58:pad,b=ph?76:pad,z=Math.min((W-pad*2)/m.w,(H-t-b)/m.h);cam={z,x:m.w/2-W/2/z,y:m.h/2-(t+(H-t-b)/2)/z};paint()}
const isP=()=>PV||here||!!RM,PM=()=>isP()?pS&&pS.map:M();
const scr=(x,y)=>{const m=isP()?pS.map:M();return [(m.g.ox+x*m.g.s-cam.x)*cam.z,(m.g.oy+y*m.g.s-cam.y)*cam.z]}; // squares -> screen
const cell=(px,py)=>{const m=PM();return [((px/cam.z+cam.x)-m.g.ox)/m.g.s,((py/cam.z+cam.y)-m.g.oy)/m.g.s]};
function draw(){cx.setTransform(dpr,0,0,dpr,0,0);cx.fillStyle="#15110e";cx.fillRect(0,0,W,H);const P=isP();if(P&&here)pS=scene();const m=P?pS&&pS.map:M();if(!m)return;
  const x0=-cam.x*cam.z,y0=-cam.y*cam.z,w=m.w*cam.z,h=m.h*cam.z,im=mapImg(m);
  if(im){cx.imageSmoothingQuality="high";cx.drawImage(im,x0,y0,w,h)}else{cx.fillStyle=m.bg||"#3a3128";cx.fillRect(x0,y0,w,h);if(m.img){cx.fillStyle="#f4ead6";cx.font="16px "+FONT;cx.textAlign="center";cx.fillText(m.gone?"This map's picture isn't on this device":"Loading the map…",x0+w/2,y0+h/2)}}
  if(m.g.show||(!P&&tool==="grid"))gridDraw(m,x0,y0,w,h,!P&&tool==="grid");
  const ev=envView();if(!P)darkDraw(ev,x0,y0,w,h);stuffDraw(ev);doorsDraw(ev);if(!P)envMarks(m);
  const A=P?pS.areas:m.areas;A.forEach(a=>areaDraw(a,!P&&a.id===selArea));
  const L=P?(RM?pS.tokens.map(rmTok):pS.tokens):creatures().filter(c=>m.tok[c.id]).map(c=>tokOf(c,false));
  L.sort((a,b)=>(b.sz-a.sz)||((a.sel?1:0)-(b.sel?1:0)));
  if(!P)L.forEach(t=>tokDraw(t));else L.forEach(t=>{if(t.kind!=="pc")tokDraw(t)});
  if(P)darkDraw(ev,x0,y0,w,h);
  if(m.fogOn){cx.save();cx.beginPath();cx.rect(x0,y0,w,h);cx.clip();cx.globalAlpha=P?1:.55;cx.drawImage(fogC,x0,y0,w,h);cx.restore()}
  if(P)L.forEach(t=>{if(t.kind==="pc")tokDraw(t)});
  const ms=RM?meas:P?pS.meas:meas;if(ms)measDraw(ms);
  if(!P&&drag&&drag.box)boxDraw(drag.box);
}
const FONT='"Atkinson Hyperlegible","Segoe UI",system-ui,sans-serif';
function gridDraw(m,x0,y0,w,h,strong){const s=m.g.s*cam.z;if(s<5)return;const mod=(a,b)=>((a%b)+b)%b,sx=x0+mod(m.g.ox,m.g.s)*cam.z,sy=y0+mod(m.g.oy,m.g.s)*cam.z,R=Math.min(W,x0+w)+1,B=Math.min(H,y0+h)+1,T=Math.max(0,y0),Lf=Math.max(0,x0);
  cx.beginPath();for(let x=sx+Math.max(0,Math.ceil((-sx)/s))*s;x<R;x+=s){cx.moveTo(x,T);cx.lineTo(x,B-1)}for(let y=sy+Math.max(0,Math.ceil((-sy)/s))*s;y<B;y+=s){cx.moveTo(Lf,y);cx.lineTo(R-1,y)}
  cx.lineWidth=strong?1.5:1;cx.strokeStyle=m.g.tone==="light"?`rgba(255,255,255,${strong?.8:.35})`:`rgba(0,0,0,${strong?.75:.38})`;cx.stroke()}
function areaDraw(a,on){const s=(isP()?pS.map:M()).g.s*cam.z,L=a.ft/5*s,[x,y]=scr(a.x,a.y);cx.save();cx.fillStyle=cx.strokeStyle=a.c;cx.globalAlpha=.26;cellsOf(a).forEach(([c,r])=>{const [u,v]=scr(c,r);cx.fillRect(u,v,s+.5,s+.5)});
  cx.globalAlpha=.95;cx.lineWidth=on?3.5:2;if(on)cx.setLineDash([9,5]);cx.beginPath();if(a.k==="sphere")cx.arc(x,y,L,0,7);else if(a.k==="cube")cx.rect(x-L/2,y-L/2,L,L);else{cx.translate(x,y);cx.rotate(a.a);if(a.k==="cone"){cx.moveTo(0,0);cx.lineTo(L,-L/2);cx.lineTo(L,L/2);cx.closePath()}else cx.rect(0,-s/2,L,s);cx.rotate(-a.a);cx.translate(-x,-y)}cx.stroke();cx.setLineDash([]);
  if(!isP()){cx.globalAlpha=1;cx.beginPath();cx.arc(x,y,9,0,7);cx.fill();cx.lineWidth=2.5;cx.strokeStyle="#fff";cx.stroke()}cx.restore()}
function tokOf(c,P){const m=M(),t=m.tok[c.id],tn=turnNow(),nm=/\s(\d+)$/.exec(c.name),hp=c.max>0;const o={id:c.id,x:t.x,y:t.y,sz:szOf(c),kind:c.kind,pic:P?pubPic(c):picOf(c),num:nm?nm[1]:"",name:P&&c.kind==="mon"&&!st.names?"":c.name,st:hpSt(c),conds:c.conds,conc:c.conc,cur:tn.id===c.id,ini:c.name,...(P?{}:{fx:FXL.view(c).length})};
  if(P){if(t.nr)o.nr=1;if(!o.name)o.ini="?";if(c.kind==="mon"&&!st.names)o.num="";o.hpv=c.kind==="pc"&&hp?[c.hp,c.max]:null;if(c.kind!=="pc"&&o.st==="low")o.st="mid"}else{o.hpv=hp?[c.hp,c.max]:null;o.sel=c.id===sel;o.hid=!!t.h&&c.kind!=="pc"}return o}
function tokDraw(t){const P=isP(),s=(P?pS.map:M()).g.s*cam.z,z=t.sz*s,[x,y]=scr(t.x,t.y),r=Math.max(5,z/2*.94),X=x+z/2,Y=y+z/2;if(X<-z||Y<-z||X>W+z||Y>H+z)return;const dead=t.st==="dead",down=dead||t.st==="down";cx.save();if(t.hid)cx.globalAlpha=.55;
  if(t.cur){cx.beginPath();cx.arc(X,Y,r+Math.max(3,s*.09),0,7);cx.fillStyle="rgba(255,214,120,.85)";cx.fill()}
  cx.beginPath();cx.arc(X,Y,r,0,7);cx.fillStyle=t.kind==="pc"?"#4b3a1c":t.kind==="mon"?"#4a2320":t.kind==="obj"?"#3b3f46":"#1f3f3a";cx.shadowColor="rgba(0,0,0,.55)";cx.shadowBlur=Math.min(10,r*.3);cx.shadowOffsetY=Math.min(4,r*.1);cx.fill();cx.shadowColor="transparent";
  const im=picImg(t.pic),art=t.pic&&t.pic[0]==="a";if(im&&im.ok){cx.save();cx.beginPath();cx.arc(X,Y,r,0,7);cx.clip();if(down)cx.globalAlpha*=.4;if(art){const k=Math.min(1.7*r/im.naturalWidth,1.7*r/im.naturalHeight);cx.fillStyle="#8d7a5f";cx.fillRect(X-r,Y-r,2*r,2*r);cx.drawImage(im,X-im.naturalWidth*k/2,Y-im.naturalHeight*k/2,im.naturalWidth*k,im.naturalHeight*k)}else cx.drawImage(im,X-r,Y-r,2*r,2*r);cx.restore()}
  else{const w=String(t.ini).replace(/\s\d+$/,"").split(/\s+/),q=t.ini==="?"?"?":(w.length>1?w[0][0]+w[1][0]:w[0].slice(0,2));cx.fillStyle=down?"rgba(255,255,255,.4)":"#fff";cx.font=`700 ${r*.85}px ${FONT}`;cx.textAlign="center";cx.textBaseline="middle";cx.fillText(q.toUpperCase(),X,Y+r*.05)}
  cx.lineWidth=Math.max(2,r*.12);cx.strokeStyle=RING[t.kind]||RING.custom;if(t.hid)cx.setLineDash([6,4]);cx.beginPath();cx.arc(X,Y,r-cx.lineWidth/2,0,7);cx.stroke();cx.setLineDash([]);
  if(dead){cx.font=`${r*1.35}px ${FONT}`;cx.textAlign="center";cx.textBaseline="middle";cx.lineJoin="round";cx.lineWidth=Math.max(3,r*.2);cx.strokeStyle="rgba(0,0,0,.8)";cx.strokeText("☠",X,Y);cx.fillStyle="#ff6b5e";cx.fillText("☠",X,Y)}
  else if(down){cx.strokeStyle="#ff6b5e";cx.lineWidth=Math.max(2.5,r*.16);cx.lineCap="round";const d=r*.5;cx.beginPath();cx.moveTo(X-d,Y-d);cx.lineTo(X+d,Y+d);cx.moveTo(X+d,Y-d);cx.lineTo(X-d,Y+d);cx.stroke()}
  if(t.sel){cx.strokeStyle="#7fe3d1";cx.lineWidth=3;cx.setLineDash([7,5]);cx.beginPath();cx.arc(X,Y,r+5,0,7);cx.stroke();cx.setLineDash([])}
  if(z>=22&&!down){if(t.hpv){const f=clamp(t.hpv[0]/t.hpv[1],0,1),bw=r*1.5,bh=Math.max(4,r*.17),by=Y+r*.78;cx.fillStyle="rgba(0,0,0,.75)";cx.fillRect(X-bw/2-1,by-1,bw+2,bh+2);cx.fillStyle=t.st==="low"?"#e0574a":t.st==="mid"?"#e0b25a":"#57b56b";cx.fillRect(X-bw/2,by,bw*f,bh)}else if(P&&t.st==="mid"){cx.fillStyle="#c0392b";cx.beginPath();cx.arc(X-r*.7,Y+r*.7,Math.max(4,r*.2),0,7);cx.fill()}}
  if(z>=26){const bg=(a,b,txt,col,ink)=>{const q=Math.max(7,r*.3);cx.beginPath();cx.arc(a,b,q,0,7);cx.fillStyle=col;cx.fill();cx.lineWidth=1.5;cx.strokeStyle="rgba(0,0,0,.6)";cx.stroke();cx.fillStyle=ink;cx.font=`700 ${q*1.15}px ${FONT}`;cx.textAlign="center";cx.textBaseline="middle";cx.fillText(txt,a,b+q*.06)};
    if(t.num)bg(X+r*.72,Y+r*.55,t.num,"#f4ead6","#24170c");const C=t.conds.slice(0,4),e=t.conds.length;C.forEach((k,i)=>{const an=-2.6+i*.62;bg(X+Math.cos(an)*r*.95,Y+Math.sin(an)*r*.95,i===3&&e>4?"+"+(e-3):CAB[k],"#7b3fa0","#fff")});if(t.conc)bg(X-r*.95,Y+r*.15,"C","#2c6fb0","#fff");if(t.fx)bg(X+r*.95,Y+r*.05,"✦"+(t.fx>1?t.fx:""),"#2f7d4f","#fff")}
  if(t.name&&(z>=44||t.sel||t.cur)){const fs=clamp(z*.2,11,17);cx.font=`700 ${fs}px ${FONT}`;let tx=t.name;const mw=t.sel||t.cur?260:Math.max(z*1.25,56);while(tx.length>4&&cx.measureText(tx).width>mw)tx=tx.replace(/…$/,"").slice(0,-1).trimEnd()+"…";const tw=cx.measureText(tx).width,ty=Y+r+fs*.95;cx.fillStyle="rgba(15,12,9,.72)";cx.beginPath();if(cx.roundRect)cx.roundRect(X-tw/2-5,ty-fs*.72,tw+10,fs*1.42,5);else cx.rect(X-tw/2-5,ty-fs*.72,tw+10,fs*1.42);cx.fill();cx.fillStyle="#fff";cx.textAlign="center";cx.textBaseline="middle";cx.fillText(tx,X,ty+.5)}
  cx.restore()}
function measDraw(q){const [a,b]=scr(q.ax,q.ay),[c,d]=scr(q.bx,q.by);cx.save();cx.lineCap="round";cx.strokeStyle="rgba(0,0,0,.65)";cx.lineWidth=7;cx.beginPath();cx.moveTo(a,b);cx.lineTo(c,d);cx.stroke();cx.strokeStyle=q.over?"#ff8a7a":"#ffe08a";cx.lineWidth=3.5;cx.stroke();[[a,b],[c,d]].forEach(([u,v])=>{cx.beginPath();cx.arc(u,v,5,0,7);cx.fillStyle=cx.strokeStyle;cx.fill()});
  const t=q.txt;cx.font="700 16px "+FONT;const w=cx.measureText(t).width,X=clamp((a+c)/2,w/2+14,W-w/2-14),Y=clamp((b+d)/2-18,20,H-20);cx.fillStyle="rgba(15,12,9,.88)";cx.beginPath();if(cx.roundRect)cx.roundRect(X-w/2-9,Y-14,w+18,28,8);else cx.rect(X-w/2-9,Y-14,w+18,28);cx.fill();cx.fillStyle=cx.strokeStyle;cx.textAlign="center";cx.textBaseline="middle";cx.fillText(t,X,Y+1);cx.restore()}
function boxDraw(b){const [x,y]=scr(b[0],b[1]),[u,v]=scr(b[2],b[3]);cx.save();cx.setLineDash([8,5]);cx.lineWidth=2.5;cx.strokeStyle="#ffe08a";cx.fillStyle="rgba(255,224,138,.15)";cx.fillRect(x,y,u-x,v-y);cx.strokeRect(x,y,u-x,v-y);cx.restore()}
