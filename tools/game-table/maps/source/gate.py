from lib4 import *
m=M(36,28,131); R=m.r; x,y=m.grid(); W_='#ffffff'
st=m.stones(.24); wt=m.stones(.3,('#7f7a70','#8f897d','#9d978a','#88827a'),jit=.35,gap=.02,sx=1.5)
out=m.path_sdf([(18,22),(17.6,24.5),(18.4,30)],2.8)+(m.noise(1.2,4)-.5)*1; out=np.minimum(out,m.path_sdf([(18,25.4),(11,25.8),(4,24.4),(-2,25)],1.3)+(m.noise(1,4)-.5)*.8)
moat=np.maximum(np.abs(y-18.6)-1.75,-9)+(m.noise(1.6,4)-.5)*.9
m.a=m.grass(); m.mix(m.dirt(),sm(.12,-.12,out)); m.shade(1-.2*np.exp(-(out/.07)**2))
m.mix(m.dirt(('#7d7055','#8f8163','#a19273','#b3a583')),sm(.42,.2,moat)); m.shade(1-.38*np.exp(-((moat-.03)/.09)**2)); m.mix(m.water(sm(0,-1.5,moat),('#7fa394','#4f8488','#35697a','#285468')),sm(.03,-.05,moat))
# the city, inside the wall
cob=m.stones(.23,('#857f74','#938d81','#a19a8d','#8b867c','#aaa294')); big=m.stones(.34,('#98917f','#a69e8b','#b3ab97'),sx=1.4,jit=.4); inside=sm(13.02,12.98,y); m.mix(cob,inside); road=sm(.06,-.06,np.minimum(np.abs(x-18)-2,np.abs(y-9)-1.3+(x*0))); m.mix(big,inside*road); m.shade(1-.18*inside*np.exp(-((np.minimum(np.abs(x-18)-2,np.abs(y-9)-1.3))/.06)**2)); m.shade(1-.22*inside*sm(.55,.75,m.noise(1.8,4)))
cv=m.canvas(); P=at_(m,out); MO=at_(m,moat); tufts(m,lambda u,v:v>21 and P(u,v)>.2,1700); flowers(m,lambda u,v:v>21.6 and P(u,v)>.4,40)
for _ in range(500):
    u,v=R.random()*36,R.uniform(15.8,21.6)
    if -.2<MO(u,v)<.35 and v>17: reeds(m,u,v,8) if R.random()<.5 else rock(m,u,v,R.uniform(.08,.26),'#8d887c')
