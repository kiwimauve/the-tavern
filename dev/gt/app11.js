/* ---------- the Combat Tracker in its own window, on another screen when there is one ----------
   While that window is open it is THE tracker: the frame beside the map is removed and the table talks to the window. */
let tw=null,twOff=null,twReady=false,twScr=null;
const twOn=()=>!!tw&&!tw.closed;
const twFlush=()=>{try{if(TRK&&TRK.flush)TRK.flush()}catch(e){}};
const twDrop=()=>{if(twOff)try{twOff()}catch(e){}tw=twOff=null;twUi()};
// called by the tracker's window when it is ready, then every second: a reload of either page finds its way back
window.gtTrk=w=>{if(!twReady||PV||RM||!st.link||!w.TRK||tw===w&&TRK===w.TRK)return;
  if(!twOn()||tw===w){twFlush();if(twOff)try{twOff()}catch(e){}if(frame)frame.remove();frame=null;tw=w;TRK=w.TRK;
    twOff=TRK.on(()=>{pull();tidyTok();drawUi();tellP()});if($("app").classList.contains("trkOn"))_twOpen(false);pull();tidyTok();drawUi();tellP();twUi()}};
const _twOpen=trkOpen,_twLoad=trkLoad,_twOut=trkDrop;
trkOpen=on=>{if(on&&!RM&&twOn()){try{tw.focus()}catch(e){}return}_twOpen(on)};
trkLoad=()=>{twReady=true;if(PV||RM||!st.link)return;if(twOn()){gtTrk(tw);return}_twLoad()};
trkDrop=()=>{if(twOff){try{twOff()}catch(e){}twOff=null}_twOut();twUi()};
setInterval(()=>{if(tw&&tw.closed){twDrop();if(!RM&&st.link)trkLoad()}},400);
addEventListener("pagehide",()=>{if(twOff)try{twOff()}catch(e){}tw=twOff=null});
/* where to open it: the place it had last time, or all of another screen. Chrome and Edge ask once before they let a site see the other screens. */
const twAsk=()=>"getScreenDetails" in window&&screen.isExtended;
async function twScreens(){try{twScr=await getScreenDetails()}catch(e){twScr=null}return twScr}
function twBox(){let p=null;try{p=JSON.parse(localStorage.getItem("gt-trkWin")||"null")}catch(e){}const inS=(s,x,y)=>x>=s.left-20&&x<s.left+s.width&&y>=s.top-20&&y<s.top+s.height;
  if(p&&!(Array.isArray(p)&&p.length===4&&p.every(isFinite)&&p[2]>=300&&p[3]>=300))p=null;
  if(twScr){const cur=twScr.currentScreen,O=twScr.screens.filter(s=>s!==cur);if(O.length){if(p&&O.some(s=>inS(s,p[0],p[1])))return p;
    let q=null;try{if(pWin&&pWin.closed===false)q=[pWin.screenX+60,pWin.screenY+60]}catch(e){}const s=O.find(s=>!q||!inS(s,q[0],q[1]))||O[0];return [s.availLeft,s.availTop,s.availWidth,s.availHeight-40]}}
  if(p)return p;const w=Math.min(900,screen.availWidth-80),h=Math.min(850,screen.availHeight-90);return [Math.max(0,(screen.availLeft||0)+screen.availWidth-w-30),(screen.availTop||0)+30,w,h]}
function twShow(){twFlush();const [x,y,w,h]=twBox().map(Math.round),n=window.open("../combat-tracker/?win=1","tavernTracker",`popup=1,left=${x},top=${y},width=${w},height=${h}`);
  if(!n){toast("Your browser didn't open the window. Try again, or allow pop-ups for this site.","trkWin","Open it");return}
  const two=twScr&&twScr.screens.length>1;toast(two?"The tracker is in its own window, on your other screen.":matchMedia("(pointer:coarse)").matches?"The tracker is in its own tab. Both stay linked.":"The tracker is in its own window. Drag it to your other screen; it will open there next time.")}
Object.assign(ACT,{async trkWin(){if(RM||!st.link)return;if(twOn()){const w=tw;try{w.TRK.flush()}catch(e){}w.close();return}
  if(twAsk()&&!twScr){let s="prompt";try{s=(await navigator.permissions.query({name:"window-management"})).state}catch(e){}if(s!=="denied")await twScreens()}
  twShow()}});
{const _t=ACT.trk;ACT.trk=()=>{if(!RM&&twOn()){trkOpen(true);return}_t()}}
function twUi(){const b=$("trkWinBtn"),on=twOn(),t=on?"Put the Combat Tracker back beside the map":"Open the Combat Tracker in its own window, for another screen";if(!b)return;const hide=!st.link||!!RM;if(b.hidden!==hide)b.hidden=hide;$("trkWin2").hidden=!!RM;
  if(b.title!==t){b.title=t;b.setAttribute("aria-label",t);b.setAttribute("aria-pressed",on);$("trkBtn").title=on?"Show the Combat Tracker's window":"Open the Combat Tracker beside the map"}}
{const _d=drawUi;drawUi=function(){const r=_d.apply(this,arguments);twUi();return r}}
{const _r=rmUi;rmUi=function(){const r=_r.apply(this,arguments);twUi();return r}}
