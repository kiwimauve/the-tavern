/* ---------- the panel over the map (options of a tool, card of what is chosen): it can be dragged, folded, and never hides what was just chosen ---------- */
const DK=(()=>{try{return JSON.parse(localStorage.getItem("gt-dock"))||{}}catch(e){return {}}})();let dkFold=false,dkSel="",dkG=null;
const dkSave=()=>{try{localStorage.setItem("gt-dock",JSON.stringify(DK))}catch(e){}};
const dkOn=()=>!($("opt").hidden&&$("card").hidden);
function dkBox(){if(!dkOn())return null;const s=cv.getBoundingClientRect(),L=[$("dockGrip"),$("opt"),$("card")].filter(e=>e.offsetHeight).map(e=>e.getBoundingClientRect());if(!L.length)return null;return {l:Math.min(...L.map(r=>r.left))-s.left,r:Math.max(...L.map(r=>r.right))-s.left,t:Math.min(...L.map(r=>r.top))-s.top,b:Math.max(...L.map(r=>r.bottom))-s.top}}
/* how much of the bottom of the map the panel takes: nothing once it was moved to the top */
const dkBottom=()=>{const b=dkBox(),d=W<=760?80:20;return !b||DK.top||b.b<H*.6?d:Math.max(d,H-b.t+16)};
function dkPlace(){const d=$("dock"),base=W<=760?76:10;d.classList.toggle("top",!!DK.top);d.style.transform="";const y=Math.max(DK.top?$("prep").hidden?8:$("prep").offsetHeight+16:base,num(DK.y));d.style.top=DK.top?y+"px":"auto";d.style.bottom=DK.top?"auto":`calc(${y}px + env(safe-area-inset-bottom))`;let b=dkBox();if(!b)return;
  /* a tall card must stay on the screen, whatever the place that was chosen */
  if(DK.top&&b.b>H-base+4)d.style.top=Math.max(8,y-(b.b-H+base))+"px";else if(!DK.top&&b.t<8)d.style.bottom=Math.max(base,y-(8-b.t))+"px";
  const x=clamp(num(DK.x),8-b.l,Math.max(8-b.l,W-8-b.r));d.style.transform=x?`translateX(${x}px)`:""}
function dkDraw(){const g=$("dockGrip"),on=dkOn();g.hidden=!on;$("dock").classList.toggle("folded",on&&dkFold);$("dkF").textContent=dkFold?"Show":"Hide";$("dkF").setAttribute("aria-expanded",String(!dkFold));if(on&&!dkG)dkPlace()}
/* what was just chosen is brought out from under the panel */
function dkSee(){const m=M(),k=sel||selE&&selE.id||"";if(k===dkSel||drag)return;dkSel=k;if(!k||!m)return;if(dkFold){dkFold=false;dkDraw()}let x,y,h=1;
  if(sel){const t=m.tok[sel],c=getC(sel);if(!t||!c)return;h=szOf(c);x=t.x+h/2;y=t.y+h/2}else{const q=(ENV(m)[selE.t]||[]).find(o=>o.id===selE.id);if(!q)return;if(q.a){x=(q.a[0]+q.b[0])/2;y=(q.a[1]+q.b[1])/2}else if(q.w){h=q.h;x=q.x+q.w/2;y=q.y+q.h/2}else{x=q.x;y=q.y}}
  const b=dkBox();if(!b)return;const [X,Y]=scr(x,y),r=Math.min(h*m.g.s*cam.z/2+14,H/5);if(X+r<b.l||X-r>b.r||Y+r<b.t||Y-r>b.b)return;const up=b.t>=H-b.b,to=up?Math.max(b.t-r-6,Math.min(b.t/2,r+6)):Math.min(b.b+r+6,H-Math.min((H-b.b)/2,r+6));cam.y+=(Y-to)/cam.z;camMine=true;paint()}
{const g=$("dockGrip");g.addEventListener("pointerdown",e=>{if(e.target.closest("button"))return;e.preventDefault();g.setPointerCapture(e.pointerId);const b=dkBox();dkG={x:e.clientX,y:e.clientY,b,dx:0,dy:0};$("dock").classList.add("moving")});
  g.addEventListener("pointermove",e=>{if(!dkG)return;const b=dkG.b,base=W<=760?76:10;dkG.dx=clamp(e.clientX-dkG.x,8-b.l,W-8-b.r);dkG.dy=clamp(e.clientY-dkG.y,8-b.t,Math.max(8-b.t,H-base-b.b));const m=/translateX\((-?[\d.]+)/.exec(dkG.t0??(dkG.t0=$("dock").style.transform));$("dock").style.transform=`translate(${(m?+m[1]:0)+dkG.dx}px,${dkG.dy}px)`});
  const end=()=>{if(!dkG)return;const {b,dx,dy,t0}=dkG,m=/translateX\((-?[\d.]+)/.exec(t0||"");dkG=null;$("dock").classList.remove("moving");if(Math.abs(dx)+Math.abs(dy)>3){const t=b.t+dy,q=b.b+dy;DK.top=(t+q)/2<H/2;DK.y=Math.round(DK.top?t:H-q);DK.x=Math.round((m?+m[1]:0)+dx);dkSave()}dkPlace()};
  g.addEventListener("pointerup",end);g.addEventListener("pointercancel",end);g.addEventListener("dblclick",e=>{if(e.target.closest("button"))return;DK.x=DK.y=0;DK.top=false;dkSave();dkPlace()});
  g.addEventListener("keydown",e=>{if(e.target!==g||!/^Arrow(Up|Down)$/.test(e.key))return;e.preventDefault();DK.top=e.key==="ArrowUp";DK.y=0;dkSave();dkPlace()});
  addEventListener("resize",()=>setTimeout(()=>{if(!PV&&!RM)dkPlace()},60));$("dock").addEventListener("toggle",()=>dkPlace(),true)}
ACT.dkFold=()=>{dkFold=!dkFold;dkDraw()};