[lily(m,u,v,R.uniform(.13,.22)) for u,v in ((4.2,18.4),(4.7,18.9),(11,19.3),(27,18),(27.5,18.5),(32.4,19),(9.8,18.2))]
for u,v,r in ((3,23,1.3),(6.4,22.4,1),(9.2,27,1.2),(28.5,23.2,1.4),(31.6,25.6,1.6),(34.8,23,1.2),(25,26.6,1.1),(13,23.2,.8)): tree(m,u,v,r)
# lower bank wall under the rampart, then the rampart: y 12.5 to 15.5
rampart(m,-1,12.5,38,3,'ns',wt)
# bridge, then the gate passage
tex(m,big,rect(16,15.4,4,6.2)); shadow(cv,poly([(20,15.6),(20.02,21.4)]),.1,.1,.2,150)
planks(m,16,16.6,4,4.6,False,'#8a6238',.3,seams=False); [ (shadow(cv,rect(u,16.3,.28,5.1),.14,.18,.06,150),cv.drawPath(rect(u,16.3,.28,5.1,.03),F('#6d4826')),cv.drawPath(rect(u,16.3,.28,5.1,.03),S('#23160b',.03))) for u in (15.86,19.86)]
for u in (16.15,19.85): [cv.drawPath(oval(u,16.6-.0+i*.22,.07,.11),S('#3a3d42',.045)) for i in range(18)]
# gatehouse floor open to the sky: passage 16-20, guard rooms on both sides
for q in ((11,11.5,5,5),(20,11.5,5,5)): tex(m,st,rect(*q)); planks(m,q[0]+.5,q[1]+.5,4,4,False,'#8d6237',.27); floor_shadow(m,q[0]+.5,q[1]+.5,4,4)
tex(m,big,rect(16,11.5,4,5)); cv.drawPath(rect(16,11.5,4,5),F('#0a0805',45))
bed(m,11.7,12.2,.9,1.7,'#3f6a8a'); rack(m,13.1,12.15,1.8); rtable(m,13.4,14.6,.5); stool(m,12.7,14.9); stool(m,14.1,14.8); stool(m,13.3,13.8); LIB or chest(m,12,15.6); barrel(m,15.05,15.5,.3); hearth(m,24.86,14,'e',1.3); table(m,21.2,13.6,1.6,.85); stool(m,21.6,13.2); stool(m,22.4,14.8); shelf(m,20.7,12.1,2,.4); crate(m,23.9,12.6,.6); crate(m,23.2,12.5,.6,.1); sack(m,20.9,15.6); sack(m,21.4,15.7,.2)
walls(m,11,11.5,5,5,[('e',2,1)],[('n',2,1)],.55,'#8a8479',True); walls(m,20,11.5,5,5,[('w',2,1)],[('n',2,1)],.55,'#8a8479',True)
for yy in (11.9,16.1): [cv.drawPath(oval(16.35+i*.367,yy,.075),F('#4a4e54')) or cv.drawPath(oval(16.35+i*.367,yy,.075),S('#14161a',.025)) for i in range(10)]; cv.drawLine(16.2,yy,19.8,yy,S('#14161a',.11)); cv.drawLine(16.2,yy,19.8,yy,S('#5b6167',.06))
rtower(m,11,16.2,2.0,wt,flag='#a83a34'); rtower(m,25,16.2,2.0,wt,flag='#a83a34'); rtower(m,1.6,14.6,2.1,wt); rtower(m,34.4,14.6,2.1,wt)
for u in (6.3,29.7): cv.drawPath(rect(u-.5,13.3,1,1.2),F('#5a3c1f')); [cv.drawLine(u-.5,13.4+i*.2,u+.5,13.4+i*.2,S('#23160b',.03)) for i in range(6)]; cv.drawPath(rect(u-.5,13.3,1,1.2),S('#23160b',.04)); shadow(cv,oval(u+1.6,13.9,.35),.1,.1,.05,120); fire(m,u+1.6,13.9,.24,False)
# houses, stable
for q in ((.6,1,6,5,'h'),(8,.6,6,5.4,'v'),(22.4,.8,5.4,5,'h'),(29.6,.6,5.6,5.6,'v')): roof(m,*q[:4],None,R.random()<.4,True,q[4])
planks(m,2.4,10.6,0,0) if 0 else None
# stable on the west, open; carter's yard on the east
tex(m,m.dirt(('#6f5a3c','#80694a','#927a58','#a58c66')),rect(29,10.4,6.4,1.5)) if 0 else None
roof(m,3,10.4,5,1.7,'#7d5a3c',False,False,'h',.05); [hay(m,2.2,11.4,.4,.35)]; trough(m,8.3,11.5,1.5,.55); hay(m,8.9,10.6,.6,.35)
awning(m,28.4,10.9,4.2,1.3,'#3f7f95'); [crate(m,u,v,.6,a) for u,v,a in ((33.3,11.6,.1),(34,11.5,.3),(33.6,10.9,.0))]; barrel(m,34.8,11.4); barrel(m,27.6,11.6)
cart(m,22.8,8.4,.1,'hay'); cart(m,17.2,25.9,1.5,'sack'); sign(m,7.4,6.6,'mug'); sign(m,22.9,6.5,'shirt'); lamp(m,15.6,6.6); lamp(m,20.4,6.6); lamp(m,15.4,22.2); lamp(m,20.6,22.2); [barrel(m,u,v) for u,v in ((7.2,1.6),(7.2,2.4),(14.7,5.4))]; crate(m,21.4,5.3,.7,.1); tree(m,28.7,3,.7) if 0 else None
m.save('Ville 1 - portail 36x28',.1)
