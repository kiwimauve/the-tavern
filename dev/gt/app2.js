
/* ---------- what the players see. Hidden creatures and the monsters' Hit Points never leave this function ---------- */
let pS=null,chan=null,pWin=null,pCam=null;
try{chan=new BroadcastChannel("tavern-table")}catch(e){}
function scene(){if(prepping()){const L=liveM();return L?liveScene(L):null}const m=M();if(!m)return null;const L=creatures().filter(c=>m.tok[c.id]&&!hiddenFor(c)),tn=turnNow(),nm=c=>c.kind==="mon"&&!st.names?"Monster":c.name;
  const q=meas&&!meas.secret?{ax:meas.ax,ay:meas.ay,bx:meas.bx,by:meas.by,txt:meas.pub||meas.txt}:null;
  const O=creatures().filter(c=>(c.kind==="pc"||m.tok[c.id]&&!hiddenFor(c))&&c.kind!=="obj"&&(linked()||c.init!=null));
  return {env:envScene(m,true),map:{id:m.id,img:m.img,lib:m.lib,w:m.w,h:m.h,bg:m.bg,g:m.g,fogOn:m.fogOn},areas:m.areas,tokens:L.map(c=>tokOf(c,true)),meas:q,round:tn.r,order:tn.r?O.map(c=>({n:nm(c),cur:c.id===tn.id,d:c.dead||c.kind!=="pc"&&c.hp<=0&&c.max>0})):[]}}
let tq=0;function tellP(){if(PV||RM)return;gTick();if(!chan||tq)return;tq=setTimeout(()=>{tq=0;chan.postMessage({t:"scene",s:scene()})},45);if(here)pBarDraw()}
function tellFog(){if(PV||RM)return;gFog();if(!chan)return;if(prepping()){if(liveM())withLive(tellFog);return}const m=M();if(m&&(fogBits||!m.fogOn))chan.postMessage({t:"fog",id:m.id,d:m.fogOn?fogC.toDataURL("image/png"):""})}
function tellPics(){if(PV||RM||!chan)return;const o={...small};Object.keys(pics).forEach(k=>o["p:"+k]=pics[k]);chan.postMessage({t:"pics",p:o})}
function tellCam(){if(!chan)return;chan.postMessage({t:"cam",c:{x:cam.x+W/2/cam.z,y:cam.y+H/2/cam.z,w:W/cam.z,h:H/cam.z}})}
let camMine=false,pFog="",pFogOk=""; // pFogOk = the map whose fog is really drawn: until then the players see black, never the whole map

if(chan)chan.onmessage=e=>{const d=e.data||{};if(RM)return;if(!PV){if(d.t==="hello"){tellPics();tellFog();chan.postMessage({t:"scene",s:scene()});pWin=pWin||true}return}
  got(d)};
let pHold=null; // the fog of a map that is not on their screen yet
function pFogPut(id,i){pHold=null;pFogOk=id;if(i){fogC.width=i.naturalWidth;fogC.height=i.naturalHeight;fogX.drawImage(i,0,0)}else fogX.clearRect(0,0,fogC.width,fogC.height);paint()}
function got(d){
  if(d.t==="scene"){const o=pS&&pS.map.id;pS=d.s;if(pS&&pS.map.id!==o){camMine=false;if(pHold&&pHold[0]===pS.map.id)pFogPut(...pHold);if(pFogOk!==pS.map.id){fogSize(pS.map);if(pS.map.fogOn){fogX.fillStyle="#000";fogX.fillRect(0,0,fogC.width,fogC.height)}}fit()}pBarDraw();paint()}
  else if(d.t==="fog"){pFog=d.id;const go=i=>{if(pFog!==d.id)return;if(pS&&pS.map.id!==d.id)pHold=[d.id,i];else pFogPut(d.id,i)};if(!d.d)go(null);else{const i=new Image();i.onload=()=>go(i);i.src=d.d}}
  else if(d.t==="pics"){Object.keys(d.p).forEach(k=>{if(small[k]!==d.p[k]){small[k]=d.p[k];delete IMG["m"+k];delete IMG[k+"0"]}});paint()}
  else if(d.t==="cam"){camMine=true;const c=d.c,z=Math.min(W/c.w,H/c.h);cam={z,x:c.x-W/2/z,y:c.y-H/2/z};paint()}}
