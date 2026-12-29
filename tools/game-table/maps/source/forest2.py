from lib4 import *
m=M(36,24,84); R=m.r; m.sight=1; x,y=m.grid(); W_='#ffffff'
way=[(-2,9.4),(4,10),(8,12.6),(12.5,13.4),(17,11.4),(21.5,10.6),(25.5,13),(30,13.8),(38,13)]
rd=m.path_sdf(way,1.9)+(m.noise(1.2,4)-.5)*1.1; isl=m.sdf(lambda c:[c.drawPath(oval(*o),F(W_)) for o in ((6,4,2.6,1.8),(27,5.5,2.6,2),(19.5,18.6,2.8,2),(33,20,2.6,2),(5,20,3,2),(14,4.5,1.8,1.3))])+(m.noise(1.8,4)-.5)*1.4
land=np.minimum(np.minimum(rd-.5,isl),(m.noise(4.2,5)-.36)*6); br=np.minimum(m.path_sdf([(13.6,13.2),(17,11.4),(20.4,10.6)],.12),m.path_sdf([(27.2,13.6),(30,13.8),(32.4,13.4)],.12)); land=np.maximum(land,1.0-br*.8+(m.noise(1.3,4)-.5)*2.2*(br>.45))
m.a=ffloor(m,.5)*np.array([.86,.88,.8],np.float32); m.mix(m.dirt(('#3a3022','#4b3f2c','#5d4f38','#6b5d43')),.85*sm(.2,-.3,rd)); m.mix(m.dirt(('#3a3323','#4a432e','#5c553a','#6b6446')),.8*sm(-.5,.05,land)); m.shade(1-.35*np.exp(-((land-.0)/.1)**2))
w=m.water(sm(0,1.9,land),('#6d7a4a','#4c5f3f','#34493a','#22352f')); scum=sm(.55,.62,m.noise(1.1,5)); w+=(m.grass(('#455924','#546c2d','#677f38','#768f44'))-w)*(.75*scum)[...,None]; m.mix(w,sm(-.04,.05,land)); m.mix(np.full_like(m.a,190),.22*np.exp(-((land-.13)/.03)**2))
P,L_=at_(m,rd),at_(m,land); ok=lambda u,v:L_(u,v)<-.15; litter(m,ok,3200,('#5a4a28','#6b5a30','#4a4a26','#7d6a38')); tufts(m,lambda u,v:ok(u,v) and P(u,v)>.2,1500,('#3f4f26','#566a32','#77854a'),.22); cv=m.canvas()
for _ in range(1100):
    u,v=R.random()*36,R.random()*24; l=L_(u,v)
    if -.25<l<.4 and P(u,v)>.3: reeds(m,u,v,R.randint(5,12)) if R.random()<.4 else rock(m,u,v,R.uniform(.06,.2),'#5f5d52',0,1) if R.random()<.35 else None
    elif l>.7 and R.random()<.22 and br[min(2399,int(v*C)),min(3599,int(u*C))]>1.1: [lily(m,u+R.gauss(0,.35),v+R.gauss(0,.3),R.uniform(.12,.25)) for _ in range(R.randint(2,5))]
boardwalk(m,[(13,13.4),(15,12.5),(17,11.4),(19,10.9),(21,10.55)]); boardwalk(m,[(26.6,13.3),(28.6,13.8),(30.6,13.8),(32.8,13.4)])
# sunken boat, relics of the hag on the way
cv.save(); cv.translate(23.4,16.8); cv.rotate(-28); k=skia.Path(); k.moveTo(-1.5,0); k.quadTo(-.6,-.85,1.1,-.5); k.lineTo(1.25,.45); k.quadTo(-.6,.85,-1.5,0); shadow(cv,k,.1,.12,.08,150); cv.drawPath(k,F('#4a3826')); cv.save(); cv.clipPath(k,True); [cv.drawLine(-1.5,-.6+i*.3,1.3,-.5+i*.27,S('#2a1f14',.03)) for i in range(5)]; cv.drawPath(poly([(-1.6,.1),(.2,.0),(1.4,.6),(1.4,1),(-1.6,1)]),F('#34493a',190)); cv.restore(); [cv.drawLine(d,-.6,d,.5,S('#6b5236',.12)) for d in (-.5,.5)]; cv.drawPath(k,S('#6b5236',.09)); cv.drawPath(k,S('#1c140c',.03)); cv.restore()
def totem(u,v): log(m,u,v,.9,.2,.05); log(m,u,v,.9,1.75,.05); skull(m,u,v,1.15); [cv.drawLine(u+d,v+.2,u+d*1.4,v+.55,S('#8c3b38',.035)) for d in (-.12,0,.12)]
totem(11,11.4); totem(24.1,10.5); totem(33.9,11.6); bones(m,6.2,3.9,.8,.9); circle_(m,27,5.5,1.05,'#7fd957'); [candle(m,27+math.cos(a)*1.3,5.5+math.sin(a)*1.3) for a in (0,1.257,2.513,3.77,5.027)]; skull(m,27,5.5)
T=[(27,5.5,1.9),(6.2,4,1.2),(23.4,16.8,1.6),(11,11.4,.6),(24.1,10.5,.6),(33.9,11.6,.6)]
scatter(m,30,(.3,.5),lambda u,v,r:ok(u,v) and P(u,v)>r,lambda u,v,r:fern(m,u,v,r,R.choice(['#4a5f30','#3f5a36'])),list(T),.15)
for u,v,r,a in ((9.3,12.0,.2,1),(5,18.4,.25,1),(20.6,18,.3,1),(19.8,18.9,.18,1),(14.2,4.4,.26,1),(32.6,19.2,.24,1),(31.9,19.8,.16,1)): shroom(m,u,v,r,'#6a5cb0','#8fe06a')
far=lambda u,v,r:P(u,v)>r*.62 and br[min(2399,max(0,int(v*C))),min(3599,max(0,int(u*C)))]>r*.6+.4
scatter(m,15,(1.2,2.1),lambda u,v,r:far(u,v,r) and L_(u,v)<1.1,lambda u,v,r:dead(m,u,v,r*1.25,R.choice(['#4d4036','#57493c','#413a36'])),T,.1,.75)
L=[]; scatter(m,34,(.9,1.8),lambda u,v,r:far(u,v,r+.3) and L_(u,v)<-.1 and (v<7 or v>16),lambda u,v,r:L.append((u,v,r)),T,0,.7); [tree(m,u,v,r,R.choice(SW)) for u,v,r in sorted(L,key=lambda t:t[1])]
m.back(); fog(m,5,.42,'#a9b79c'); m.shade(np.full(x.shape,.93)); m.save('Foret 2 - marais 36x24',.25,.98)
