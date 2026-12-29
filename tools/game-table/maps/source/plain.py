from lib import *
m=M(36,24,11); R=m.r
riv=[(23.5,-2),(21.5,2.5),(17.6,6.2),(17.3,10.5),(19.2,14.2),(17.2,18.2),(12.6,21.6),(11,26)]
road=[(-2,13.6),(4,12.7),(9.5,11.2),(14,12),(18.2,12),(23,12),(28,13.4),(33,11.9),(38,10.6)]
rv=m.path_sdf(riv,3.9)+(m.noise(2.2,4)-.5)*1.5; x,y=m.grid(); fork=m.path_sdf([(28,13.2),(28.6,17.5),(31.5,21),(32,26)],.7)+(m.noise(1,4)-.5)*.6
rd=np.minimum(m.path_sdf(road,1.75)+(m.noise(1.1,4)-.5)*.85,fork)
m.a=m.grass(); dry=m.ramp(m.noise(.8,4),('#8b9048','#a3a257','#b8b16a')); m.mix(dry,.55*sm(.55,.8,m.noise(5,4)))
near=cv2.GaussianBlur(sm(2.2,.2,rv),(0,0),20); m.mix(m.grass(('#3d5a2b','#4c6b32','#5c7d3c','#6b8c44')),near*.75)
d=m.dirt(); m.mix(d,sm(.12,-.12,rd)); ruts=np.exp(-((np.abs(m.path_sdf(road,.02))-.42)/.09)**2)*sm(.0,-.3,rd); m.shade(1-.16*ruts); m.shade(1-.2*np.exp(-(rd/.07)**2))
# banks, then water
sand=m.dirt(('#8a7750','#a39064','#b8a678','#c9b98c')); m.mix(sand,sm(.42,.2,rv+(m.noise(.6,3)-.5)*.4)); m.shade(1-.38*np.exp(-((rv-.03)/.09)**2)); w=m.water(sm(0,-1.7,rv)); m.mix(w,sm(.03,-.05,rv)); foam=np.exp(-((rv+.12+.05*m.noise(.3,2))/.035)**2)*.5; m.mix(np.full_like(m.a,235),foam); m.shade(1-.22*sm(-.02,-.05,rv)*sm(-.45,-.05,rv))
bed=lambda u,v:float(rv[min(m.H-1,max(0,int(v*C))),min(m.W-1,max(0,int(u*C)))]); way=lambda u,v:float(rd[min(m.H-1,max(0,int(v*C))),min(m.W-1,max(0,int(u*C)))])
# flow lines
cv=m.canvas(); P=spline(riv); ms=skia.PathMeasure(P,False); L=ms.getLength()
for _ in range(230):
    t=R.random()*L; ps,tn=ms.getPosTan(t); o=R.uniform(-1.6,1.6); k=[]
    for i in range(5):
        q,e=ms.getPosTan(min(L,t+i*R.uniform(.12,.3))); k.append((q.x()-e.y()*o,q.y()+e.x()*o))
    if all(bed(*z)<-.25 for z in k): cv.drawPath(spline(k),S('#dff0ee',.022,R.randint(40,110)))
tufts(m,lambda u,v:bed(u,v)>.5 and way(u,v)>.15,5200); tufts(m,lambda u,v:.15<bed(u,v)<.9 and way(u,v)>.1,2600,('#3a5220','#567030','#7f9646'),.24); flowers(m,lambda u,v:bed(u,v)>.8 and way(u,v)>.3,120)
for _ in range(400):
    u,v=R.random()*36,R.random()*24
    if -.35<bed(u,v)<.35 and way(u,v)>.7: (reeds(m,u,v) if R.random()<.45 else rock(m,u,v,R.uniform(.08,.26),R.choice(['#8d887c','#7d7a72','#a19a8a'])))
for _ in range(70):
    u,v=R.random()*36,R.random()*24
    if way(u,v)<.1 and bed(u,v)>.4: rock(m,u,v,R.uniform(.04,.1),'#a89a80')
# bridge 5 x 3 squares, on the grid
bx,by,bw,bh=15,10.5,7,3
for yy in (by-.02,by+bh+.02):
    for xx in (bx+.4,bx+bw-.4): rock(m,xx,yy,.5,'#8d887c')
shadow(cv,rect(bx,by,bw,bh),.22,.34,.14,190); planks(m,bx,by,bw,bh,True,'#94693b',.29,seams=False)
for yy in (by+.12,by+bh-.12):
    k=rect(bx-.1,yy-.11,bw+.2,.22,.03); shadow(cv,k,.08,.12,.05,150); cv.drawPath(k,F('#7a5531')); cv.drawPath(rect(bx-.1,yy-.11,bw+.2,.08,.03),F('#a87c4c')); cv.drawPath(k,S('#2a1b0e',.028))
    for i in range(6): u=bx+.05+i*(bw-.1)/5; z=rect(u-.17,yy-.17,.34,.34,.03); shadow(cv,z,.07,.1,.04,150); cv.drawPath(z,F('#8a6238')); cv.drawPath(rect(u-.11,yy-.11,.18,.18,.02),F('#b58a58')); cv.drawPath(z,S('#2a1b0e',.028))
# trees
T=[]
def grove(cx,cy,n,sp,rr=(.8,1.6)):
    for _ in range(n*12):
        if len([1 for t in T if t[3]==(cx,cy)])>=n:break
        u,v,r=cx+R.gauss(0,sp),cy+R.gauss(0,sp*.8),R.uniform(*rr)
        if bed(u,v)>r*.55 and way(u,v)>r*.7 and all(math.hypot(u-a,v-b)>(r+c)*.72 for a,b,c,_ in T) and not(13.5<u<23.5 and 9<v<15): T.append((u,v,r,(cx,cy)))
grove(4,4,11,2.3); grove(31,3.5,9,2.2); grove(5.5,19.5,7,2); grove(25,20.5,5,1.8); grove(13,3,4,1.4); grove(34.5,17,4,1.2); grove(24.5,7,2,1.2)
for u,v,r,_ in sorted(T,key=lambda t:t[1]): tree(m,u,v,r,R.choice(LEAF[:3]*3+LEAF[3:]))
for _ in range(42):
    u,v=R.random()*36,R.random()*24
    if bed(u,v)>.7 and way(u,v)>.6 and all(math.hypot(u-a,v-b)>c+.45 for a,b,c,_ in T): (bush(m,u,v,R.uniform(.25,.45),None,R.choice([None,None,'#e9d9e4','#d9627a'])) if R.random()<.6 else rock(m,u,v,R.uniform(.25,.6),R.choice(['#8d887c','#7d7a72']),0,1))
log(m,8.6,16.2,2.6,.35,.2); fire(m,26.6,16.6,.42); log(m,25.5,17.2,1.3,1.1,.14); log(m,27.3,17.7,1.3,-.2,.14); cart(m,30.5,10.4,-.25,'sack')
m.save('Plaine et pont 36x24')
