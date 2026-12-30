/* ---------- the grid already drawn on a picture ----------
   Lines that repeat: for each column (and each row) how much it stands out from its neighbours, on average along the whole picture, then the period and the start that catch the most of it.
   Both directions must agree on the size of a square. Gives {s,ox,oy,n} in pixels of the map, or null when the picture has no clear grid. */
function gridSig(im,off){const k=Math.min(1,2000/Math.max(im.naturalWidth,im.naturalHeight)),w=Math.round(im.naturalWidth*k),h=Math.round(im.naturalHeight*k),c=document.createElement("canvas");c.width=w;c.height=h;const x=c.getContext("2d",{willReadFrequently:true});x.drawImage(im,0,0,w,h);const d=x.getImageData(0,0,w,h).data,G=new Float32Array(w*h);for(let i=0,j=0;i<G.length;i++,j+=4)G[i]=d[j]*.3+d[j+1]*.59+d[j+2]*.11;
  const make=o=>{const X=new Float32Array(w),Y=new Float32Array(h),cl=v=>v>16?16:v<-16?-16:v;for(let y=0;y<h;y++){const r=y*w;for(let q=o;q<w-o;q++)X[q]+=cl((G[r+q-o]+G[r+q+o])/2-G[r+q])}for(let y=o;y<h-o;y++){const r=y*w,a=r-o*w,b=r+o*w;let t=0;for(let q=0;q<w;q++)t+=cl((G[a+q]+G[b+q])/2-G[r+q]);Y[y]=t}for(let q=0;q<w;q++)X[q]/=h;for(let y=0;y<h;y++)Y[y]/=w;return [X,Y]};
  return {k,w,h,sig:off.map(make)}}
function gridComb(A,p){const n=A.length,N=Math.floor((n-2)/p);let best=-1e9,at=0;if(N<3)return {r:0,o:0,N};const st=p>60?.5:.34;for(let o=0;o<p;o+=st){let t=0,m=0;for(let x=o;x<n-1;x+=p){const i=x|0,f=x-i;t+=A[i]*(1-f)+A[i+1]*f;m++}t/=m;if(t>best){best=t;at=o}}return {r:best,o:at,N}}
function gridFind(im,near){const g=gridSig(im,[3,6]);let B=null;
  g.sig.forEach(([X0,Y0])=>[1,-1].forEach(sg=>{const prep=S=>{const n=S.length,A=new Float32Array(n);for(let i=1;i<n-1;i++)A[i]=sg*(S[i]*.5+(S[i-1]+S[i+1])*.25);const q=Float32Array.from(A).sort(),cap=q[Math.floor(n*.995)]*1.5+.5,mu=A.reduce((a,b)=>a+b,0)/n;let sd=0;for(let i=0;i<n;i++){A[i]=Math.max(-1,Math.min(cap,A[i]-mu));sd+=A[i]*A[i]}return [A,Math.sqrt(sd/n)||1]};
    const [X,sx]=prep(X0),[Y,sy]=prep(Y0),lo=near?near*g.k*.9:14,hi=near?near*g.k*1.1:Math.min(g.w,g.h)/4,L=Math.max(g.w,g.h),
      val=p=>{const a=gridComb(X,p),b=gridComb(Y,p),za=a.r/sx*Math.sqrt(a.N),zb=b.r/sy*Math.sqrt(b.N);return {p,a,b,za,zb,z:Math.min(za,zb)*.7+(za+zb)*.15,amp:Math.min(a.r,b.r)}};
    let top=null;for(let p=lo;p<=hi;p+=Math.max(.01,p*.8/L)){const v=val(p);if(!top||v.z>top.z)top=v}
    if(!top)return;const c=top.p;for(let i=-12;i<=12;i++){const v=val(c+i*c*.1/L);if(v.z>top.z)top=v}
    if(!B||top.z>B.z)B=top}));
  if(!B||B.amp<(near?.25:.5)||Math.min(B.za,B.zb)<(near?4:9))return gridFind.last=B,null;gridFind.last=B;
  return {s:B.p/g.k,ox:(B.a.o+.5)/g.k,oy:(B.b.o+.5)/g.k,z:B.z}}
/* the picture's grid takes the place of ours */
function gridUse(m,q){undoGrid(m);const k=m.w/IMG[m.img].naturalWidth;let s=q.s*k,ox=q.ox*k,oy=q.oy*k;const n=Math.round(m.w/s),edge=v=>Math.min(v%s,s-v%s)<Math.max(2,s*.03);if(Math.abs(m.w/s-n)<.08&&edge(ox)){s=m.w/n;ox=0;if(edge(oy))oy=0}regrid(m,s,ox,oy);go.n=0;save();drawUi()}
let gUn=null;function undoGrid(m){gUn={id:m.id,g:{...m.g}}}
function gridAuto(m,near){const e=mapImg(m);if(!e||!e.naturalWidth)return null;try{return gridFind(e,near)}catch(x){console.error(x);return null}}
Object.assign(ACT,{
  gFind(){const m=M();toast("Looking for the grid of your map…");setTimeout(()=>{const q=gridAuto(m);if(!q){toast("No clear grid found in this picture. Draw a box over a few squares instead");return}gridUse(m,q);toast("Grid found: "+Math.round(m.w/m.g.s*10)/10+" × "+Math.round(m.h/m.g.s*10)/10+" squares. Check a few corners","gBack","Undo")},60)},
  gBack(){const u=gUn,m=M();gUn=null;$("toast").hidden=true;if(!u||!m||u.id!==m.id)return;regrid(m,u.g.s,u.g.ox,u.g.oy);save();drawUi()},
  gNudge(v){const m=M(),[x,y]=v.split(",").map(Number),u=Math.max(1,m.g.s*.02);m.g.ox+=x*u;m.g.oy+=y*u;gridNorm(m);save();drawUi()},
  gFine(v){const m=M(),s=m.g.s*(1+num(v)*.0025);regrid(m,s,m.g.ox,m.g.oy);save();drawUi()}});
document.addEventListener("toggle",e=>{if(e.target.id==="gFineD")go.fine=e.target.open},true);
