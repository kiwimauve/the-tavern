from lib4 import *
m=M(36,28,97); R=m.r; m.sight=1; x,y=m.grid(); W_='#ffffff'
clr=m.sdf(lambda c:c.drawPath(oval(18.5,14,12.4,9.6),F(W_)))+(m.noise(3,4)-.5)*3
way=[(-2,15),(3,15.4),(7.5,17.6),(12,19.4),(16.5,19.8),(18,18.2)]; w2=[(16.5,19.8),(20,21.5),(22,25),(21.5,30)]
rd=np.minimum(m.path_sdf(way,1.3),m.path_sdf(w2,.9)); rd=np.minimum(rd,m.path_sdf([(18.5,19),(23,19.2),(26.6,17.6)],.7))+(m.noise(1,4)-.5)*.9
pd=m.sdf(lambda c:c.drawPath(oval(8.8,8.8,2.6,1.8),F(W_)))+(m.noise(1.3,4)-.5)*.9
m.a=ffloor(m,.55)*np.array([.88,.88,.84],np.float32); m.mix(m.ramp(np.clip(.6*m.noise(1.8,4)+.4*m.fine(2),0,1),('#3c3a26','#4f4b30','#63603c','#78754a')),.85*sm(.5,-1.5,clr)); m.mix(m.dirt(('#3f3425','#514330','#64543c','#766548')),.9*sm(.2,-.2,rd)); m.shade(1-.2*np.exp(-(rd/.1)**2))
dead_=m.sdf(lambda c:c.drawPath(rect(12,5,16,13),F(W_))); m.shade(1-.22*sm(2,0,dead_+(m.noise(1,3)-.5)))
m.shade(1-.35*sm(.6,0,pd)); m.mix(m.water(sm(0,-1.2,pd),('#4a5a3a','#2f4236','#1e2f30','#141f26')),sm(.03,-.05,pd)); m.mix(np.full_like(m.a,190),.3*np.exp(-((pd+.1)/.03)**2))
P,Q,G=at_(m,rd),at_(m,pd),at_(m,clr); B=[(13,8,10,9),(23,10,5,5),(14,5,6,3)]; inb=lambda u,v,g=.3:any(a-g<u<a+c+g and b-g<v<b+d+g for a,b,c,d in B)
litter(m,lambda u,v:Q(u,v)>.2 and not inb(u,v),4300,('#5a4a28','#6b5a30','#4a3f26','#7d6a38')); tufts(m,lambda u,v:Q(u,v)>.2 and P(u,v)>.2 and not inb(u,v),1500,('#4a4f2a','#626a36','#7f8450'),.2); cv=m.canvas()
for _ in range(240):
    u,v=R.random()*36,R.random()*28
    if -.1<Q(u,v)<.4: rock(m,u,v,R.uniform(.08,.24),'#5f5d52',0,1) if R.random()<.5 else reeds(m,u,v,8)
    elif Q(u,v)<-.6 and R.random()<.5: lily(m,u,v,R.uniform(.12,.22))
# garden, pumpkins, cauldron, cages, stones
garden(m,24.6,18.6,4.2,3.2); [shroom(m,24.9+R.random()*3.6,18.9+R.random()*2.6,R.uniform(.1,.2),'#6a5cb0','#8fe06a') for _ in range(6)]
for u,v,r in ((23.4,20.4,.3),(23.7,21.2,.24),(24.2,22.3,.32),(25,22.6,.22),(27.6,22.5,.28)): pumpkin(m,u,v,r)
def skf(pts):
    fence(m,pts,'#6b5a45'); 
    for (a,b),(d,e) in zip(pts,pts[1:]):
        L=math.hypot(d-a,e-b); n=max(1,round(L/1.9)); [skull(m,a+(d-a)*i/n,b+(e-b)*i/n,.85) for i in range(n+1)]
