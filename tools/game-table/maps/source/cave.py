from lib2 import *
m=M(36,28,37); R=m.r; x,y=m.grid(); W_='#ffffff'
rooms=[(6.5,22.5,4,3),(15.5,20,3.6,3),(8,12,4.6,3.6),(6.3,4.8,3.6,2.4),(19,11.5,3.4,2.8),(28.5,6.8,5.6,4.4),(28.3,20.8,4.6,3.8),(17.3,3.8,3,2),(33,14.3,1.6,1.3)]
tun=[([(5,30),(5.6,26),(6.5,23)],2.4),([(9.5,22.5),(13,21.5)],2),([(6,20),(5.4,16.5),(7.5,14)],1.7),([(16.2,18),(17.8,15.5),(18.8,13)],1.8),([(7,9),(5.8,7),(6,5.5)],1.6),([(9,4.5),(12.3,2.7),(15,3.6)],1.5),([(18.2,5.2),(19.7,7.4),(19,9.5)],1.4),([(21.8,11.5),(24,10),(25.5,8.6)],1.9),([(18.5,20.6),(21.5,22.2),(24.5,21.3)],2),([(29.5,17.5),(31.2,15.8),(33,14.4)],1.3),([(33.2,13.2),(33,11.5),(31.5,10)],1.1)]
def f(c): [c.drawPath(oval(*r),F(W_)) for r in rooms]; [c.drawPath(spline(p),S(W_,w)) for p,w in tun]
fl=m.sdf(f)+(m.noise(2.2,5)-.5)*1.5+(m.noise(.6,3)-.5)*.4
rk=m.rockf(('#4a4540','#5e5851','#736c62','#8a8276')); m.a=rk*.98; n=m.noise(1.2,5); cr=np.exp(-((m.noise(1.5,3)-.5)/.013)**2)*.35; m.shade(1-cr); m.mix(m.dirt(('#5a5145','#6b6152','#7d7260','#8e826d')),.55*sm(.45,.65,m.noise(2.4,4)))
P=lambda A,u,v:float(A[min(m.H-1,max(0,int(v*C))),min(m.W-1,max(0,int(u*C)))])
# lake in the north-east room, stream towards the crack
lk=np.minimum(m.sdf(lambda c:c.drawPath(oval(30,5.6,3.5,2.6),F(W_))),m.path_sdf([(27.6,7.2),(25.7,11.2),(24,14.6),(22.6,16.8)],.01)+9)+(m.noise(1.4,4)-.5)*1.0
m.shade(1-.3*sm(.7,0,lk)); wt=m.water(sm(0,-2,lk),('#4f9a98','#2b7485','#1b566e','#123f57')); m.mix(wt,sm(.03,-.04,lk)); m.shade(1-.5*np.exp(-((lk-.02)/.06)**2)); m.mix(np.full_like(m.a,210),.35*np.exp(-((lk+.12)/.03)**2))
# the crack in the middle room of the south-east
ck=m.path_sdf([(25.2,15.6),(26.6,18.6),(26.9,21.5),(26.3,25.8)],1.5)+(m.noise(.9,4)-.5)*.8; dp=sm(0,-.75,ck); m.mix(m.rockf(('#1c1a1c','#2a272a','#3a3638','#4c474a'))*(1-.92*dp)[...,None],sm(.02,-.03,ck)); m.shade(1-.5*np.exp(-((ck+.03)/.06)**2)); m.shade(1+.3*np.exp(-((ck-.08)/.05)**2))
# walls
wl=sm(-.02,.04,fl); H=sm(0,.35,fl)+.25*n*sm(.1,.6,fl); m.shade(1-.72*cv2.GaussianBlur(np.clip(roll(sm(-.05,.05,fl),.42,.5),0,1),(0,0),14)*(1-wl)); m.shade(1-.4*sm(-1.2,0,fl)*(1-wl))
top=m.rockf(('#1d1b1d','#272426','#332f30','#423d3c')); top*=(1.55-1.1*sm(.1,1.5,fl))[...,None]; top=np.clip(top*(1+.9*relief(H,.5,2.5))[...,None],0,255); m.mix(top,wl); m.shade(1-.85*np.exp(-((fl-.0)/.035)**2)); m.mix(np.full_like(m.a,150),.35*np.exp(-((fl-.1)/.045)**2)*(m.noise(.5,2)>.35))
m.contour(fl-.28); cv=m.canvas(); FL=lambda u,v:P(fl,u,v)<-.3 and P(lk,u,v)>.25 and P(ck,u,v)>.25
for _ in range(1500):
    u,v=R.random()*36,R.random()*28; d=P(fl,u,v)
    if FL(u,v) and (d>-.75 or R.random()<.12): rock(m,u,v,R.choice([.05,.07,.1,.13,.2]),R.choice(['#6d665c','#7a7268','#5c564f']))
    elif -.5<P(lk,u,v)<.15 and d<-.3 and R.random()<.3: rock(m,u,v,R.uniform(.1,.24),'#5c5a58')
