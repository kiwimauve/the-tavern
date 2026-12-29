from lib2 import *
def hearth(m,x,y,side='n',w=1.4,on=True):
    dx,dy={'n':(0,.5),'s':(0,-.5),'w':(.5,0),'e':(-.5,0)}[side]; m.light(x+dx,y+dy,'fire')
    cv,R=m.canvas(),m.r; d=.62; z={'n':(x-w/2,y,w,d),'s':(x-w/2,y-d,w,d),'w':(x,y-w/2,d,w),'e':(x-d,y-w/2,d,w)}[side]; p=rect(*z,.03); on and glow(m,z[0]+z[2]/2,z[1]+z[3]/2,1.9,'#ff9a3a',120); shadow(cv,p,.08,.1,.05,150); cv.drawPath(p,F('#6f6a62')); cv.save(); cv.clipPath(p,True); [cv.drawPath(rect(z[0]+i*.36+R.uniform(-.04,.04),z[1]+j*.24,.34,.22,.05),F(lit('#8d877c',R.uniform(-.15,.12)))) for i in range(5) for j in range(7)]; cv.restore(); i=.16; q=(z[0]+i,z[1]+(0 if side=='n' else i),z[2]-2*i,z[3]-i) if side in 'ns' else (z[0]+(0 if side=='w' else i),z[1]+i,z[2]-i,z[3]-2*i); cv.drawPath(rect(*q),F('#17110d')); cv.drawPath(p,S('#23201b',.03))
    if on: u,v=q[0]+q[2]/2,q[1]+q[3]/2+(.04 if side=='n' else 0); log(m,u,v,.6,0 if side in 'ns' else 1.57,.05); [cv.drawPath(spline(blob(R,u,v,r,8,.3),True),F(c)) for r,c in ((.19,'#e2551c'),(.13,'#f7962a'),(.07,'#ffe08a'))]
def anvil(m,x,y): cv=m.canvas(); stump(m,x,y,.33); k=poly([(x-.36,y-.08),(x-.1,y-.13),(x+.24,y-.13),(x+.24,y+.13),(x-.1,y+.13),(x-.36,y+.08),(x-.44,y)]); shadow(cv,k,.05,.06,.03,140); cv.drawPath(k,F('#5b6167')); cv.drawPath(rect(x-.08,y-.1,.3,.1),F('#8a9198')); cv.drawPath(k,S('#1c1f22',.025))
def counter(m,x,y,w,h): cv=m.canvas(); table(m,x,y,w,h,'#7a4f2a',.03)
def rack(m,x,y,w=1.5): # weapons on a wall
    cv=m.canvas(); shadow(cv,rect(x,y,w,.3),.05,.07,.04,120); cv.drawPath(rect(x,y,w,.3,.02),F('#6d4826')); cv.drawPath(rect(x,y,w,.3,.02),S('#2a1b0e',.025))
    for i in range(int(w/.3)): u=x+.18+i*.3; cv.drawLine(u,y+.05,u,y+.62,S('#1c1f22',.075)); cv.drawLine(u,y+.05,u,y+.62,S('#b9c2c9' if i%2 else '#8a6a42',.045)); cv.drawLine(u-.07,y+.2,u+.07,y+.2,S('#c9a24a',.045)); i%2==0 and cv.drawPath(poly([(u-.07,y+.52),(u,y+.74),(u+.07,y+.52)]),F('#b9c2c9'))
