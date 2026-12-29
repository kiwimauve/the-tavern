from lib4 import *
m=M(24,18,113); R=m.r; W_='#ffffff'; x,y=m.grid()
m.a=ffloor(m,.5)*.62; litter(m,lambda u,v:True,1500,('#5a4a28','#6b5a30','#4a3f26')); tufts(m,lambda u,v:True,700,('#3f4526','#565e30','#6f7446'),.2); cv=m.canvas()
A,B_,D=(5,5,10,9),(15,7,5,5),(6,2,6,3)   # main room, workshop (east), bedroom (north)
for q,v,c in ((A,False,'#6b5136'),(B_,True,'#5f4a34'),(D,True,'#5a4632')): planks(m,*q,v,c,.3); 
cv.save(); [ (cv.drawPath(poly(blob(R,u,v,r,9,.3)),F('#140f0b')),[cv.drawLine(u-r,v-r*.4+i*r*.4,u+r,v-r*.35+i*r*.4,S('#3a2a1b',.04)) for i in range(3)],cv.drawPath(poly(blob(R,u,v,r*1.02,9,.25)),S('#0c0906',.03))) for u,v,r in ((13.9,12.9,.45),(16,11.2,.35),(11.2,3.9,.3))]; cv.restore()
for q in (A,B_,D): floor_shadow(m,*q,150)
for _ in range(60): u,v=R.uniform(5.2,19.8),R.uniform(2.2,13.8); a=[q for q in (A,B_,D) if q[0]<u<q[0]+q[2] and q[1]<v<q[1]+q[3]]; a and [cv.drawPath(oval(u+R.gauss(0,.14),v+R.gauss(0,.12),R.uniform(.03,.07)),F(lit('#4f6a2f',R.uniform(-.3,.1)),170)) for _ in range(7)]
rug(m,8.4,8.2,3.2,3.2,'#4a2438','#a8863f'); circle_(m,10,9.8,1.35,'#8fe06a'); cauldron(m,10,9.8,.85); [candle(m,10+math.cos(a)*1.75,9.8+math.sin(a)*1.75) for a in (.3,1.557,2.813,4.07,5.327)]
hearth(m,5.14,9,'w',2.2); shelf(m,8.6,5.2,5.2,.5,'pot'); shelf(m,5.2,12.0,.5,1.7,'pot'); table(m,12.2,7.0,2,1.1,'#5a4128'); skull(m,12.6,7.4); bones(m,13.6,7.6,1.5,.45); candle(m,13.1,7.3)
for i,c in enumerate(('#7fd957','#b04a9e','#e2a03a','#4c79c8')): cv.drawPath(oval(12.5+i*.38,7.9,.09),F(c)); cv.drawPath(oval(12.5+i*.38,7.9,.09),S('#14100c',.02))
rtable(m,7,12.3,.6,'#5a4128'); [stool(m,u,v,.2,'#5f4a34') for u,v in ((6.1,12.4),(7.9,12.6),(7.1,11.4))]; mug(m,6.8,12.2); skull(m,7.3,12.4,.8); hay(m,13.7,10.6,.6,.45); [barrel(m,u,v,.3,'#6b4a2c') for u,v in ((14.5,12.4),(14.5,13.2) if 0 else (13.0,13.5),(5.6,5.7))]; crate(m,6.4,5.6,.6,.1,'#7d5c38')
# hanging things
for u in (11.6,12.3): pass
# workshop: cages, butcher's table
cage(m,17.9,7.3,1.8,1.6,lambda:(hay(m,18.8,8.3,.6,.4),bones(m,18.8,8.2,.7,.6))); cage(m,17.9,9.9,1.8,1.7,lambda:(hay(m,18.6,10.9,.5,.4),)); table(m,15.4,7.3,1.9,.9,'#4f3522'); cv.drawPath(spline(blob(R,16.3,7.75,.4,9,.3),True),F('#6b1f1a',190)); cv.drawLine(15.7,7.6,16.1,7.95,S('#b9c2c9',.07)); cv.drawLine(15.55,7.48,15.7,7.6,S('#4a2a16',.08)); skull(m,16.95,7.8,.8); cv.drawPath(spline(blob(R,16.8,9.6,.5,10,.35),True),F('#4a1713',150))
# bedroom: nest, mirror, chest, trapdoor
hay(m,7.3,3.4,1.0,.8); k=spline(blob(R,7.3,3.4,.7,9,.12,.8),True); cv.drawPath(k,F('#5a4a5f')); cv.drawPath(k,S('#1c120a',.025)); skull(m,6.5,2.5,.7); chest(m,11.3,2.6,0,1.1); shelf(m,8.9,2.2,1.7,.4); cv.drawPath(rect(9.2,3.5,1,1),F('#3f2d1c')); [cv.drawLine(9.2+i*.25,3.5,9.2+i*.25,4.5,S('#1c120a',.025)) for i in (1,2,3)]; cv.drawPath(rect(9.2,3.5,1,1),S('#1c120a',.05)); cv.drawPath(oval(9.95,4,.09),S('#b9b2a2',.04)); candle(m,8.5,2.5)
# walls, thick and crooked; roots growing in
def W(q,d,w): walls(m,*q,d,w,.32,'#4a3a2a')
W(D,[('s',5,1)],[('n',4,1)]); W(B_,[('w',2,1),('e',4,1)],[('n',2,1)]); W(A,[('s',4,2),('e',4,1),('n',6,1)],[('w',6.6,1),('s',7.4,1)])
def root(p,w):
    k=spline(p); cv.save(); cv.translate(.1,.13); cv.drawPath(k,S('#05060a',w,110)); cv.restore(); cv.drawPath(k,S('#17110c',w+.05)); cv.drawPath(k,S('#4d4036',w)); cv.drawPath(spline([(a-w*.18,b-w*.2) for a,b in p]),S('#7a6858',w*.28,200))
for p,w in (([(21.5,3),(20.3,5.6),(19,6.9),(17.6,7.05)],.28),([(20.3,5.6),(20.7,8),(19.9,9.4),(20.2,11)],.2),([(2.5,15.5),(4.4,14.4),(5.2,13),(5,11.2)],.3),([(4.4,14.4),(6.4,14.1),(8,14.3)],.22),([(13,.5),(12.3,2),(12.1,3.6),(12.8,4.8),(14.4,5.1)],.25),([(3,4),(4.8,4.6),(5.6,4.9),(6,3.4)],.22)): root(p,w)
planks(m,8.9,14.15,2.2,1.1,False,'#6b5236',.27); skull(m,8.8,15.3); skull(m,11.2,15.3)
for u,v,r in ((1.2,8.5,1.9),(2.2,1.6,2.2),(22.6,14.8,2),(17.4,16.6,1.5),(22.4,8.8,1.2),(16.8,2.6,1.6),(3.6,17.2,1.4)): dead(m,u,v,r*1.2,R.choice(['#453a33','#3a332f']))
for u,v,r in ((13.6,16.6,.3),(14.3,16.2,.2),(3.6,10.3,.24),(20.9,12.6,.28)): shroom(m,u,v,r,'#6a5cb0','#8fe06a')
[pumpkin(m,*q) for q in ((12.4,14.9,.3),(13,15.2,.22),(7.6,14.9,.26))]
m.back(); m.shade(np.full(x.shape,1.06)); m.save('Foret 4 - maison de la hag 24x18',.3,.99)