function pBarDraw(){const s=isP()?(PV||RM?pS:scene()):null,o=$("pOrder");o.hidden=!s||!s.round;if(s&&s.round){const L=s.order,i=Math.max(0,L.findIndex(x=>x.cur)),n=Math.min(L.length,W<700?3:7),R=[];for(let k=0;k<n;k++)R.push(L[(i+k)%L.length]);o.innerHTML=`<b>Round ${s.round}</b>`+(L.some(x=>x.cur)?R.map(x=>`<span${x.cur?' class="cur"':""}>${esc(x.n)}</span>`).join(""):"")}
  $("pBar").hidden=!isP()||!!RM;const h=(PV?"":`<button data-act="here">DM view</button>`)+`<button data-act="fit">Whole map</button><button data-act="full">Full screen</button>`;if($("pBar")._h!==h){$("pBar")._h=h;$("pBar").innerHTML=h}}
function setHere(on){if(on&&liveM())hereSw=swapIn();else if(!on&&hereSw){swapOut(hereSw);hereSw=null}here=on;$("toast").hidden=true;document.documentElement.classList.toggle("players",on);sel=selArea=null;if(on)pS=scene();sizeCv();fit();pBarDraw();drawUi();wake()}
let wl=null;async function wake(){try{if(isP()&&navigator.wakeLock&&!wl){wl=await navigator.wakeLock.request("screen");wl.onrelease=()=>wl=null}else if(!isP()&&wl){wl.release();wl=null}}catch(e){}}

/* ---------- fingers, mouse, keyboard ---------- */
const PT=new Map();let drag=null,pinch=null;
const topTok=(px,py)=>{const m=M();return creatures().filter(c=>m.tok[c.id]).map(c=>{const t=m.tok[c.id],z=szOf(c),[X,Y]=scr(t.x+z/2,t.y+z/2);return {c,z,d:Math.hypot(px-X,py-Y),r:Math.max(z*m.g.s*cam.z/2,20)}}).filter(o=>o.d<=o.r).sort((a,b)=>(a.d/a.r-b.d/b.r)||(a.z-b.z))[0]?.c||null};
const topArea=(px,py)=>{const m=M();return [...m.areas].reverse().find(a=>{const [x,y]=scr(a.x,a.y);return Math.hypot(px-x,py-y)<20})||null};
const pos=e=>{const r=cv.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]};
const snapTo=(v,z)=>z<1?Math.round(v*2)/2:Math.round(v);
cv.addEventListener("pointerdown",e=>{if(e.pointerType==="mouse"&&e.button>1)return;cv.focus({preventScroll:true});cv.setPointerCapture(e.pointerId);const p=pos(e);PT.set(e.pointerId,p);
  if(PT.size===2){dragCancel();const [a,b]=[...PT.values()];pinch={d:Math.hypot(a[0]-b[0],a[1]-b[1])||1,z:cam.z,wx:(a[0]+b[0])/2/cam.z+cam.x,wy:(a[1]+b[1])/2/cam.z+cam.y};return}
  if(PT.size>2)return;const m=PM();
  if(RM&&m&&e.button!==1&&rmDown(p))return;
  if(isP()||!m||e.button===1){drag={k:"pan",p,c:{...cam},tap:!!RM};return}
  const [x,y]=cell(p[0],p[1]);
  if(tool==="measure"){const a=[Math.floor(x)+.5,Math.floor(y)+.5];drag={k:"meas",a};meas={ax:a[0],ay:a[1],bx:a[0],by:a[1],txt:"0 ft"};paint();return}
  if(tool==="fog"){if(!m.fogOn){toast("Hide the map first, then reveal it as the party explores");drag={k:"pan",p,c:{...cam}};return}undoPush(true);drag={k:"fog",l:[x,y],s:[x,y]};if(!fo.box){fogDab(x,y,x,y);paint()}return}
  if(tool==="scene"){scDown(p,x,y,m);return}
  if(tool==="grid"){if(go.n)drag={k:"gbox",s:[x,y],p0:p};else drag={k:"grid",p,ox:m.g.ox,oy:m.g.oy};return}
  if(tool==="area"){const h=topArea(p[0],p[1]);if(!h){undoPush();const free=ao.k==="cube"&&(ao.ft/5)%2===1,s=v=>free?Math.floor(v)+.5:ao.k==="cone"||ao.k==="line"?Math.round(v*2)/2:Math.round(v),a={id:uid(),k:ao.k,ft:ao.ft,x:s(x),y:s(y),a:-Math.PI/2,c:COLORS[ao.c][0]};m.areas.push(a);selArea=a.id;sel=null;drag={k:ao.k==="cone"||ao.k==="line"?"aim":"areaMove",id:a.id,o:[a.x-x,a.y-y],isNew:true,free,s};paint();tellP();return}}
  const t=tool==="move"?topTok(p[0],p[1]):null;
  if(t){const q=m.tok[t.id];drag={k:"tok",id:t.id,c:t,p,o:[q.x-x,q.y-y],from:{x:q.x,y:q.y},moved:false};return}
  const a=topArea(p[0],p[1]);if(a){drag={k:"areaMove",id:a.id,o:[a.x-x,a.y-y],p,from:{x:a.x,y:a.y},s:v=>Math.round(v*2)/2};return}
  drag={k:"pan",p,c:{...cam},tap:true}});