def shield(m,x,y,r=.2,c='#9c3a34'): cv=m.canvas(); shadow(cv,oval(x,y,r),.05,.06,.03,130); cv.drawPath(oval(x,y,r),F('#8a9198')); cv.drawPath(oval(x,y,r*.8),F(c)); cv.drawLine(x-r*.7,y,x+r*.7,y,S('#d9b45f',.05)); cv.drawPath(oval(x,y,r*.22),F('#d9b45f')); cv.drawPath(oval(x,y,r),S('#1c1f22',.022))
def sign(m,x,y,k):
    cv=m.canvas(); p=rect(x-.36,y-.32,.72,.64,.08); shadow(cv,p,.12,.16,.06,170); cv.drawPath(p,F('#6d4826')); cv.drawPath(rect(x-.3,y-.26,.6,.52,.05),F('#e3cf9e')); cv.drawPath(p,S('#23160b',.03)); I='#3a2412'
    if k=='mug': cv.drawPath(rect(x-.16,y-.12,.22,.28,.03),F('#b5722a')); cv.drawPath(rect(x-.18,y-.19,.26,.1,.05),F('#fff8e6')); cv.drawPath(rect(x+.05,y-.05,.12,.14,.05),S(I,.03)); cv.drawPath(rect(x-.16,y-.14,.22,.3,.03),S(I,.022))
    elif k=='anvil': cv.drawPath(poly([(x-.22,y-.12),(x+.18,y-.12),(x+.18,y),(x+.06,y+.04),(x+.06,y+.1),(x+.14,y+.18),(x-.14,y+.18),(x-.06,y+.1),(x-.06,y+.04)]),F('#454b51'))
    elif k=='bag': cv.drawPath(spline([(x-.08,y-.1),(x-.19,y+.1),(x,y+.18),(x+.19,y+.1),(x+.08,y-.1)],True),F('#a8763a')); cv.drawPath(poly([(x-.12,y-.19),(x+.12,y-.19),(x+.06,y-.09),(x-.06,y-.09)]),F('#a8763a')); cv.drawLine(x-.09,y-.09,x+.09,y-.09,S('#d9423f',.04))
    elif k=='potion': cv.drawPath(oval(x,y+.06,.14),F('#4fae7c')); cv.drawPath(rect(x-.045,y-.2,.09,.16),F('#bfe3e0')); cv.drawPath(rect(x-.06,y-.23,.12,.06),F('#8a5a2b')); cv.drawPath(oval(x,y+.06,.14),S(I,.022))
    elif k=='bread': cv.drawPath(rect(x-.21,y-.09,.42,.21,.1),F('#c98a3f')); [cv.drawLine(x+d,y-.06,x+d-.05,y+.06,S('#8a5a20',.03)) for d in (-.09,.02,.13)]
    elif k=='shirt': cv.drawPath(poly([(x-.08,y-.18),(x+.08,y-.18),(x+.22,y-.06),(x+.14,y+.02),(x+.11,y-.02),(x+.11,y+.19),(x-.11,y+.19),(x-.11,y-.02),(x-.14,y+.02),(x-.22,y-.06)]),F('#5a6fae'))
    elif k=='sword': cv.drawLine(x-.14,y+.16,x+.17,y-.18,S('#8a9198',.06)); cv.drawLine(x-.15,y-.0,x+.02,y+.15,S('#c9a24a',.05))
    elif k=='coin': cv.drawPath(oval(x,y,.16),F('#e2b64c')); cv.drawPath(oval(x,y,.1),S('#8f6a1e',.03))
def awning(m,x,y,w,d,c,side='s'):
    cv=m.canvas(); z={'s':(x,y,w,d),'n':(x,y-d,w,d),'e':(x,y,d,w),'w':(x-d,y,d,w)}[side]; p=rect(*z,.04); shadow(cv,p,.16,.22,.09,170); cv.save(); cv.clipPath(p,True); cv.drawPath(p,F('#ece3cd')); L=w; n=max(3,round(L/.42)); s=L/n
    for i in range(0,n,2): cv.drawPath(rect(z[0]+i*s,z[1],s,d) if side in 'ns' else rect(z[0],z[1]+i*s,d,s),F(c))
    g={'s':((0,z[1]),(0,z[1]+d)),'n':((0,z[1]+d),(0,z[1])),'e':((z[0],0),(z[0]+d,0)),'w':((z[0]+d,0),(z[0],0))}[side]; cv.drawPath(p,skia.Paint(Shader=skia.GradientShader.MakeLinear(g,[col('#ffffff',60),col('#000000',90)]))); cv.restore(); cv.drawPath(p,S('#23160b',.03))
GOODS=[['#c9423a','#e2803a'],['#5d9a3f','#8fbf4f'],['#d9a94a','#c98a3f'],['#8a5ea0','#5a6fae'],['#d9cfb8','#b9c2c9'],['#b5722a','#8c5d31']]
def goods(m,x,y,w,h,k=None):
    cv,R=m.canvas(),m.r; k=k or R.choice(GOODS); cv.drawPath(rect(x,y,w,h,.02),F('#6d4826')); cv.drawPath(rect(x+.03,y+.03,w-.06,h-.06),F('#3a2412'))
    for _ in range(int(w*h*110)): u,v=x+R.uniform(.08,w-.08),y+R.uniform(.08,h-.08); q=R.uniform(.045,.07); cv.drawPath(oval(u,v,q),F(lit(R.choice(k),R.uniform(-.1,.15)))); cv.drawPath(oval(u,v,q),S('#1c120a',.01,150))
    cv.drawPath(rect(x,y,w,h,.02),S('#23160b',.022))
