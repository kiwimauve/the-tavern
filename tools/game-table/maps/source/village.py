from lib3 import *
m=M(36,30,52); R=m.r; x,y=m.grid(); W_='#ffffff'
r1=[(-2,17.5),(5,16.6),(11,16.2),(17.5,16.6),(24,16.2),(30,17),(38,16)]; r2=[(17.6,16.5),(17.2,10),(18.2,4),(17.6,-2)]; r3=[(18.6,16.5),(19.6,21),(18.4,26),(18.8,32)]
rd=np.minimum(np.minimum(m.path_sdf(r1,2.5),m.path_sdf(r2,2.0)),m.path_sdf(r3,1.9)); rd=np.minimum(rd,m.sdf(lambda c:c.drawPath(oval(18,15.8,4.6,3.6),F(W_))))
B=[] # buildings: name,x,y,w,h,doors,windows,inner,roof,floor
def b(**k): B.append(k)
b(n='tavern',x=3,y=5,w=9,h=8,d=[('s',5,1),('w',2,1)],win=[('s',2,1),('s',7,1),('n',5,1),('e',4,1)],i=[(3,5.12,3,9)],ro='#8f4a34',ax='h',hip=True)
b(n='smith',x=22,y=6,w=7,h=6,d=[('s',1,2),('e',4,1)],win=[('n',4,1)],i=[],ro='#59656d',ax='h')
b(n='store',x=23,y=20,w=7,h=5,d=[('n',3,1),('e',3,1)],win=[('n',1,1),('n',5,1)],i=[(27.5,20.1,27.5,23)],ro='#7d5a3c',ax='h')
b(n='herb',x=9,y=20,w=6,h=5,d=[('n',2,1)],win=[('n',4,1),('e',2,1)],i=[],ro='#6b6158',ax='v')
b(n='h1',x=31,y=8,w=4,h=5,d=[('s',1,1)],win=[('w',2,1)],i=[],ro='#9c5a3b',ax='v'); b(n='h2',x=1,y=21,w=5,h=4,d=[('n',3,1)],win=[('e',1,1)],i=[],ro='#a0683f',ax='h'); b(n='h3',x=20,y=1,w=5,h=4,d=[('w',2,1)],win=[('s',2,1)],i=[],ro='#7a4334',ax='h')
b(n='h4',x=31,y=19,w=4,h=5,d=[('n',1,1)],win=[('w',3,1)],i=[],ro='#8f4a34',ax='v'); b(n='h5',x=12,y=1,w=4,h=3,d=[('e',1,1)],win=[('s',1,1)],i=[],ro='#6b6158',ax='h')
door=lambda k:[{'n':(k['x']+a+l/2,k['y']-.2),'s':(k['x']+a+l/2,k['y']+k['h']+.2),'w':(k['x']-.2,k['y']+a+l/2),'e':(k['x']+k['w']+.2,k['y']+a+l/2)}[s] for s,a,l in k['d']]
near={'tavern':(8.5,16.5),'smith':(24,16.3),'store':(26.5,16.4),'herb':(12,16.2),'h1':(32.4,16.6),'h2':(4.5,16.8),'h3':(18,3),'h4':(32.4,16.8),'h5':(17.6,2.5)}
for k in B: u,v=door(k)[0]; a,c=near[k['n']]; rd=np.minimum(rd,m.path_sdf([(u,v),((u+a)/2+R.uniform(-.3,.3),(v+c)/2),(a,c)],1.05))
rd=rd+(m.noise(1.3,4)-.5)*.9
m.a=m.grass(); m.mix(m.ramp(m.noise(.8,4),('#8b9048','#a3a257','#b8b16a')),.5*sm(.55,.8,m.noise(5,4))); m.mix(m.dirt(),sm(.12,-.12,rd)); m.shade(1-.2*np.exp(-(rd/.07)**2)); rt=np.exp(-((np.abs(m.path_sdf(r1,.02))-.45)/.09)**2)*sm(0,-.4,rd); m.shade(1-.12*rt)
P=lambda A,u,v:float(A[min(m.H-1,max(0,int(v*C))),min(m.W-1,max(0,int(u*C)))])
inb=lambda u,v,g=.4:any(k['x']-g<u<k['x']+k['w']+g and k['y']-g<v<k['y']+k['h']+g for k in B); gar=[(1.2,26.2,4.6,2.6,0),(8.6,26,6,2.8,0),(31.3,25,3.5,3,1),(26.2,1.6,4.2,2.6,0),(1,1.2,5,2.6,0)]
ing=lambda u,v,g=.4:any(a-g<u<a+c+g and b_-g<v<b_+d+g for a,b_,c,d,_ in gar) or (30.3<u<36 and .3<v<6.8)
tufts(m,lambda u,v:P(rd,u,v)>.15 and not inb(u,v),4600); flowers(m,lambda u,v:P(rd,u,v)>.4 and not inb(u,v) and not ing(u,v),110)
cv=m.canvas()
for _ in range(80):
    u,v=R.random()*36,R.random()*30
    if P(rd,u,v)<0 and not inb(u,v): rock(m,u,v,R.uniform(.04,.1),'#a89a80')
