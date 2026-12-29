from lib2 import *
m=M(36,24,23); R=m.r; x,y=m.grid()
way=[(-2,15.5),(4,14.6),(8.5,11.2),(13,9.9),(17,11.8),(22,12.1),(27,10.4),(30.5,7.4),(34,6.6),(39,6.2)]
sp=m.path_sdf(way,4.2)+(m.noise(2.4,5)-.5)*1.7+(m.noise(.6,3)-.5)*.35
camp=m.sdf(lambda c:c.drawPath(oval(11.5,7.2,2.7,2.1),F('#ffffff')))+(m.noise(1.8,4)-.5)*1.1; sp=np.minimum(sp,camp)
# the void: south-east of the ledge, with a crack across the road
void=m.sdf(lambda c:c.drawPath(poly([(17.1,30),(17.3,19),(18.5,15.6),(22.5,15.2),(27,14),(31.5,10.8),(39,9.6),(39,30)]),F('#ffffff')))
crack=m.path_sdf([(20.2,17),(19.7,13.5),(20.6,10),(19.9,6.5),(21.2,2.5),(20.6,-2)],2.5); void=np.minimum(void,crack)+(m.noise(1.7,5)-.5)*1.5
low=(sm(-1.5,1.5,(y-15)+(x-17)*.0))*(x>16)  # no cliff on the void's side
e=lambda k:(m.noise(1.9,5)-.5)*k
H=np.zeros_like(x)
for i,(d,w) in enumerate(((0,.55),(1.9,.6),(4.2,.7),(7,.8))): H+=sm(d,d+w,sp+(e(1.5) if i else 0))
side=np.clip((void-0)/1.2,0,1); south=sm(-.2,.6,y-np.interp(x,[a for a,_ in way],[b for _,b in way]))*sm(15.2,19.6,x+(m.noise(2.6,5)-.5)*7); H*=1-south*sm(3.2,1.2,void)*1.0
nz=m.noise(1.2,6,.6); T=H+nz*.28*sm(.05,.5,H)
rk=m.rockf(('#4f4a46','#68625b','#7f786e','#9b9385')); gr=m.dirt(('#6f675a','#857b6a','#9a8f7b','#ada18b')); m.a=gr
m.mix(rk,sm(.04,.3,H)); gy,gx=np.gradient(cv2.GaussianBlur(H,(0,0),3)); steep=np.clip(np.hypot(gx,gy)*C*.9,0,1); m.shade(1-.38*steep); rl=relief(T,.62,2.6); m.shade(1+np.where(rl>0,.7*rl,.6*rl)); m.shade(1-.62*cast(H,1.1,7))
# grass and snow on the flat parts
flat=(1-steep); m.mix(m.grass(('#5d6640','#727b4a','#868c57','#9a9d68')),.75*flat*sm(.55,.72,m.noise(1.6,4))*sm(.6,-.2,np.abs(H-.5))*sm(.0,.5,void)*sm(-1.2,-.3,sp+.6)); sn=flat*sm(.42,.6,m.noise(2.2,5)+(H-1.6)*.22)*sm(1.2,1.9,H+m.noise(1,3)*.4); s0=cv2.GaussianBlur(sn,(0,0),2); snow=m.ramp(m.noise(1.5,4),('#dbe3ea','#e6edf2','#f3f7f9')); m.mix(snow*(1+.13*relief(nz,1,7))[...,None],s0); m.shade(1+.5*relief(s0,.05,2))
# the void
dp=np.clip(-void/3.4,0,1); deep=m.rockf(('#2f3238','#41464d','#565b61','#6d7175')); st=np.exp(-((((-void+(m.noise(.8,4)-.5)*.5)%0.75)-.05)/.09)**2); f=deep*(1.05-1.0*sm(0,.75,dp))[...,None]*(1-.35*st)[...,None]; mist=m.noise(4,4); f=f*(1-.6*sm(.3,1,dp))[...,None]+rgb('#8fa3b3')*(.42*sm(.25,1,dp)*(.45+.55*mist))[...,None]; m.mix(f,sm(.02,-.04,void)); m.shade(1-.55*np.exp(-((void+.05)/.07)**2)); m.shade(1+.3*np.exp(-((void-.1)/.07)**2)); m.shade(1-.5*sm(-.02,-.1,void)*np.clip(roll((void>0).astype(np.float32),.5,.6),0,1)*sm(-1.4,-.2,void))
rut=np.exp(-((np.abs(m.path_sdf(way,.02))-.42)/.09)**2)*sm(.1,.8,void)*(sp<-.2); m.shade(1-.13*rut)
P=lambda A,u,v:float(A[min(m.H-1,max(0,int(v*C))),min(m.W-1,max(0,int(u*C)))])
m.contour(cv2.GaussianBlur(H,(0,0),4)-.62,.16,4); cv=m.canvas(); tufts(m,lambda u,v:P(steep,u,v)<.15 and P(H,u,v)<1.2 and P(void,u,v)>.4 and P(m_n,u,v)>.55,1500,('#5d6640','#8b9058','#b3b078'),.15) if False else None
for _ in range(900):
    u,v=R.random()*36,R.random()*24; h,s,vo=P(H,u,v),P(sp,u,v),P(void,u,v)
    if vo<.35: continue
    if -.55<s<.05 and h<.3: rock(m,u,v,R.choice([.08,.1,.14,.2,.3]),R.choice(['#8a8378','#77716a','#9b9385']))
    elif s<-.6 and R.random()<.13: rock(m,u,v,R.uniform(.04,.1),'#9b9385')
    elif h>1.1 and P(steep,u,v)<.2 and R.random()<.05: rock(m,u,v,R.uniform(.25,.7),'#827c74',1)