def stall(m,x,y,w=3,d=2,c='#b5423a',side='s'): # side: where the customers stand
    cv,R=m.canvas(),m.r; t=.75
    if side=='s': table(m,x,y+d-t,w,t); L=[(x+.1+i*(w-.2)/3,y+d-t+.1,(w-.2)/3-.06,t-.2) for i in range(3)]; a=(x-.05,y,w+.1,d-t+.1,'s')
    elif side=='n': table(m,x,y,w,t); L=[(x+.1+i*(w-.2)/3,y+.1,(w-.2)/3-.06,t-.2) for i in range(3)]; a=(x-.05,y+d,w+.1,d-t+.1,'n')
    elif side=='e': table(m,x+d-t,y,t,w); L=[(x+d-t+.1,y+.1+i*(w-.2)/3,t-.2,(w-.2)/3-.06) for i in range(3)]; a=(x,y-.05,w+.1,d-t+.1,'e')
    else: table(m,x,y,t,w); L=[(x+.1,y+.1+i*(w-.2)/3,t-.2,(w-.2)/3-.06) for i in range(3)]; a=(x+d,y-.05,w+.1,d-t+.1,'w')
    [goods(m,*z) for z in L]; awning(m,*a[:4],c,a[4])
def seats(m,x,y,r=.62,n=4,a0=.4): rtable(m,x,y,r); [stool(m,x+math.cos(a0+i*6.283/n)*(r+.3),y+math.sin(a0+i*6.283/n)*(r+.3)) for i in range(n)]; [mug(m,x+math.cos(a0+i*6.283/n)*r*.55,y+math.sin(a0+i*6.283/n)*r*.55) for i in range(n) if m.r.random()<.7]
def garden(m,x,y,w,h,vert=False):
    cv,R=m.canvas(),m.r; cv.drawPath(rect(x,y,w,h,.12),F('#5a4129')); n=int((w if vert else h)/.55)
    for i in range(n):
        t=.3+i*.55; (cv.drawLine(x+t,y+.15,x+t,y+h-.15,S('#6f5236',.26)) if vert else cv.drawLine(x+.15,y+t,x+w-.15,y+t,S('#6f5236',.26))); L=(h if vert else w)-.4; k=R.choice([('#6f9a3f','#a5c45f'),('#4f7f3a','#d9763a'),('#7f9f4f','#c9423a'),('#5f8a5a','#b9cf9a')])
        for j in range(int(L/.34)): u=.3+j*.34; a,b=(x+t,y+u) if vert else (x+u,y+t); [cv.drawPath(oval(a+R.gauss(0,.05),b+R.gauss(0,.05),R.uniform(.05,.09)),F(lit(k[0],R.uniform(-.2,.2)))) for _ in range(5)]; cv.drawPath(oval(a,b,.05),F(k[1]))
def trough(m,x,y,w=1.6,h=.6): cv=m.canvas(); shadow(cv,rect(x,y,w,h),.08,.1,.05,140); cv.drawPath(rect(x,y,w,h,.04),F('#7a5531')); cv.drawPath(rect(x+.09,y+.09,w-.18,h-.18,.03),F('#3f7f95')); cv.drawPath(rect(x,y,w,h,.04),S('#23160b',.028))
def lamp(m,x,y): m.light(x,y,'lantern'); cv=m.canvas(); glow(m,x,y,1.3,'#ffce7a',90); shadow(cv,oval(x,y,.17),.14,.2,.05,150); cv.drawPath(oval(x,y,.17),F('#3a3d42')); cv.drawPath(oval(x,y,.1),F('#ffe3a0')); cv.drawPath(oval(x,y,.17),S('#14161a',.025))
# ---- battlements
def rampart(m,x,y,w,h,sides='ns',st=None,c='#8f897d',sh=True):
    m.wall((x,y+h/2),(x+w,y+h/2)) if w>h else m.wall((x+w/2,y),(x+w/2,y+h))
    cv,R=m.canvas(),m.r; p=rect(x,y,w,h); sh and shadow(cv,p,.5,.62,.22,190); tex(m,st,p); cv.drawPath(p,S('#1c1a17',.05)); b=.34
    def mer(u,v,a,e): z=rect(u,v,a,e,.03); shadow(cv,z,.1,.13,.05,150); cv.drawPath(z,F(lit(c,R.uniform(-.06,.1)))); cv.drawPath(rect(u,v,a,e*.35,.03),F(lit(c,.25),120)); cv.drawPath(z,S('#23201b',.03))
    for s in sides:
        L=w if s in 'ns' else h; n=max(1,round(L/.95)); q=L/n
        for i in range(n):
            t=i*q+q*.18; mer(*{'n':(x+t,y,q*.64,b),'s':(x+t,y+h-b,q*.64,b),'w':(x,y+t,b,q*.64),'e':(x+w-b,y+t,b,q*.64)}[s])
