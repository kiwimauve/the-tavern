/* ---------- the Combat Tracker, in its own window (the players may be looking at this page), or beside the map when the DM presses Embed ----------
   While that window is open it is THE tracker and the table talks to it. While it is closed, the frame keeps the fight linked; it is
   shown only with Embed. (On a player's device #trk shows the character sheet.) */
let tw=null,twOff=null,twPend=null,twReady=false,twScr=null,twFar=false;
const twOn=()=>!!tw&&!tw.closed;
const twFlush=()=>{try{if(TRK&&TRK.flush)TRK.flush()}catch(e){}};
const twDrop=()=>{if(twOff)try{twOff()}catch(e){}tw=twOff=null;twUi()};
// called by the tracker's window when it is ready, then every second: a reload of either page finds its way back
window.gtTrk=w=>{if(!twReady||PV||RM||!st.link||!w.TRK||tw===w&&TRK===w.TRK)return;
  if(!twOn()||tw===w){twFlush();if(twOff)try{twOff()}catch(e){}if(frame)frame.remove();frame=null;tw=w;TRK=w.TRK;if(st.game&&TRK.game)TRK.game(st.game);
    twOff=TRK.on(()=>{pull();tidyTok();drawUi();tellP()});if(trkEmb())_twOpen(false);pull();tidyTok();drawUi();tellP();twUi();const f=twPend;twPend=null;if(f){f();pull();drawUi()}}};
const _twOpen=trkOpen,_twLoad=trkLoad,_twOut=trkDrop;
trkOpen=on=>{if(on&&!RM){twGo();return}_twOpen(on)};
// something to do or to answer in the tracker: in its window, opened first when it is closed. done = the tracker already has the question on its screen
const trkEmb=()=>!RM&&$("app").classList.contains("trkOn");
function twDo(f,done){if(trkEmb()&&TRK){if(!done)f();return}if(twOn()&&TRK===tw.TRK){if(!done)f();try{tw.focus()}catch(e){}return}twPend=f;twGo()}
trkLoad=()=>{twReady=true;if(PV||RM||!st.link)return;if(twOn()){gtTrk(tw);return}_twLoad()};
trkDrop=()=>{if(twOff){try{twOff()}catch(e){}twOff=null}_twOut();twUi()};
setInterval(()=>{if(tw&&tw.closed){twDrop();if(!RM&&st.link)trkLoad()}},400);
addEventListener("pagehide",()=>{if(twOff)try{twOff()}catch(e){}tw=twOff=null});
/* where to open it: the place it had last time, or all of another screen. Chrome and Edge ask once before they let a site see the other screens. */
const twAsk=()=>"getScreenDetails" in window&&screen.isExtended;
async function twScreens(){try{twScr=await getScreenDetails()}catch(e){twScr=null}return twScr}
// where the players' view is, when it has its own window: never open the tracker over it
function twPv(){if(!pWin||pWin.closed)return null;let v=null;try{v=pWin===true?JSON.parse(localStorage.getItem("gt-pvWin")||"null"):[pWin.screenX,pWin.screenY,pWin.outerWidth,pWin.outerHeight]}catch(e){}return Array.isArray(v)&&v.length===4&&v.every(isFinite)?v:null}
if(PV){let was="";setInterval(()=>{if(document.hidden)return;const p=JSON.stringify([screenX,screenY,outerWidth,outerHeight]);if(p!==was){was=p;try{localStorage.setItem("gt-pvWin",p)}catch(e){}}},1000)}
function twBox(){let p=null;try{p=JSON.parse(localStorage.getItem("gt-trkWin")||"null")}catch(e){}
  const mid=b=>[b[0]+b[2]/2,b[1]+b[3]/2],inB=(b,q)=>q[0]>=b[0]&&q[0]<b[0]+b[2]&&q[1]>=b[1]&&q[1]<b[1]+b[3],bs=s=>[s.left,s.top,s.width,s.height],v=twPv();twFar=false;
  if(p&&!(Array.isArray(p)&&p.length===4&&p.every(isFinite)&&p[2]>=300&&p[3]>=300))p=null;if(p&&v&&inB(v,mid(p)))p=null;
  if(twScr){const cur=twScr.currentScreen,O=twScr.screens.filter(s=>s!==cur&&!(v&&inB(bs(s),mid(v))));
    if(O.length){twFar=true;if(p&&O.some(s=>inB(bs(s),mid(p))))return p;const s=O[0];return [s.availLeft,s.availTop,s.availWidth,s.availHeight-40]}
    if(p&&!inB(bs(cur),mid(p)))p=null}
  if(p)return p;const w=Math.min(900,screen.availWidth-80),h=Math.min(850,screen.availHeight-90);return [Math.max(0,(screen.availLeft||0)+screen.availWidth-w-30),(screen.availTop||0)+30,w,h]}