for u,v,r in ((6.3,13.9,.75),(15.3,12.6,.62),(24.6,10.9,.55),(33.3,8.4,.6),(25.4,12.9,.45),(2.2,17.2,.5),(29.3,9.9,.4)): rock(m,u,v,r,'#85807a')
T_=[]
for _ in range(2600):
    u,v=R.random()*37-.5,R.random()*25-.5; h=P(H,u,v); r=R.uniform(.55,1.05)
    if len(T_)<46 and P(void,u,v)>r*.9 and P(sp,u,v)>r*.8 and P(steep,u,v)<.35 and all(math.hypot(u-a,v-b)>(r+c)*.72 for a,b,c,_ in T_): T_.append((u,v,r,h))
for u,v,r,h in sorted(T_,key=lambda t:t[1]): pine(m,u,v,r,1 if h>1.4 else R.choice([0,.5]))
# rope bridge over the crack: x 18 to 23, y 11 to 13
bx,by,bw,bh=18,11,4,2
shadow(cv,rect(bx,by+.2,bw,bh-.4),.5,.8,.2,150); n=18
for i in range(n):
    if i in (7,12): continue
    u=bx+.1+i*(bw-.2)/n; sag=.05*math.sin(i/n*3.14); z=rect(u,by+.22+R.uniform(-.05,.05)+sag,(bw-.2)/n-.03,bh-.44+R.uniform(-.06,.06),.02); c=lit('#93703f',R.uniform(-.2,.15)); cv.drawPath(z,F(c)); cv.drawPath(z,S('#23160b',.022)); cv.drawLine(u+.08,by+.4,u+.08,by+bh-.4,S(lit(c,-.3),.012,130))
for yy,s in ((by+.12,-1),(by+bh-.12,1)):
    k=spline([(bx-.2,yy),(bx+bw/2,yy-s*.14),(bx+bw+.2,yy)]); cv.drawPath(k,S('#23160b',.1)); cv.drawPath(k,S('#c9ad76',.06))
    for xx in (bx-.2,bx+bw+.2): shadow(cv,oval(xx,yy,.17),.1,.13,.05,160); cv.drawPath(oval(xx,yy,.17),F('#7a5531')); cv.drawPath(oval(xx-.03,yy-.03,.1),F('#b58a58')); cv.drawPath(oval(xx,yy,.17),S('#23160b',.03))
fire(m,11.6,7.2,.42); tent(m,9.7,6.6,.5,'#9c8a62'); tent(m,13.6,6.4,2.5,'#7d8a72'); log(m,11.3,8.5,1.2,.1,.14); crate(m,12.8,8.1,.55,.3); sack(m,13.4,8.2); bones(m,27.4,11.4,1.2,.75)
m.save('Passage montagneux 36x24',.14,.985)
