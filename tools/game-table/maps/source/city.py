from lib4 import *
m=M(36,28,191); R=m.r; x,y=m.grid(); W_='#ffffff'; cx,cy=18,14; A_=1.24
q=np.hypot((x-cx)/A_,y-cy); wall=q-11.4; CD=lambda u,v:math.hypot((u-cx)/A_,v-cy)
riv=m.path_sdf([(-2,20.5),(3,22.6),(8,26),(12,29.5)],1.7)+(m.noise(1.6,4)-.5)*.8
rays=[(18,30,18,18.5),(18,9.5,18,-2),(-2,14,13,14),(23,14,38,14)]; rays+= [(18+math.cos(a)*r0*A_,14+math.sin(a)*r0,18+math.cos(a)*11*A_,14+math.sin(a)*11) for a in (.785,2.356,3.927,5.498) for r0 in (4.6,)]
rd=np.full(x.shape,99,np.float32); 
for a,b,c,d in rays: rd=np.minimum(rd,m.path_sdf([(a,b),((a+c)/2+R.uniform(-.2,.2)*(abs(a-c)>.1),(b+d)/2),(c,d)],.85))
ring=np.minimum.reduce([np.abs(q-k)*1.0-.36 for k in (5.0,7.9,10.75)]); mk=np.hypot((x-18)/1.35,y-20.6)-1.55; rd=np.minimum(np.minimum(rd,ring),mk); inside=sm(.1,-.1,wall)
m.a=m.grass(); fields=sm(.5,.55,m.noise(4,2)); 
cob=m.stones(.2,('#8f897d','#9d978a','#a8a194','#979084')); m.mix(m.dirt(('#7d7258','#8f8466','#a09472','#b0a481')),inside*.75); m.mix(m.dirt(),sm(.08,-.08,rd+(m.noise(.8,3)-.5)*.25)*(1-inside)); m.mix(cob,inside*sm(.06,-.06,rd)); m.mix(m.grass(),inside*sm(.1,.4,rd)*sm(.55,.7,m.noise(1.6,4)))
m.mix(m.dirt(('#8a7750','#a39064','#b8a678','#c9b98c')),sm(.3,.1,riv)); m.mix(m.water(sm(0,-.8,riv),('#7fa394','#4f8488','#35697a','#285468')),sm(.03,-.05,riv))
cv=m.canvas(); P=at_(m,rd); Rv=at_(m,riv); tufts(m,lambda u,v:CD(u,v)>12.3 and P(u,v)>.2 and Rv(u,v)>.4,1500,l=.1)
# fields around the city
for u,v,w,h,vv in ((1,1,3.4,2.6,0),(4.8,.8,2.6,2.2,1),(29.4,1,2.8,2.2,1),(32.6,1.4,2.8,3,0),(30.6,23.8,2.6,3,1),(33.4,22.6,2.2,2.6,0),(1,16.4,1.8,2.6,1)): cv.save(); cv.translate(u,v); cv.scale(.55,.55); garden(m,0,0,w/.55,h/.55,bool(vv)); cv.restore()
def mini(u,v,a,w,h,s=.36,c=None,ch=True): cv.save(); cv.translate(u,v); cv.rotate(math.degrees(a)); cv.scale(s,s); roof(m,-w/2,-h/2,w,h,c,R.random()<.3,ch,'h' if w>=h else 'v',.12); cv.restore()
H=[]
def free(u,v,r): return r*.62<P(u,v) and all(math.hypot(u-a,v-b)>(r+c)*.86 for a,b,c in H) and abs(u-18)+0>0 and not(12.6<u<23.4 and 9<v<18.6)
rows=[(k+s*(.36+.62),s) for k in (5.0,7.9,10.75) for s in (-1,1)]+[(6.45,0),(9.35,0)]
for r,_ in rows:
    if r>10.9: continue
    a=0
    while a<6.283:
        w,h=R.uniform(2.3,3.9),R.uniform(2.2,2.9); s=.38; u,v=cx+math.cos(a)*r*A_,cy+math.sin(a)*r; t=math.atan2(math.cos(a),-math.sin(a)*A_); rr=max(w,h)*s/2+.06
        if free(u,v,rr) and CD(u,v)<10.6: H.append((u,v,rr)); mini(u,v,t+R.uniform(-.06,.06),w,h,s)
        a+=(w*s*.55+.06)/r/1.1
for _ in range(5000):
    u,v=R.uniform(3,33),R.uniform(2,26); w,h=R.uniform(2,2.9),R.uniform(1.9,2.4); 
    if CD(u,v)<10.3 and len(H)<430 and free(u,v,w*.19+.05): H.append((u,v,w*.19+.05)); mini(u,v,math.atan2(math.cos(math.atan2(v-cy,(u-cx)/A_)),-math.sin(math.atan2(v-cy,(u-cx)/A_))*A_),w,h,.36,None,R.random()<.5)