cv.addEventListener("pointermove",e=>{if(!PT.has(e.pointerId))return;const p=pos(e);PT.set(e.pointerId,p);
  if(pinch&&PT.size>=2){const [a,b]=[...PT.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]),z=zLim(pinch.z*d/pinch.d);cam={z,x:pinch.wx-(a[0]+b[0])/2/z,y:pinch.wy-(a[1]+b[1])/2/z};camMine=true;paint();return}
  if(!drag)return;const m=PM(),g=drag;
  if(g.k==="pan"){if(g.tap&&Math.hypot(p[0]-g.p[0],p[1]-g.p[1])<6)return;g.tap=false;camMine=true;cam.x=g.c.x-(p[0]-g.p[0])/cam.z;cam.y=g.c.y-(p[1]-g.p[1])/cam.z;paint();return}
  const [x,y]=cell(p[0],p[1]);
  if(g.k==="meas"){meas.bx=Math.floor(x)+.5;meas.by=Math.floor(y)+.5;const d=feet(meas.bx-meas.ax,meas.by-meas.ay),q=roughFt(m,1,meas.ax-.5,meas.ay-.5,meas.bx-.5,meas.by-.5);meas.txt=d+" ft"+(q?" · "+(d+q)+" ft on foot":"");paint();tellP();return}
  if(g.k==="mine"){rmMove(g,x,y,p);return}
  if(SK[g.k]&&scMove(g,x,y,p,m))return;
  if(g.k==="fog"){if(fo.box){g.box=[g.s[0],g.s[1],x,y]}else{fogDab(g.l[0],g.l[1],x,y);g.l=[x,y]}paint();return}
  if(g.k==="gbox"){g.box=[g.s[0],g.s[1],x,y];paint();return}
  if(g.k==="grid"){m.g.ox=g.ox+(p[0]-g.p[0])/cam.z;m.g.oy=g.oy+(p[1]-g.p[1])/cam.z;g.did=true;paint();return}
  if(g.k==="tok"){if(!g.moved){if(Math.hypot(p[0]-g.p[0],p[1]-g.p[1])<6)return;undoPush();g.moved=true}const z=szOf(g.c),t=m.tok[g.id],nx=snapTo(x+g.o[0],z),ny=snapTo(y+g.o[1],z);if(nx===t.x&&ny===t.y&&meas)return;t.x=nx;t.y=ny;moveMeas(g.c,g.from,t);paint();tellP();return}
  if(g.k==="areaMove"){const a=m.areas.find(q=>q.id===g.id);if(!g.isNew&&!g.moved){if(Math.hypot(p[0]-g.p[0],p[1]-g.p[1])<6)return;undoPush();g.moved=true}a.x=g.s(x+(g.isNew?0:g.o[0]));a.y=g.s(y+(g.isNew?0:g.o[1]));paint();tellP();return}
  if(g.k==="aim"){const a=m.areas.find(q=>q.id===g.id);if(Math.hypot(x-a.x,y-a.y)>.4){const s=Math.PI/12;a.a=Math.round(Math.atan2(y-a.y,x-a.x)/s)*s;paint();tellP()}}});
