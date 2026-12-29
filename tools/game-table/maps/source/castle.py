from lib4 import *
m=M(36,32,167); R=m.r; x,y=m.grid(); W_='#ffffff'
wt=m.stones(.3,('#7f7a70','#8f897d','#9d978a','#88827a'),jit=.35,gap=.02,sx=1.5); big=m.stones(.36,('#98917f','#a69e8b','#b3ab97','#a39a86'),sx=1.4,jit=.4); cob=m.stones(.23,('#857f74','#938d81','#a19a8d','#8b867c','#aaa294')); fl=m.stones(.5,('#9c9484','#a89f8d','#b4ab98'),jit=.12,gap=.012)
rx=lambda a,b,c,d:np.maximum(np.maximum(a-x,x-c),np.maximum(b-y,y-d))
curt=rx(4,3.5,32,27.5); moat=np.maximum(curt-2.7,-(curt-.35))+(m.noise(1.6,4)-.5)*.35
m.a=m.grass(); streets=rx(-1,29.9,37,34); m.mix(cob,sm(.1,-.1,streets)); m.mix(big,sm(.05,-.05,np.maximum(np.abs(x-18)-2,27-y)))
m.mix(wt*.8,sm(.42,.38,np.abs(moat)-.0)*sm(-.05,.0,moat)) ; m.shade(1-.4*np.exp(-((moat-.02)/.1)**2)); m.mix(m.water(sm(0,-1.2,moat),('#6f9a94','#4a7f88','#336677','#264f63')),sm(.02,-.04,moat))
yard=rx(4,3.5,32,27.5); gy_=sm(.0,-.05,yard); m.mix(m.dirt(('#7d705a','#8f8169','#a09178','#b0a188')),gy_); m.mix(m.grass(),gy_*sm(.5,.62,m.noise(3,4))*.9); ways=np.minimum(np.maximum(np.abs(x-18)-1.6,16-y),np.minimum(np.maximum(np.abs(y-19)-1,np.abs(x-18)-11.5),np.abs(np.hypot(x-18,y-21.4)-2.4)-.7)); m.mix(cob,gy_*sm(.1,-.1,ways+(m.noise(.8,3)-.5)*.3))
cv=m.canvas(); Yw=at_(m,ways); tufts(m,lambda u,v:5.8<u<30.2 and 16.4<v<25.6 and Yw(u,v)>.4,500)
[lily(m,u,v,R.uniform(.13,.22)) for u,v in ((2.6,9),(2.9,9.5),(33.6,20),(33.3,20.6),(8,29),(26.6,29.1),(12,2),(12.6,1.7))]
# keep: great hall 13-23 x 5-15, wings
hall=(12,5,12,10); L_=(6,5,6,10); Rr=(24,5,6,10)
tex(m,fl,rect(*hall)); planks(m,6,5,6,5,False,'#8d6237',.27); tex(m,big,rect(6,10,6,5)); planks(m,24,5,6,5,True,'#7d5a36',.27); tex(m,wt,rect(24,10,6,5))
for q in (hall,(6,5,6,5),(6,10,6,5),(24,5,6,5),(24,10,6,5)): floor_shadow(m,*q,130)
rug(m,17,7.2,2,7.7,'#8c2f34','#d9b45f'); 
planks(m,15.6,5.3,4.8,1.9,False,'#6d4826',.24); rug(m,16.2,5.5,3.6,1.5,'#8c2f34','#d9b45f'); 
for u,s in ((18,1.15),(16.8,.8),(19.2,.8)): z=rect(u-.42*s,5.6,.84*s,.85*s,.06); shadow(cv,z,.1,.13,.05,150); cv.drawPath(z,F('#c9a24a' if s>1 else '#7a5531')); cv.drawPath(rect(u-.3*s,5.75,.6*s,.6*s,.05),F('#8c2f34')); cv.drawPath(rect(u-.42*s,5.55,.84*s,.2*s,.05),F('#e2c06a' if s>1 else '#9c7244')); cv.drawPath(z,S('#23160b',.03))
for u in (13.9,21.0): table(m,u,8.2,1.1,5.4,'#7a4f2a'); [stool(m,u+d,8.6+i*.78,.18) for i in range(7) for d in (-.28,1.38)]; [mug(m,u+R.uniform(.2,.9),8.5+i*.62) for i in range(8)]; [goods(m,u+.3,9.2+i*1.6,.5,.4) for i in range(3)]
[pillar(m,u,v) for u in (16.1,19.9) for v in (8.3,10.7,13.1)]; hearth(m,12.24,10,'w',2.2); hearth(m,23.76,10,'e',2.2)
# chambers: bedroom, kitchen, library, armoury
bed(m,8.2,5.35,1.7,2.1,'#7a2f5a'); rug(m,7.7,7.6,2.8,1.6,'#3f4f8a'); chest(m,6.7,5.8); shelf(m,6.35,7.2,.45,1.8); table(m,10.5,5.5,1.1,.7); stool(m,11,6.5); candle(m,11.1,5.8)
hearth(m,6.24,12.4,'w',2); table(m,8.3,11.4,1.9,1); goods(m,8.5,11.6,.6,.5); goods(m,9.4,11.6,.6,.5); [barrel(m,6.7+i*.72,14.4,.32) for i in range(4)]; sack(m,11.4,14.4); sack(m,10.9,14.5); shelf(m,8.2,10.2,3,.4,'pot'); stool(m,9.2,12.8)
[shelf(m,24.7+i*1.6,5.3,.45,2.6) for i in range(0,3)]; shelf(m,24.6,9.3,3,.42); table(m,28.0,8.3,1.3,.8) if 0 else rtable(m,28.5,8.4,.55); stool(m,27.8,8.8); candle(m,28.5,8.35); rug(m,25.5,8.15,1.8,.9,'#4a6a3a')
rack(m,24.5,10.3,2.2); rack(m,27.2,10.3,2.2); [shield(m,29.6,12+i*.55,.21,c) for i,c in enumerate(('#9c3a34','#3f5a8a','#4f7a3a'))]; table(m,25.4,12.6,2.2,.9); [crate(m,24.7+i*.75,14.3,.62) for i in range(3)]
W_t=.5; g='#8a8479'
walls(m,6,5,6,5,[('s',4,1)],[('w',2,1)],W_t,g,True); walls(m,6,10,6,5,[('s',2,1)],[('w',.8,1)],W_t,g,True); walls(m,24,5,6,5,[('s',1,1)],[('e',2,1)],W_t,g,True); walls(m,24,10,6,5,[('s',3,1)],[('e',3.2,1)],W_t,g,True)
walls(m,12,5,12,10,[('s',5,2),('w',3,1),('w',8,1),('e',3,1),('e',8,1)],[('n',1.5,1.4),('n',9.1,1.4),('s',1.6,1.2),('s',9.2,1.2)],.6,g,True)
[planks(m,17-.2,15.35+i*.32,2.4,.32,False,'#8f897d',.32,seams=False) for i in range(2)]; [ (cv.drawPath(rect(u,15.35,.45,1.5),F('#a83a34')),cv.drawPath(rect(u,15.35,.45,1.5),S('#23160b',.03)),cv.drawPath(oval(u+.22,16,.13),F('#d9b45f'))) for u in (16,19.55)]
# courtyard
fountain(m,18,21.4,1.4); roof(m,6.2,21.6,5.4,3.6,'#7d5a3c',False,False,'h',.1); hay(m,12.4,24.6,.7,.5); trough(m,12,22,.6,1.6); cart(m,8.2,19.8,.1,'hay'); fence(m,[(6,21),(12,21)]) if 0 else None
roof(m,24.8,21.4,5,4,'#59656d',False,False,'v',.12); cv.drawPath(oval(27.3,23.4,.3),F('#e2b64c')); [cv.drawLine(27.3+math.cos(a)*.38,23.4+math.sin(a)*.38,27.3+math.cos(a)*.56,23.4+math.sin(a)*.56,S('#e2b64c',.08)) for a in [i*.785 for i in range(8)]]; cv.drawPath(oval(27.3,23.4,.3),S('#6b4a10',.025))
garden(m,21.4,24 if 0 else 23.6,2.6,1.9); well(m,13.2,17.4,.6); [dummy(m,u,17.3) for u in (24,25.6)]; [target(m,u,17.1) for u in (28.2,29.4)]; rack(m,21.4,16.2,1.8); [bush(m,u,16.4,.38,LEAF[2],'#d9627a') for u in (14.6,15.4,20.8 if 0 else 14.0)]
for u,v,r in ((7.2,17.4,.9),(22.6,21.5,.7),(13.2,20,.6)): tree(m,u,v,r)
[lamp(m,u,v) for u,v in ((15.8,17.6),(20.2,17.6),(15.8,25),(20.2,25))]
# curtain wall 1.5 wide, towers, gate
rampart(m,4,3.5-0,28,1.0,'n',wt); rampart(m,4,3.5,1.4,24,'w',wt); rampart(m,30.6,3.5,1.4,24,'e',wt); rampart(m,4,26,12,1.5,'s',wt); rampart(m,20,26,12,1.5,'s',wt)
planks(m,16.2,27.6,3.6,2.9,False,'#8a6238',.3,seams=False); [(shadow(cv,rect(u,27.5,.26,3.1),.12,.16,.06,150),cv.drawPath(rect(u,27.5,.26,3.1),F('#6d4826')),cv.drawPath(rect(u,27.5,.26,3.1),S('#23160b',.03))) for u in (16.05,19.7)]
tex(m,big,rect(16,25.6,4,2)); cv.drawPath(rect(16,25.6,4,2),F('#0a0805',60)); [ (cv.drawPath(oval(16.3+i*.378,yy,.075),F('#4a4e54')),cv.drawPath(oval(16.3+i*.378,yy,.075),S('#14161a',.025))) for yy in (25.9,27.3) for i in range(10)]
for u,v,r in ((4.2,3.9,2.1),(31.8,3.9,2.1),(4.2,26.9,2.1),(31.8,26.9,2.1)): rtower(m,u,v,r,wt,flag='#a83a34' if v<9 else None)
rtower(m,15,26.8,1.6,wt,flag='#a83a34'); rtower(m,21,26.8,1.6,wt)
m.save('Ville 3 - chateau 36x32',.1)