def rtower(m,x,y,r,st,c='#8f897d',trap=True,flag=None):
    [m.wall((x-math.cos(a)*r*.8,y-math.sin(a)*r*.8),(x+math.cos(a)*r*.8,y+math.sin(a)*r*.8)) for a in (.4,1.447,2.494)]
    cv,R=m.canvas(),m.r; p=oval(x,y,r); shadow(cv,p,.6,.75,.25,200); tex(m,st,p); cv.save(); cv.clipPath(oval(x,y,r*.72),True); planks(m,x-r,y-r,2*r,2*r,False,'#7d5a36',.26,edge=False); cv.restore(); cv.drawPath(oval(x,y,r*.72),S('#0a0805',.12,110)); cv.drawPath(p,S('#1c1a17',.05)); n=max(8,round(2*3.1416*r/.95))
    for i in range(n): cv.save(); cv.translate(x,y); cv.rotate(i*360/n); w=2*3.1416*r/n*.6; z=rect(r-.4,-w/2,.42,w,.04); shadow(cv,z,.06,.08,.05,120); a=i*6.283/n; cv.drawPath(z,F(lit(c,-.18*math.cos(a-.785)+R.uniform(-.04,.05)))); cv.drawPath(z,S('#23201b',.03)); cv.restore()
    if trap: z=rect(x-.4,y-.4,.8,.8); cv.drawPath(z,F('#5a3c1f')); [cv.drawLine(x-.4+i*.2,y-.4,x-.4+i*.2,y+.4,S('#23160b',.02)) for i in range(1,4)]; cv.drawPath(z,S('#23160b',.04)); cv.drawPath(oval(x+.22,y,.06),S('#c9c2b2',.03))
    if flag: cv.drawPath(oval(x+r*.45,y-r*.45,.09),F('#c9a24a')); u,v=x+r*.45,y-r*.45; T_=[(u+t*1.7,v-.3+math.sin(t*6.3)*.09) for t in [i/8 for i in range(9)]]; B=[(u+t*1.7,v+.3+math.sin(t*6.3)*.09) for t in [i/8 for i in range(9)]]; k=poly(T_+[(u+1.35,v)]+B[::-1]); shadow(cv,k,.4,.5,.08,120); cv.drawPath(k,F(flag)); cv.save(); cv.clipPath(k,True); [cv.drawPath(rect(u+.25+i*.85,v-.6,.38,1.3),F('#000000',38)) for i in range(2)]; cv.drawPath(oval(u+.62,v,.15),F('#d9b45f')); cv.restore(); cv.drawPath(k,S('#23160b',.035)); cv.drawPath(oval(u,v,.1),F('#c9a24a')); cv.drawPath(oval(u,v,.1),S('#23160b',.025))
def dummy(m,x,y): cv=m.canvas(); log(m,x,y,1.1,0,.06); shadow(cv,oval(x,y,.24),.1,.13,.05,150); hay(m,x,y,.25,.25); cv.drawPath(oval(x,y,.25),S('#4a3a1c',.025))
def target(m,x,y): cv=m.canvas(); shadow(cv,oval(x,y,.42),.12,.16,.06,150); [cv.drawPath(oval(x,y,.42*k),F(c)) for k,c in ((1,'#d9c9a0'),(.76,'#b5423a'),(.52,'#ece3cd'),(.28,'#b5423a'))]; cv.drawPath(oval(x,y,.42),S('#23160b',.03))
def pillar(m,x,y,r=.34): cv=m.canvas(); z=rect(x-r,y-r,2*r,2*r,.03); shadow(cv,z,.14,.18,.08,160); cv.drawPath(z,F('#8f897d')); cv.drawPath(oval(x,y,r*.85),F('#b3ac9c')); cv.drawPath(oval(x-.05,y-.06,r*.5),F('#d1cab9',150)); cv.drawPath(z,S('#23201b',.03)); cv.drawPath(oval(x,y,r*.85),S('#23201b',.022))
def statue(m,x,y,r=.6): cv=m.canvas(); z=rect(x-r,y-r,2*r,2*r,.05); shadow(cv,z,.3,.4,.12,170); cv.drawPath(z,F('#9b9486')); cv.drawPath(rect(x-r*.8,y-r*.8,r*1.6,r*1.6,.04),F('#b8b1a1')); cv.drawPath(z,S('#23201b',.035)); k=spline(blob(m.r,x,y+.05,r*.55,9,.1),True); shadow(cv,k,.12,.16,.05,150); cv.drawPath(k,F('#7f8f8a')); cv.drawPath(oval(x,y-.1,r*.24),F('#a5b5ae')); cv.drawLine(x+.1,y,x+r*.75,y-r*.55,S('#5d6b67',.09)); cv.drawLine(x+.1,y,x+r*.75,y-r*.55,S('#a5b5ae',.05))