function moveMeas(c,f,t){const z=szOf(c),raw=feet(t.x-f.x,t.y-f.y),d=moveFt(c,f,t),dt=d>raw?", difficult terrain":"",tn=turnNow(),k=tn.r+":"+c.id,m=M(),was=tn.id===c.id&&m.mv&&m.mv.k===k?m.mv.ft:0,all=was+d,sp=c.speed;
  meas=d?{ax:f.x+z/2,ay:f.y+z/2,bx:t.x+z/2,by:t.y+z/2,txt:d+" ft"+dt+(tn.id===c.id&&(was||sp)?" · "+all+(sp?" of "+sp:"")+" this turn":sp?" of "+sp:""),pub:d+" ft"+dt,over:sp>0&&(tn.id===c.id?all:d)>sp,secret:hiddenFor(c)}:null}
function up(e){if(!PT.has(e.pointerId))return;PT.delete(e.pointerId);if(pinch){if(PT.size<2)pinch=null;return}const g=drag,m=PM();drag=null;if(!g)return;
  if(g.put){if(g.tap!==false)g.put();return}
  if(g.k==="mine"){rmUp(g);return}
  if(SK[g.k]&&scUp(g,m))return;
  if(g.k==="pan"&&g.tap!==false&&RM&&m){const d=hitDoor(...g.p),o=!d&&hitObj(...g.p);if(d)rmDoor(d);else if(o)rmObj(o);return}
  if(g.k==="pan"){if(g.tap&&!isP()&&m){if(tool==="move"&&scTap(g.p,m))return;const p=g.p,[x,y]=cell(p[0],p[1]),a=[...m.areas].reverse().find(q=>inArea(q,x,y));if(a&&selArea!==a.id){selArea=a.id;sel=null}else sel=selArea=null;drawUi()}return}
  if(g.k==="tok"){if(!g.moved){sel=sel===g.id?null:g.id;selArea=null;drawUi();return}meas=null;const t=m.tok[g.id],d=moveFt(g.c,g.from,t),tn=turnNow();if(!d){undoDrop();paint();return}if(tn.id===g.id){const k=tn.r+":"+g.id;m.mv={k,ft:(m.mv&&m.mv.k===k?m.mv.ft:0)+d}}save();trapStep(g.c,g.from,t);drawUi();return}
  if(g.k==="meas"){tellP();clearTimeout(up.t);up.t=setTimeout(()=>{if(!drag){meas=null;paint();tellP()}},6000);return}
  if(g.k==="fog"){if(fo.box&&g.box)fogBox(...g.box);fogSave();return}
  if(g.k==="grid"){if(g.did)gridNorm(m);save();drawUi();return}
  if(g.k==="gbox"){if(g.box){const b=g.box,w=Math.abs(b[2]-b[0]),h=Math.abs(b[3]-b[1]),s=(w+h)/2/go.n;if(s>.05){const G=m.g;regrid(m,clamp(G.s*s,8,m.w),G.ox+Math.min(b[0],b[2])*G.s,G.oy+Math.min(b[1],b[3])*G.s);go.n=0;save();const near=m.img&&!m.lib?gridAuto(m,m.g.s):null;if(near)gridUse(m,near);toast(near?"Grid matched to the lines of your picture: "+Math.round(m.w/m.g.s*10)/10+" squares across":"Grid placed on your box. Adjust it with Fine tuning if needed")}}drawUi();return}
  if(g.k==="areaMove"||g.k==="aim"){if(!g.moved&&!g.isNew){selArea=g.id;sel=null}save();drawUi()}}