for g in gar: garden(m,*g[:4],bool(g[4]))
fence(m,[(.8,25.9),(.8,29.2),(6.2,29.2),(6.2,25.9)]); fence(m,[(8.2,29.2),(15,29.2),(15,25.8)]); fence(m,[(25.8,1.2),(30.7,1.2),(30.7,4.5),(27.5,4.5)]); fence(m,[(.6,4.2),(.6,.8),(6.4,.8),(6.4,4.2),(3,4.2)])
fence(m,[(31.3,.8),(35.4,.8),(35.4,6.4),(31.3,6.4),(31.3,3.8)]); hay(m,34.3,1.8,.8,.6); hay(m,33.6,2.2,.6,.5); trough(m,32,5.3); 
T=[]
def tr(u,v,r): T.append((u,v,r)); tree(m,u,v,r,R.choice(LEAF[:3]*3+LEAF[3:]))
for u,v,r in ((14.2,8.4,1.2),(14.6,11,.9),(.8,14.2,1.1),(20.4,8.6,.8),(29.9,14,.8),(35.2,14.6,1),(7.3,28.4,1.3),(16.4,28.2,.9),(21.4,27.8,1.3),(23.8,28.6,1),(27,27.6,1.2),(30,28.8,1),(16.6,22.6,.8),(21.6,23.6,.7),(8.8,2.2,1.3),(10.4,1,.9),(7.2,19.6,.7),(35.5,17.6,.7),(1,18.8,.8)): tr(u,v,r)
for _ in range(26):
    u,v=R.random()*36,R.random()*30
    if P(rd,u,v)>.45 and not inb(u,v,.7) and not ing(u,v,.6) and all(math.hypot(u-a,v-c)>q+.4 for a,c,q in T): bush(m,u,v,R.uniform(.25,.42),None,R.choice([None,'#e9d9e4','#d9627a','#e7c34b']))
