from lib4 import *
m=M(36,24,71); R=m.r; m.sight=1; x,y=m.grid(); W_='#ffffff'
way=[(-2,15),(4,14.4),(9,16),(14,14.2),(18.4,11.6),(24,11.8),(29,9.4),(33,10.3),(38,9.4)]
rd=m.path_sdf(way,1.7)+(m.noise(1.1,4)-.5)*1.0; st=m.path_sdf([(20,-2),(18.6,3),(20.6,7.5),(20.4,12),(22.4,16),(21.6,20),(23.4,26)],1.5)+(m.noise(1.5,4)-.5)*1.0; gl=m.sdf(lambda c:c.drawPath(oval(29,17.6,4,3.2),F(W_)))+(m.noise(2,4)-.5)*1.6; cl=m.sdf(lambda c:c.drawPath(oval(8.5,7,3.2,2.6),F(W_)))+(m.noise(2,4)-.5)*1.4
m.a=ffloor(m,.45); m.mix(m.grass(('#4a6a2c','#5f8238','#769a48','#8fb05a')),.8*sm(.3,-1,np.minimum(gl,cl))); m.mix(m.dirt(('#5f4b30','#755d3c','#8a7049','#9b8258')),.92*sm(.2,-.2,rd)); m.shade(1-.18*np.exp(-(rd/.1)**2))
m.mix(m.dirt(('#5c5342','#73694f','#8a7f60','#9a906f')),sm(.32,.12,st)); m.shade(1-.4*np.exp(-((st-.02)/.08)**2)); m.mix(m.water(sm(0,-.9,st),('#7ba092','#4f8488','#356a78','#275766')),sm(.03,-.05,st))
P,Q,G,K=at_(m,rd),at_(m,st),at_(m,gl),at_(m,cl); litter(m,lambda u,v:Q(u,v)>.2,5200); tufts(m,lambda u,v:Q(u,v)>.25 and P(u,v)>.2,1500,('#3f5a26','#5a7a35','#7d9a4a')); flowers(m,lambda u,v:min(G(u,v),K(u,v))<-.2 and P(u,v)>.3,900,('#e9e4f2','#a58bd0','#e7c34b')) ; cv=m.canvas()
for _ in range(500):
    u,v=R.random()*36,R.random()*24
    if -.1<Q(u,v)<.35 and P(u,v)>.5: rock(m,u,v,R.uniform(.08,.28),R.choice(['#77756c','#8a867a']),0,1)
for u,v,r in ((19.7,12.0,.36),(20.5,11.45,.4),(21.25,11.95,.38),(20.3,12.6,.3)): rock(m,u,v,r,'#969186')
T=[(8.5,7,2.4),(29,17.6,2.4)]
# old standing stones in the first glade, ring of mushrooms in the second
for i in range(8): a=i*.785+.2; u,v=8.5+math.cos(a)*2,7+math.sin(a)*1.75; rock(m,u,v,R.uniform(.3,.45),'#8d8b80',0,1)
table(m,7.8,6.5,1.4,1,'#8d8b80') if 0 else rock(m,8.5,7,.62,'#a09c8e',0,1)
for i in range(15): a=i*6.283/15; shroom(m,29+math.cos(a)*1.55,17.6+math.sin(a)*1.4,R.uniform(.09,.17),R.choice(['#b04a3e','#c9604a']))
log(m,14.6,17.8,4.6,.5,.36,'#5f4a34'); [bush(m,14.6+d,17.8+d*.55+.3,.2,DK[0]) for d in (-1.6,.3,1.4)]; stump(m,17.6,19.5,.5)
scatter(m,44,(.35,.6),lambda u,v,r:P(u,v)>r+.1 and Q(u,v)>r+.2 and K(u,v)>.2,lambda u,v,r:fern(m,u,v,r,R.choice(['#4f7a36','#5f8a3a','#3f6a3a'])),[],.1)
scatter(m,18,(.15,.5),lambda u,v,r:P(u,v)>r and Q(u,v)>r+.3 and min(G(u,v),K(u,v))>.4,lambda u,v,r:rock(m,u,v,r,'#7d7a70',0,1),[],.3)
L=[]; scatter(m,74,(1.05,2.0),lambda u,v,r:P(u,v)>r*.72 and Q(u,v)>r*.5 and min(G(u,v),K(u,v))>r*.75 and not(12<u<17.5 and 16<v<19.6),lambda u,v,r:L.append((u,v,r)),T,0,.66)
for u,v,r in sorted(L,key=lambda t:t[1]+t[2]*.3): tree(m,u,v,r,R.choice(DK+LEAF[1:3]))
# signpost
shadow(cv,rect(12.3,12.75,1.3,.28),.1,.16,.05,160); cv.drawPath(poly([(12.3,12.78),(13.4,12.7),(13.65,12.88),(13.42,13.04),(12.3,13.02)]),F('#93703f')); cv.drawPath(poly([(12.3,12.78),(13.4,12.7),(13.65,12.88),(13.42,13.04),(12.3,13.02)]),S('#23160b',.03)); cv.drawPath(oval(12.55,12.9,.11),F('#5a3c1f')); cv.drawPath(oval(12.55,12.9,.11),S('#23160b',.025))
m.back(); m.shade(1-.12*m.noise(5,3)); m.save('Foret 1 - sentier 36x24',.22,.99)