cv.addEventListener("pointerup",up);cv.addEventListener("pointercancel",e=>{dragCancel();PT.delete(e.pointerId);pinch=null});
function dragCancel(){const g=drag,m=PM();drag=null;if(!g||!m)return;meas=null;if(g.k==="mine"){RM.pend=null;paint();return}if(g.k==="erase"||g.k==="rough"||(g.k==="light"||g.k==="thing")&&g.moved){const u=UND.pop();if(u){const o=JSON.parse(u.j);if(!o.env)delete m.env;Object.assign(m,o);selE=null}envPaint();return}if(SK[g.k]){paint();return}if(g.k==="tok"&&g.moved){Object.assign(m.tok[g.id],g.from);undoDrop()}if(g.k==="areaMove"&&g.moved){Object.assign(m.areas.find(a=>a.id===g.id),g.from);undoDrop()}if((g.k==="areaMove"||g.k==="aim")&&g.isNew){m.areas=m.areas.filter(a=>a.id!==g.id);selArea=null;undoDrop()}if(g.k==="grid"){m.g.ox=g.ox;m.g.oy=g.oy}if(g.k==="fog"){const u=UND.pop();fogPut(u.fog)}paint();tellP()}
/* keep the grid's corner inside the first square, so that tokens don't jump when the grid is redrawn */
function regrid(m,s,ox,oy){const g=m.g,f=v=>{const r=((v%s)+s)%s;return r>s-.01?0:r},nx=f(ox),ny=f(oy),X=x=>(g.ox+x*g.s-nx)/s,Y=y=>(g.oy+y*g.s-ny)/s;m.own.concat(trk?trk.list:[]).forEach(c=>{const t=m.tok[c.id];if(!t)return;const z=(t.sz||SIZES[c.size]||1)/2;t.x=snapTo(X(t.x+z)-z,z*2);t.y=snapTo(Y(t.y+z)-z,z*2)});m.areas.forEach(a=>{a.x=Math.round(X(a.x)*2)/2;a.y=Math.round(Y(a.y)*2)/2});if(m.env){m.env.w.concat(m.env.d).forEach(q=>{q.a=[X(q.a[0]),Y(q.a[1])];q.b=[X(q.b[0]),Y(q.b[1])]});m.env.l.forEach(l=>{l.x=X(l.x);l.y=Y(l.y)});stuffShift(m,X,Y,g.s/s)}g.s=s;g.ox=nx;g.oy=ny}
function gridNorm(m){const s=m.g.s,f=v=>{let r=((v%s)+s)%s;return r>s-.01?0:r},ox=f(m.g.ox),oy=f(m.g.oy),dx=Math.round((m.g.ox-ox)/s),dy=Math.round((m.g.oy-oy)/s);m.g.ox=ox;m.g.oy=oy;if(dx||dy){Object.values(m.tok).forEach(t=>{t.x+=dx;t.y+=dy});m.areas.forEach(a=>{a.x+=dx;a.y+=dy});if(m.env){m.env.w.concat(m.env.d).forEach(q=>{q.a=[q.a[0]+dx,q.a[1]+dy];q.b=[q.b[0]+dx,q.b[1]+dy]});m.env.l.forEach(l=>{l.x+=dx;l.y+=dy});stuffShift(m,x=>x+dx,y=>y+dy,1)}}}
const zLim=z=>{const m=isP()?pS&&pS.map:M();if(!m)return z;const a=Math.min(W/m.w,H/m.h);return clamp(z,a*.4,Math.max(a*12,140/m.g.s))};
function zoomAt(k,px,py){const z=zLim(cam.z*k),wx=px/cam.z+cam.x,wy=py/cam.z+cam.y;cam={z,x:wx-px/z,y:wy-py/z};camMine=true;paint()}
cv.addEventListener("wheel",e=>{e.preventDefault();const p=pos(e);zoomAt(Math.exp(-e.deltaY*(e.ctrlKey?.01:.0015)),p[0],p[1])},{passive:false});
function focusOn(id,force){const m=M(),c=getC(id),t=m&&m.tok[id];if(!c||!t)return;const z=szOf(c),[x,y]=scr(t.x+z/2,t.y+z/2),r=z*m.g.s*cam.z,b=dkBottom();if(r<26&&z<=1){const k=40/(m.g.s*cam.z),wx=cam.x+x/cam.z,wy=cam.y+y/cam.z;cam.z=zLim(cam.z*k);cam.x=wx-W/2/cam.z;cam.y=wy-(H-b)/2/cam.z;paint();return}if(!force&&x>60&&y>60&&x<W-60&&y<H-b)return;cam.x+=(x-W/2)/cam.z;cam.y+=(y-(H-b)/2)/cam.z;paint()}
document.addEventListener("keydown",e=>{const a=document.activeElement;if(e.key==="Escape"){if(!$("dlg").hidden){close_();return}if(here){setHere(false);return}sel=selArea=meas=null;drawUi();return}
  if(RM&&a===cv&&/^Arrow/.test(e.key)){e.preventDefault();rmKey(e.key);return}
  if(a&&/^(INPUT|SELECT|TEXTAREA)$/.test(a.tagName)||isP()||!$("dlg").hidden)return;if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="z"){e.preventDefault();undo();return}
  const D={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key],m=M();if(D&&sel&&m&&m.tok[sel]&&a===cv){e.preventDefault();undoPush();const t=m.tok[sel],c=getC(sel),tn=turnNow();const f={x:t.x,y:t.y};t.x+=D[0];t.y+=D[1];if(tn.id===sel){const k=tn.r+":"+sel;m.mv={k,ft:(m.mv&&m.mv.k===k?m.mv.ft:0)+moveFt(c,f,t)}}save();focusOn(sel);trapStep(c,f,t);drawUi()}
  else if(e.key==="+"||e.key==="=")zoomAt(1.2,W/2,H/2);else if(e.key==="-")zoomAt(.83,W/2,H/2);else if(e.key==="0")fit()});

