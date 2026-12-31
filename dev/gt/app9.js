/* ---------- preparing a map while the players stay on another one ----------
   st.live = the map the players see (their own window, the players' view here, the online game); "-" = none. It changes only with "Show to players".
   While the DM has another map open, whatever concerns the players is done with the live map put in place for a moment (swapIn / swapOut):
   its fog (LF), its encounter of the Combat Tracker (st.liveEnc) and st.cur. m.enc = the encounter that goes with a map. */
let LF=null,swQ=false,swE="",hereSw=null;const LS={k:"",s:null};
const prepping=()=>!!st.live&&st.live!==st.cur&&!RM&&!PV,liveM=()=>prepping()?st.maps.find(m=>m.id===st.live)||null:null;
const newFog=()=>{const c=document.createElement("canvas");return {c,x:c.getContext("2d",{willReadFrequently:true}),bits:null,for:""}},fogNow=()=>({c:fogC,x:fogX,bits:fogBits,for:fogFor}),fogSet=F=>{fogC=F.c;fogX=F.x;fogBits=F.bits;fogFor=F.for};
function swapIn(){const L=liveM(),o={cur:st.cur,f:fogNow(),trk,e:swE};fogSet(LF&&LF.for===L.id?LF:newFog());st.cur=L.id;swE=st.liveEnc||"";if(TRK)trk=TRK.state(swE);return o}
function swapOut(o){if(fogFor)LF=fogNow();fogSet(o.f);st.cur=o.cur;trk=o.trk;swE=o.e}
function withLive(fn){const o=swapIn(),q=swQ;swQ=true;try{return fn()}finally{swQ=q;swapOut(o)}}
const inLive=fn=>liveM()?withLive(fn):fn();
/* what the players see of the live map: worked out again only when something of it changed */
function liveScene(L){const k=JSON.stringify([L,TRK?TRK.state(st.liveEnc||""):0,st.names,st.dv,!!(LF&&LF.bits)]);if(k!==LS.k){LS.s=withLive(()=>scene());if(LS.s)LS.s.meas=null;LS.k=k}return LS.s}
async function lfLoad(){const m=liveM();LS.k="";if(!m){LF=null;return}const F=newFog(),s=Math.min(1,1200/Math.max(m.w,m.h));F.for=m.id;F.c.width=Math.max(1,Math.round(m.w*s));F.c.height=Math.max(1,Math.round(m.h*s));let f=await kGet("fog:"+m.id);if(!f||f.v<m.fogV){const r=await cloudFog(m);if(r)f=r}
  if(f&&f.d)await new Promise(ok=>{const i=new Image();i.onload=()=>{F.x.drawImage(i,0,0,F.c.width,F.c.height);ok()};i.onerror=ok;i.src=f.d});else if(m.fogOn){F.x.fillStyle="#000";F.x.fillRect(0,0,F.c.width,F.c.height)}
  F.bits=F.x.getImageData(0,0,F.c.width,F.c.height).data;if(liveM()!==m)return;LF=F;LS.k="";tellFog();tellP()}
/* the encounter that goes with a map: the one whose creatures are on it */
const encOf=m=>{if(m&&linked()&&trk.list.some(c=>m.tok[c.id]))m.enc=trk.enc};
function encGo(id){if(!id||!TRK||!trk||trk.enc===id||!trk.encs.some(e=>e.id===id))return;TRK.pick(id);pull()}
function openMap(id){{const t=st.maps.find(m=>m.id===id);if(t&&gOther(t)){gUse(st.games.find(x=>x.g===t.game),id);return}}if(st.cur==="-"&&!liveM())st.live=id;/* the first map of a game goes straight to its players */const was=M(),a=was&&st.cur===was.id?was:null;encOf(a);if(st.maps.length===1||!st.live||st.live!=="-"&&!st.maps.some(m=>m.id===st.live))st.live=a&&st.maps.length>1?a.id:id;
  if(a&&a.id===st.live&&id!==a.id){st.liveEnc=trk?trk.enc:st.liveEnc||"";LF=fogFor===a.id?fogNow():null;fogSet(newFog())}
  st.cur=id;sel=selArea=selE=meas=null;const m=M();encGo(id===st.live&&st.liveEnc||m&&m.enc);if(id===st.live)LF=null;LS.k="";fogLoad();if(liveM()&&!(LF&&LF.bits))lfLoad();fit();save();close_();drawUi()}
function showLive(){const m=M();if(!m)return;if(st.game&&!m.game)m.game=st.game.g;st.live=st.cur;st.liveEnc="";LF=null;LS.k="";save();tellFog();drawUi();toast("Your players now see “"+m.name+"”")}
/* after the state came from the account, or at the start */
function liveBoot(){if(!st.live)st.live=st.cur;LF=null;LS.k="";if(liveM())lfLoad()}
function prepDraw(m){const p=$("prep"),L=liveM(),on=!!m&&prepping();if(p.hidden===on){p.hidden=!on;dkPlace()}setTimeout(()=>{$("toast").style.marginTop=$("prep").hidden?"":$("prep").offsetHeight+8+"px"},0);if(on)setHTML(p,`<span><b>Only you see this map.</b> ${L?"Your players are on “"+esc(L.name)+"”.":"Your players see no map."}</span><span class="row" style="flex-wrap:nowrap">${L?bt("mapOpen",L.id,"Back"):""}${bt("showLive","","Show to players",undefined,'class="btn-accent"')}</span>`)}
ACT.showLive=()=>showLive();