well(m,17.5,14.5,.8); cart(m,28.2,14.6,.12,'barrel'); log(m,16,18.4,1.6,.1,.16); lamp(m,14.6,14.2); lamp(m,21.6,18.6)
for u,v in ((12.7,6),(12.7,6.8),(13.2,6.4)): barrel(m,u,v)
crate(m,30.7,21,.7,.1); crate(m,30.6,22.6,.6,.4); sack(m,30.55,20.2); crate(m,12.7,8.1,.7,.2); hay(m,29.6,7.2,.4,.35); barrel(m,29.6,8.3); [log(m,21.2,7.6+i*.28,1.0,1.57 if 0 else 0,.13) for i in range(4)]; seats(m,10.6,14.3,.45,3)
stall(m,14.4,17.7,2.4,1.6,'#3f7f95','n'); stump(m,20.6,5.9)
m.back(); base=m.a.copy()
def furn(k):
    x,y,w,h,n=k['x'],k['y'],k['w'],k['h'],k['n']; X=lambda a:x+a; Y=lambda a:y+a
    if n=='tavern':
        counter(m,3.6,7.2,.7,3.2) if 0 else None; shelf(m,3.3,9.8,.5,2.7,'pot') if 0 else None
        # bar in the north-east, kitchen in the west room
        counter(m,8.2,7.3,3.2,.65); shelf(m,8.2,5.25,3.4,.45,'pot'); [stool(m,8.5+i*.65,8.25) for i in range(5)]; [mug(m,8.6+i*.8,7.6) for i in range(4)]; [barrel(m,11.55,6.1+i*.0,.3) for i in range(1)]; hearth(m,6.8,5.14,'n',1.6); seats(m,6.6,7.6,.55); seats(m,7.1,11.3,.6); seats(m,10.4,10.7,.62,5); seats(m,4.7,11.6,.5,3); seats(m,4.6,9,.5,3); rug(m,8.1,11.2,.95,1.4,'#6b3a5a'); barrel(m,3.5,5.6); barrel(m,4.2,5.55); barrel(m,3.5,6.3); crate(m,5.2,5.6,.6)
    if n=='smith':
        hearth(m,27,6.14,'n',2.2); anvil(m,26.4,8.3); anvil(m,24.2,8.6); rack(m,22.4,6.2,2.1); shield(m,25,6.5); table(m,22.3,9.6,.8,1.8); trough(m,27.4,8,1.2,.7); barrel(m,28.5,6.6); crate(m,28.4,9.0,.65); sack(m,25.6,11.4,.25); [log(m,27.4,10.9+i*.22,1.2,0,.1) for i in range(3)]
    if n=='store':
        shelf(m,23.3,24.35,4,.45); shelf(m,23.2,21.7,.45,2.3,'pot'); counter(m,24.5,22.4,2.4,.6); goods(m,24.6,22.5,.7,.4); goods(m,25.5,22.5,.7,.4); crate(m,28.2,20.7,.65); crate(m,29,20.7,.65,.1); barrel(m,29.4,21.7); sack(m,28.1,21.6); sack(m,28.5,22.1); crate(m,28.3,24.4,.7); stool(m,25.6,23.5)
    if n=='herb':
        shelf(m,9.3,24.35,3,.45,'pot'); shelf(m,14.35,22.7,.45,2,'pot'); counter(m,10.6,21.9,2.2,.6); [cv_.drawPath(oval(10.9+i*.42,22.2,.09),F(c)) for i,c in enumerate(('#4fae7c','#b04a9e','#e2a03a','#4c79c8'))]; rtable(m,12.9,23.6,.45); cv_.drawPath(oval(12.9,23.6,.2),F('#2a2d30')); cv_.drawPath(oval(12.9,23.6,.15),F('#58b05a')); bed(m,9.25,20.3,.9,1.7,'#5d7f4a') if 0 else None; hearth(m,9.14,23.2,'w',1.2); sack(m,14.5,20.5); sack(m,14.6,21.1,.2); stool(m,11.7,23.1)
    if n in('h1','h4'): hearth(m,x+3,y+(.14 if n=='h1' else 4.86),'n' if n=='h1' else 's',1.1); bed(m,x+.25,y+(.25 if n=='h1' else 2.9),.9,1.75,'#3f6a8a'); rtable(m,x+2.7,y+2.5,.42); stool(m,x+2.1,y+2.7); stool(m,x+3.3,y+2.7); shelf(m,x+3.4,y+(3.2 if n=='h1' else .4),.42,1.2); chest(m,x+.7,y+(2.5 if n=='h1' else 2.3))
    if n=='h2': hearth(m,1.14,23.4,'w',1.2); bed(m,4.8,22.9,.95,1.8,'#7a5a9a'); bed(m,3.7,23.1,.8,1.6,'#5d7f4a'); table(m,2.3,22.2,1.1,.7); stool(m,2.1,22.0+.0); stool(m,3.7,22.5); shelf(m,1.3,21.25,1.6,.4)
    if n=='h3': hearth(m,22.6,1.14,'n',1.3); bed(m,23.85,1.3,.95,1.8,'#a86a3a'); table(m,21.6,3.2,1.3,.75); stool(m,21.4,3.6); stool(m,23.2,3.6); rug(m,21.8,2.15,1.3,.8,'#3f6a8a'); shelf(m,20.3,1.25,1.4,.4); chest(m,24.4,4.4,0,.9)
    if n=='h5': bed(m,12.25,1.25,.85,1.6,'#8c3b38'); hearth(m,14.2,1.14,'n',1); rtable(m,14.1,2.9,.36); stool(m,13.5,3.1); shelf(m,15.35,2.4 if 0 else 3.0,.4,.8)
# 1. with the roofs
for k in sorted(B,key=lambda k:k['y']): cv=m.canvas(); roof(m,k['x'],k['y'],k['w'],k['h'],k['ro'],k.get('hip',False),True,k['ax'])
S_=[(8.5,13.7,'mug'),(24,12.8,'anvil'),(26.5,19.2,'bag'),(11.6,19.2,'potion')]
S2=[(7.4,13.6,'mug'),(22.5,12.7,'anvil') if 0 else (25.6,12.65,'anvil'),(25.4,19.35,'bag'),(10.4,19.35,'potion')]
for s in S2: sign(m,*s)
m.save('Village - toits 36x30',.1)
# 2. the same place, inside
m.a=base; m.cv=None; m.e['w']=[]; m.e['d']=[]; cv_=m.canvas()
for k in B:
    x_,y_,w,h=k['x'],k['y'],k['w'],k['h']; planks(m,x_,y_,w,h,k['ax']=='v',{'smith':'#7d776b'}.get(k['n'],R.choice(['#9a6f42','#8d6237','#a57a4b'])),.26) if k['n']!='smith' else (cv_.drawPath(rect(x_,y_,w,h),F('#6b655b')),[cv_.drawPath(rect(x_+i*.5+.02,y_+j*.5+.02,.46,.46,.03),F(lit('#8a8479',R.uniform(-.13,.1)))) for i in range(int(w*2)) for j in range(int(h*2))])
    floor_shadow(m,x_,y_,w,h); furn(k); walls(m,x_,y_,w,h,k['d'],k['win'],c={'smith':'#8a8479'}.get(k['n'],'#6e5136'),stone=k['n']=='smith')
for s in S2: sign(m,*s)
m.save('Village - interieurs 36x30',.1)