/* ---------- placing tokens ---------- */
function taken(){const m=M(),S=new Set();creatures().forEach(c=>{const t=m.tok[c.id];if(!t)return;const z=szOf(c);for(let x=Math.floor(t.x);x<t.x+z;x++)for(let y=Math.floor(t.y);y<t.y+z;y++)S.add(x+","+y)});return S}
function place(c,X,Y){const m=M();if(!c.own&&trk)m.enc=trk.enc;const z=szOf(c),n=Math.max(1,Math.ceil(z)),S=taken(),nx=Math.floor((m.w-m.g.ox)/m.g.s+.01),ny=Math.floor((m.h-m.g.oy)/m.g.s+.01),ok=(x,y)=>{if(x<0||y<0||x+n>nx||y+n>ny)return false;for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(S.has((x+i)+","+(y+j)))return false;return true};
  let b=null;const cx0=Math.round(X-n/2),cy0=Math.round(Y-n/2);for(let r=0;r<Math.max(nx,ny)&&!b;r++)for(let dx=-r;dx<=r&&!b;dx++)for(let dy=-r;dy<=r;dy++)if(Math.max(Math.abs(dx),Math.abs(dy))===r&&ok(cx0+dx,cy0+dy)){b=[cx0+dx,cy0+dy];break}
  b=b||[clamp(cx0,0,Math.max(0,nx-n)),clamp(cy0,0,Math.max(0,ny-n))];const t=m.tok[c.id]={x:b[0],y:b[1]};if(c.kind==="mon"&&!m.fogOn&&st.hideNew!==false)t.h=true;return t}
function mid(){const b=W<=760?84:0,m=M(),[x,y]=cell(W/2,(H-b)/2);return [clamp(x,0,(m.w-m.g.ox)/m.g.s),clamp(y,0,(m.h-m.g.oy)/m.g.s)]}
function placeAll(){const m=M(),L=creatures().filter(c=>!m.tok[c.id]&&!(c.kind!=="pc"&&c.max>0&&c.hp<=0));if(!L.length)return;undoPush();const [x,y]=mid(),S=pcSpot();L.filter(c=>c.kind==="pc").forEach(c=>S?place(c,S[0],S[1]):place(c,x,y+3));L.filter(c=>c.kind!=="pc").forEach(c=>place(c,x,y-3));const h=L.filter(c=>m.tok[c.id].h).length;save();drawUi();if(h)toast(h+(h>1?" monsters are":" monster is")+" hidden from your players. Tap one, then Show, or use “Show all”")}

/* ---------- Hit Points and conditions, in the tracker or on the table ---------- */
let lastHp=null;
function hp(id,n,how){const c=getC(id);n=Math.max(0,Math.floor(num(n)));if(!c||!n)return;let txt;if(!c.own){const x=TRK.hp(id,n,how);if(!x)return;lastHp={x};txt=x.txt}
  else{undoPush();const o=M().own.find(q=>q.id===id);let kill=0,fs="";if(how==="heal"){o.hp=Math.min(o.max,o.hp+n);delete o.dead;delete o.ds}else if(how==="temp")o.temp=Math.max(o.temp||0,n);else{const a=Math.min(o.temp||0,n);const left=n-a-o.hp;if(o.kind==="pc"&&!o.dead&&left>=o.max){kill=left;o.dead=true;delete o.ds}else if(FXL.dying(o)){if(n>a)fs=FXL.dsHit(o)?" · dies: 3 failed death saves":" · 1 death save failure, or 2 on a Critical Hit (tap one more ✕)"}else delete o.ds;o.temp=(o.temp||0)-a;o.hp=Math.max(0,o.hp-(n-a))}lastHp={own:true};txt=o.name+(how==="heal"?" heals: ":how==="temp"?": Temporary HP "+o.temp+". ":" takes "+n+": ")+o.hp+" / "+o.max+" HP"+(kill?" · instant death! "+kill+" damage left over":fs?fs:o.dead?" · dead":o.hp<=0?" · down!":"");save()}
  drawUi();toast(txt,"hpUndo")}