print(len(H))
for _ in range(900):
    u,v=R.uniform(0,36),R.uniform(0,28); r=R.uniform(.16,.3) if CD(u,v)<11 else R.uniform(.3,.62)
    if (CD(u,v)<10.6 or CD(u,v)>12.6) and P(u,v)>r*.7+.05 and Rv(u,v)>r+.2 and all(math.hypot(u-a,v-b)>r+c*.8 for a,b,c in H) and not(12.6<u<23.4 and 9<v<18.6) and (CD(u,v)<11 or (R.random()<.3 and not(u<8 and v<4) and not(u>29 and (v<5 or v>22)))): H.append((u,v,r)); tree(m,u,v,r)
# market square
for i in range(10):
    a=i*.628+.31; u,v=18+math.cos(a)*1.65,20.6+math.sin(a)*1.05; cv.save(); cv.translate(u,v); cv.scale(.24,.24); stall(m,-1.5,-1,3,2,['#b5423a','#3f6a8a','#5d8a4a','#c98a3f','#7a5a9a'][i%5],'s' if v<20.6 else 'n'); cv.restore()
cv.save(); cv.translate(18,20.6); cv.scale(.26,.26); fountain(m,0,0,2); cv.restore()
# the castle, taken from its own map
im=cv2.imdecode(np.fromfile('/home/claude/maps/out/Ville 3 - château 36x32.jpg',np.uint8),1)[...,::-1]; im=im[20:3040,90:3510]; im=cv2.resize(im,(900,795),interpolation=cv2.INTER_AREA); im=np.dstack([im,np.full(im.shape[:2],255,np.uint8)]); z=skia.Rect.MakeXYWH(13.5,9.95,9,7.95); k=rect(13.5,9.95,9,7.95,.25); cv.save(); cv.clipPath(k,True); cv.drawImageRect(skia.Image.fromarray(np.ascontiguousarray(im),colorType=skia.kRGBA_8888_ColorType),z,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)); cv.restore()
# city wall and gates
def el(r): k=skia.Path(); k.addOval(skia.Rect.MakeLTRB(cx-r*A_,cy-r,cx+r*A_,cy+r)); return k
W1=el(11.4); cv.save(); cv.translate(.2,.26); cv.drawPath(W1,S('#0a0c08',.62,130,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,.12))); cv.restore(); cv.drawPath(W1,S('#23201b',.62)); cv.drawPath(W1,S('#9d978a',.54)); cv.drawPath(W1,S('#837e73',.26)); n=150
for i in range(n):
    a=i*6.2832/n; [cv.drawPath(oval(cx+math.cos(a)*r*A_,cy+math.sin(a)*r,.065),F('#b8b1a1')) or cv.drawPath(oval(cx+math.cos(a)*r*A_,cy+math.sin(a)*r,.065),S('#23201b',.014)) for r in (11.17,11.63)]
st=m.stones(.3)
def tw(u,v,s): cv.save(); cv.translate(u,v); cv.scale(s,s); p=oval(0,0,2); shadow(cv,p,.6,.75,.25,200); cv.drawPath(p,F('#8f897d')); planks_=oval(0,0,1.4); cv.save(); cv.clipPath(planks_,True); planks(m,-2,-2,4,4,False,'#7d5a36',.3,edge=False); cv.restore(); cv.drawPath(planks_,S('#23201b',.08)); [cv.save() and (cv.rotate(i*30),cv.drawPath(rect(1.55,-.27,.45,.54,.05),F('#aaa394')),cv.drawPath(rect(1.55,-.27,.45,.54,.05),S('#23201b',.05)),cv.restore()) for i in range(12)]; cv.drawPath(p,S('#1c1a17',.07)); cv.restore()
for i in range(16):
    a=i*.3927+.196; tw(cx+math.cos(a)*11.4*A_,cy+math.sin(a)*11.4,.3)
for u,v,hz in ((18,25.4,1),(18,2.6,1),(18-11.4*A_,14,0),(18+11.4*A_,14,0)):
    z=rect(u-.55,v-.5,1.1,1) ; shadow(cv,z,.16,.2,.08,170); cv.drawPath(z,F('#98917f')); cv.drawPath(z,S('#23201b',.04)); g=rect(u-.32,v-.5,.64,1) if hz else rect(u-.55,v-.32,1.1,.64); cv.drawPath(g,F('#5f584c')); cv.drawPath(g,S('#23201b',.03)); [tw(u+(d if hz else 0),v+(0 if hz else d),.3) for d in (-.75,.75)]
for u,v,a,w,h in ((12.6,26.6,.1,3,2.2),(23.4,26.9,-.1,3.2,2.3),(25.6,26.4,.2,2.4,2),(34.9,12.4,.05,2.6,2.1),(34.4,15.7,0,3,2.2),(16.2,.7,.05,2.6,2.1),(8.6,1.4,.3,3,2.2),(1.2,12.3,0,2.8,2.2)): mini(u,v,a,w,h,.38)
m.save('Ville 0 - vue d ensemble 36x28',.14)