skf([(8.6,21),(12.2,23),(16.6,24.2),(19.9,24)]); skf([(23.8,24.6),(28,24.1),(31,21.6),(31.8,17.2),(31.6,13)]); skf([(8.6,16),(7.4,13.2)])
circle_(m,10.4,14.4,1.15,'#c9423a'); [candle(m,10.4+math.cos(a)*1.45,14.4+math.sin(a)*1.45) for a in (.3,1.557,2.813,4.07,5.327)]
cauldron(m,21.4,19.6,.6); skull(m,20.3,20.3); log(m,22.8,19.3,1,1.2,.15); bones(m,24.6,8.4,2.2,.75); cage(m,29.2,13,1.4,1.4,lambda:bones(m,29.9,13.8,.5,.62)); cage(m,29.3,10.6,1.2,1.2)
for u,v,r in ((30,8.4,.7),(28.4,6.6,.6),(26.2,5.4,.65),(31.2,10.6,.55)): rock(m,u,v,r,'#6f6d68',0,1)
crate(m,12.2,15.6,.6,.3); barrel(m,12.3,16.5,.3); [log(m,23.8+i*.3,9.2,1,1.57,.12) for i in range(4)]
# the hut: mossy, crooked roofs
def moss(x,y,w,h,n,gl_=False):
    for _ in range(n):
        u,v=x+R.random()*w,y+R.random()*h; q=R.uniform(.12,.5); c=R.choice(['#4f6a2f','#5f7a38','#3f5a2c'])
        for _ in range(int(26*q)+4): cv.drawPath(oval(u+R.gauss(0,q*.5),v+R.gauss(0,q*.4),R.uniform(.04,.1)),F(lit(c,R.uniform(-.25,.2)),225))
roof(m,14,5,6,3.4,'#4f4538',False,False,'v'); moss(14,5,6,3,16); roof(m,22.6,10,5.4,5,'#564a3a',False,False,'h'); moss(23,10,5,5,22)
roof(m,13,8,10,9,'#5a4c39',True,False,'v'); moss(13,8,10,9,60)
for u,v,r in ((21.9,15.9,.42),(20.6,9.9,.34),(24,14.2,.32)): k=poly(blob(R,u,v,r,9,.3)); cv.drawPath(k,F('#15100c')); [cv.drawLine(u-r*.8,v-r*.5+i*r*.5,u+r*.8,v-r*.4+i*r*.5,S('#4a3826',.05)) for i in range(3)]; cv.drawPath(k,S('#0c0906',.04))
z=rect(14.55,11.5,.9,.9); shadow(cv,z,.4,.5,.12,180); [rock(m,15+a,11.95+b,.3,'#7d776b') for a in (-.25,.25) for b in (-.25,.25)]; cv.drawPath(oval(15.0,11.95,.27),F('#1a2412')); cv.drawPath(oval(15.0,11.95,.17),F('#6fae52',160))
planks(m,16.9,17.05,2.2,1.05,False,'#6b5236',.25); [log(m,u,17.6,1.2,1.57,.08) for u in (16.9,19.1)]; skull(m,16.9,18.1); skull(m,19.1,18.1); cv.drawPath(poly([(16.6,17.2),(19.4,17.2)],False),S('#c9b98c',.025)); [skull(m,16.8+i*.6,17.28,.5) for i in range(5)]
# trees all around
T=[(10.4,14.4,1.9),(29.9,12.4,1.8),(21.4,19.6,1.5)]; far=lambda u,v,r:P(u,v)>r*.62 and Q(u,v)>r*.8 and not inb(u,v,r*.95)
scatter(m,13,(1.3,2),lambda u,v,r:far(u,v,r) and -1.6<G(u,v)<1.6 and not(22<u<31.5 and 13<v<24.5),lambda u,v,r:dead(m,u,v,r*1.3,R.choice(['#453a33','#51443a','#3a332f'])),T,.1,.8)
L=[]; scatter(m,70,(1.1,2.1),lambda u,v,r:far(u,v,r) and G(u,v)>r*.55 and not(23.2-r*.8<u<29.4+r*.8 and 17.8-r*.8<v<23+r*.8),lambda u,v,r:L.append((u,v,r)),T,0,.62); [tree(m,u,v,r,R.choice(SW+DK[:1])) for u,v,r in sorted(L,key=lambda t:t[1])]
# green smoke
for i in range(9): t=i/8; q=.35+t*1.5; u,v=15+t*4.6+math.sin(i)*.3,11.8-t*6.2; cv.drawPath(oval(u,v,q),F('#a5cf86',52-34*t,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,.28)))
m.back(); fog(m,6,.36,'#a5b39b',sm(-3,1,clr)); m.save('Foret 3 - clairiere de la hag 36x28',.3,.98)