let condN=0; // rounds of the next condition, 0 = no limit
function cond(id,k,n){const c=getC(id);if(!c)return;if(!c.own)TRK.cond(id,k,n);else{undoPush();const o=M().own.find(q=>q.id===id);o.cond=o.cond||{};o.cond[k]=!o.cond[k];FXL.cSet(o,k,o.cond[k]?n:0,turnNow().id===id);save()}drawUi()}
/* the DM stops the fight, whoever is still standing; Undo goes back to the same turn */
let endT=null;
function endFight(back){const m=M();if(linked()){TRK.act(back?"endUndo":"endCombat");pull()}
  else if(m){if(back){if(endT&&endT.id===m.id&&!m.turn.r)m.turn=endT.t;endT=null}else{if(!m.turn.r)return;endT={id:m.id,t:m.turn};m.turn={r:0,id:null}}save()}
  const up=creatures().filter(c=>c.kind!=="pc"&&c.kind!=="obj"&&!c.dead&&(!c.max||c.hp>0)).length;drawUi();if(back){$("toast").hidden=true;return}toast("Fight over. "+(up?up+" creature"+(up>1?"s":"")+" still standing. ":"")+"Everybody stays where they are","endFightU")}
function nextTurn(back){const m=M();if(linked()){const w=TRK.act(back?"prev":"next");pull();if(w)twDo(()=>TRK.act(back?"prev":"next"),true);const id=turnNow().id;sel=id&&m&&m.tok[id]?id:null;selArea=null;save();drawUi();if(sel)focusOn(sel);return}
  if(!m)return;const wasO=!back&&m.turn.r?m.own.find(c=>c.id===m.turn.id):null,cE=wasO?FXL.cTick(wasO).map(k=>k+" ("+wasO.name+")"):[];const L=creatures().filter(c=>c.kind!=="obj"),I=L.filter(c=>c.init!=null),O=I.length?I:L;if(!O.length)return;let i=O.findIndex(c=>c.id===m.turn.id);if(!m.turn.r){m.turn={r:1,id:O[0].id}}else{let n=O.length;do{i+=back?-1:1;if(i>=O.length){i=0;m.turn.r++}if(i<0){if(m.turn.r<=1){i=0;break}i=O.length-1;m.turn.r--}}while(--n>0&&(O[i].dead||O[i].kind!=="pc"&&O[i].max>0&&O[i].hp<=0));m.turn.id=O[i].id}
  if(!back){const o=m.own.find(c=>c.id===m.turn.id),z=o?FXL.tick(o):[];z.push(...cE);if(z.length)toast("Ended: "+z.join(", "))}
  sel=m.tok[m.turn.id]?m.turn.id:null;save();drawUi();if(sel)focusOn(sel)}

/* ---------- the Combat Tracker, in a hidden frame (its window: app11.js) ---------- */
let frame=null;
function trkLoad(){if(PV||RM||frame||!st.link)return;frame=document.createElement("iframe");frame.title="Combat Tracker";frame.src="../combat-tracker/?embed=1";const f=frame;frame.onload=()=>{if(frame!==f)return;try{TRK=frame.contentWindow.TRK;if(st.game&&TRK.game)TRK.game(st.game);TRK.on(()=>{pull();tidyTok();drawUi();tellP()});pull();drawUi();tellP()}catch(e){console.error(e);TRK=null}};$("trk").appendChild(frame)}
function trkDrop(){if(frame)frame.remove();frame=null;TRK=trk=null;trkOpen(false)}
function pull(){if(TRK)trk=TRK.state(swE)}
function tidyTok(){if(sel&&!getC(sel))sel=null}
function trkOpen(on){const a=$("app");if(on===a.classList.contains("trkOn"))return;a.classList.toggle("trkOn",on);$("trkBtn").setAttribute("aria-pressed",on);setTimeout(sizeCv,0)}