pts=[]
def spread(n,rr,cond,fn,gap=.35):
    k=0
    for _ in range(n*60):
        u,v,r=R.random()*36,R.random()*28,R.uniform(*rr)
        if cond(u,v,r) and all(math.hypot(u-a,v-b)>r+c+gap for a,b,c in pts): pts.append((u,v,r)); fn(u,v,r); k+=1
        if k>=n:break
pts+=[(6.5,22.8,1.5),(8,12.5,1.6),(28.5,21.3,1.2),(5.9,4.6,1.3)]
spread(46,(.2,.5),lambda u,v,r:FL(u,v) and -1.5<P(fl,u,v)<-r*.8-.15 and P(ck,u,v)>r+.2,lambda u,v,r:stalag(m,u,v,r,R.choice(['#7d7468','#8a8072','#6f675d'])))
# mushroom room (west), camp at the entrance, treasure room, lair with bones
for u,v,r in ((6.2,11.2,.42),(6.9,11.9,.26),(5.7,12.1,.22),(9.8,13.6,.36),(10.5,13,.2),(9.2,14.1,.2),(10.4,10.4,.3),(9.7,9.9,.18),(5.2,13.7,.24)): shroom(m,u,v,r,R.choice(['#3f8f8a','#4c79a8','#6a5cb0']),'#58e0d0')
for u,v,r,c in ((4.1,3.9,.7,'#b07be0'),(8.4,3.6,.55,'#6fc3e8'),(16.1,2.9,.5,'#6fc3e8'),(19.2,3.4,.45,'#b07be0'),(33.4,7.9,.6,'#6fc3e8'),(26.2,3.7,.5,'#6fc3e8')): crystal(m,u,v,r,c)
fire(m,6.6,22.7,.42); log(m,5.4,23.3,1.2,1.2,.14); log(m,7.7,23.5,1.2,-.5,.14); 
for u,v,a in ((8.6,21.3,.2),(4.7,21.2,-.3)): cv.save(); cv.translate(u,v); cv.rotate(math.degrees(a)); k=rect(-.4,-.85,.8,1.7,.08); shadow(cv,k,.05,.07,.04,120); cv.drawPath(k,F('#6d5a3a')); cv.drawPath(rect(-.4,-.85,.8,.35,.08),F('#b9a987')); cv.drawPath(k,S('#23160b',.025)); cv.restore()
crate(m,9.2,23.6,.6,.2); sack(m,8.6,24.2)
chest(m,31.4,21.2,.15,1.15); gold(m,30.4,21.9,.9,90); chest(m,30.9,19.4,-.3,.9); [bones(m,*q) for q in ((22.2,22.1,1.9,.8),(18.2,12.8,.6,.8),(20.6,10.9,-1.2,.75),(33.2,14.5,2.4,.7))]
for u,v in ((19.2,11.2),(18.5,10.9),(19.7,11.8)): hay(m,u,v,.55,.4)
# plank bridge over the crack, on the grid
planks(m,25,20.02,3.4,.96,True,'#84603a',.3,seams=False) if False else None
shadow(cv,rect(25.4,20.1,2.7,.8),.14,.22,.09,190)
for i in range(3): z=rect(25.35+R.uniform(-.1,.1),20.1+i*.27,2.75,.25,.02); cv.drawPath(z,F(lit('#84603a',R.uniform(-.1,.12)))); cv.drawPath(z,S('#23160b',.025)); cv.drawLine(25.5,20.22+i*.27,28,20.24+i*.27,S('#4a3018',.012,150))
# daylight at the way in
cv.drawPath(oval(5.2,28.2,3.4,3),skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kScreen,Shader=skia.GradientShader.MakeRadial((5.2,28.4),3.4,[col('#dfe8c8',150),col('#dfe8c8',0)])))
m.save('Grotte 36x28',.1,1.0)