function twShow(){twFlush();const [x,y,w,h]=twBox().map(Math.round),n=window.open("../combat-tracker/?win=1","tavernTracker",`popup=1,left=${x},top=${y},width=${w},height=${h}`);
  if(!n){toast("Your browser didn't open the window. Try again, or allow pop-ups for this site.","trkWin","Open it");return}
  toast(twFar?"The tracker is in its own window, on your other screen.":matchMedia("(pointer:coarse)").matches?"The tracker is in its own tab. Both stay linked.":"The tracker is in its own window. Drag it to your other screen; it will open there next time.")}
async function twGo(){if(RM||!st.link)return;if(twOn()){try{tw.focus()}catch(e){}return}
  if(twAsk()&&!twScr){let s="prompt";try{s=(await navigator.permissions.query({name:"window-management"})).state}catch(e){}if(s!=="denied")await twScreens()}
  twShow()}
ACT.trkWin=()=>twGo();
ACT.trkShut=()=>{_twOpen(false);twUi()};
// Embed: the panel beside the map. The window, when there is one, gives the fight back to the frame (the timer above sees it closed)
ACT.trkIn=()=>{if(RM||!st.link)return;if(trkEmb()){ACT.trkShut();return}twPend=null;$("toast").hidden=true;if(twOn()){try{tw.TRK.flush()}catch(e){}tw.close()}else trkLoad();_twOpen(true);twUi()};
{const _t=ACT.trk;ACT.trk=()=>{if(RM){_t();return}twPend=null;twGo()}}
function twUi(){const b=$("trkBtn"),t=RM?"Open your character sheet":twOn()?"Show the Combat Tracker's window":"Open the Combat Tracker in its own window, for another screen";if(b.title!==t)b.title=t;if(!RM)b.setAttribute("aria-pressed",twOn());
  const i=$("trkInBtn"),on=trkEmb(),h=!st.link||!!RM,ti=on?"Hide the Combat Tracker":"Show the Combat Tracker beside the map, on this screen";if(i.hidden!==h)i.hidden=h;$("trkWin2").hidden=!!RM;i.setAttribute("aria-pressed",on);if(i.title!==ti){i.title=ti;i.setAttribute("aria-label",ti)}}
document.addEventListener("input",e=>{if(e.target.id==="cdN"){condN=Math.max(0,Math.floor(num(e.target.value)));document.querySelectorAll(".cdP button").forEach(b=>b.setAttribute("aria-pressed",Number(b.dataset.v)===condN))}});
{const _d=drawUi;drawUi=function(){const r=_d.apply(this,arguments);twUi();return r}}
{const _r=rmUi;rmUi=function(){const r=_r.apply(this,arguments);twUi();return r}}
/* the chat (chat.js): the DM with the players of the game in use, or a player with the DM. The text of a new message is not shown on the DM's table: players may be looking at this screen */
const chatL=()=>`💬<span class="lg"> Chat</span>`;
function chatSync(){const b=$("chatBtn");if(!window.Chat)return;const me=GL&&GL.me(),r=RM&&RM.st==="on"&&RM.rec;if(PV||!me){Chat.stop();b.hidden=PV||!!RM}else if(RM){if(r)Chat.start({role:"player",g:r.g,n:r.n,who:r.dm,foot:()=>r.cid?`<p class="mlE" style="padding:4px">Kept in the notes of your character sheet.</p>`:""});else Chat.stop();b.hidden=!r}
  else{if(st.game)Chat.start({role:"dm",g:st.game.g,n:st.game.n,quiet:isP,hush:true});else Chat.stop();b.hidden=false}Chat.badge(b,chatL())}
ACT.chat=()=>Chat.toggle();if(window.Chat)Chat.on(()=>Chat.badge($("chatBtn"),chatL()));
{const _d=drawUi;drawUi=function(){const r=_d.apply(this,arguments);chatSync();return r}}
{const _r=rmUi;rmUi=function(){const r=_r.apply(this,arguments);chatSync();return r}}
{const _g=gDraw;gDraw=function(){const r=_g.apply(this,arguments);chatSync();return r}}
{const _x=rmExit;rmExit=function(){const r=_x.apply(this,arguments);chatSync();return r}}
