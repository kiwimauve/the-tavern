from lib3 import *
DK=[('#14231a','#24402b','#3a5e38','#5b8049'),('#1a2415','#34482300'[:7],'#526d31','#7a9244'),('#16241f','#2a4738','#416a4e','#66906a')]
SW=[('#1c2216','#384026','#565f35','#7b8248'),('#1b2520','#33463a','#4c6450','#6f876a')]
WI=[('#1d1a20','#3a3440','#57505f','#7b7383'),('#241d18','#46382c','#665443','#8a7660')]
def ffloor(m,g=.5,leaf=True): # the ground of a forest: moss and dead leaves
    a=m.dirt(('#3f3322','#55452e','#6b583a','#7d6845')); b=m.grass(('#33491f','#43602a','#557535','#698a42')); a+=(b-a)*sm(g-.12,g+.14,m.noise(2.6,5))[...,None]; return a
def litter(m,ok,n,cols=('#7d5a2c','#9a6a30','#6b4a22','#b07c3a','#5a6b2c')):
    cv,R=m.canvas(),m.r
    for _ in range(n):
        x,y=R.random()*m.w,R.random()*m.h
        if ok(x,y): cv.save(); cv.translate(x,y); cv.rotate(R.random()*360); cv.drawPath(oval(0,0,R.uniform(.035,.07),R.uniform(.018,.034)),F(lit(R.choice(cols),R.uniform(-.2,.15)),220)); cv.restore()
def fern(m,x,y,r,c='#4f7a36'):
    cv,R=m.canvas(),m.r; n=R.randint(6,9); a0=R.random()*6; glowless=oval(x,y,r*.7); shadow(cv,glowless,.06,.08,.1,90)
    for i in range(n):
        a=a0+i*6.283/n+R.uniform(-.2,.2); l=r*R.uniform(.75,1.05); b=R.uniform(-.35,.35); p=[(x+math.cos(a+b*t)*l*t,y+math.sin(a+b*t)*l*t) for t in (0,.35,.7,1)]; k=lit(c,R.uniform(-.2,.2)); cv.drawPath(spline(p),S(lit(k,-.35),.03))
        for j in range(2,11): t=j/11; u,v=x+math.cos(a+b*t)*l*t,y+math.sin(a+b*t)*l*t; q=l*.3*(1-t)+.03; [cv.drawLine(u,v,u+math.cos(a+b*t+s*1.0)*q,v+math.sin(a+b*t+s*1.0)*q,S(lit(k,.12 if s<0 else -.08),.038)) for s in (-1,1)]
def skull(m,x,y,s=1): cv=m.canvas(); cv.save(); cv.translate(x,y); cv.scale(s,s); p=oval(0,0,.16,.18); shadow(cv,p,.06,.08,.04,150); cv.drawPath(p,F('#ded5bd')); cv.drawPath(rect(-.09,.1,.18,.11,.03),F('#ded5bd')); [cv.drawPath(oval(d,.01,.045),F('#1c1510')) for d in (-.065,.065)]; cv.drawPath(p,S('#3a3020',.018)); cv.restore()
def cauldron(m,x,y,r=.55,c='#7fd957',fire_=True):
    m.light(x,y,'green')
    cv,R=m.canvas(),m.r; fire_ and [log(m,x+math.cos(a)*r*1.0,y+math.sin(a)*r*1.0,r*.9,a,.08) for a in (.3,1.35,2.4,3.45,4.5,5.55)]; fire_ and [cv.drawPath(spline(blob(R,x+math.cos(a)*r*.95,y+math.sin(a)*r*.95,r*.2,7,.3),True),F('#f08a2a',220)) for a in (.8,1.9,3,4,5)]; glow(m,x,y,r*4,c,120); shadow(cv,oval(x,y,r),.12,.16,.08,170); cv.drawPath(oval(x,y,r),F('#2b2e31')); cv.drawPath(oval(x-r*.05,y-r*.06,r*.93),S('#5b6167',.06)); cv.drawPath(oval(x,y,r*.8),F(lit(c,-.4))); cv.drawPath(oval(x-.02,y-.02,r*.72),F(c)); 
    for _ in range(9): a,d=R.random()*6.3,R.random()*r*.55; q=R.uniform(.03,.09)*r*2; cv.drawPath(oval(x+math.cos(a)*d,y+math.sin(a)*d,q),F(lit(c,.35),190)); cv.drawPath(oval(x+math.cos(a)*d,y+math.sin(a)*d,q),S(lit(c,-.35),.014))
    cv.drawPath(oval(x,y,r),S('#0e1012',.03)); cv.drawLine(x+r*.1,y,x+r*1.25,y-r*.75,S('#23160b',.09)); cv.drawLine(x+r*.1,y,x+r*1.25,y-r*.75,S('#8a6a42',.055))
def pumpkin(m,x,y,r=.26): cv=m.canvas(); shadow(cv,oval(x,y,r),.07,.09,.05,140); cv.drawPath(oval(x,y,r,r*.88),F('#c46a22')); [cv.drawPath(oval(x,y,r*k,r*.88),S('#7d3d10',.018)) for k in (.35,.72)]; cv.drawPath(oval(x-r*.3,y-r*.3,r*.3),F('#ffffff',40)); cv.drawPath(oval(x,y,r,r*.88),S('#3f1d08',.022)); cv.drawPath(oval(x,y,.05),F('#4f6a2a'))
def cage(m,x,y,w=1.3,h=1.3,inside=None):
    cv=m.canvas(); cv.drawPath(rect(x,y,w,h),F('#1a1410',120)); inside and inside(); shadow(cv,rect(x,y,w,.08),.08,.1,.04,150); n=int(w/.2); [ (cv.drawLine(x+i*w/n,y,x+i*w/n,y+h,S('#14100c',.06)),cv.drawLine(x+i*w/n,y,x+i*w/n,y+h,S('#7a6a58',.03))) for i in range(n+1)]; cv.drawPath(rect(x,y,w,h),S('#14100c',.12)); cv.drawPath(rect(x,y,w,h),S('#6b5a48',.075))
def circle_(m,x,y,r,c='#c9423a'):
    cv=m.canvas(); glow(m,x,y,r*1.5,c,90); [cv.drawPath(oval(x,y,r*k),S(c,w,220)) for k,w in ((1,.06),(.84,.035))]; q=[(x+math.cos(-1.571+i*2*6.2832*2/ (2*7))*r*.84,y+math.sin(-1.571+i*2*6.2832*2/(2*7))*r*.84) for i in range(7)]; k=[q[(i*1)%7] for i in range(7)]; cv.drawPath(poly(k),S(c,.04,210))
    for i in range(14): a=i*6.2832/14; u,v=x+math.cos(a)*r*.92,y+math.sin(a)*r*.92; cv.save(); cv.translate(u,v); cv.rotate(math.degrees(a)+90); cv.drawPath(poly([(-.04,.05),(0,-.06),(.05,.03),(-.03,-.01)],False),S(c,.022,230)); cv.restore()
def candle(m,x,y): m.light(x,y,'candle',2.6); cv=m.canvas(); glow(m,x,y,.75,'#ffc36a',120); cv.drawPath(oval(x,y,.085),F('#e8dcc0')); cv.drawPath(oval(x,y,.085),S('#5a4a30',.015)); cv.drawPath(oval(x,y,.035),F('#ff9d2e')); cv.drawPath(oval(x,y,.018),F('#fff3c0'))
def lily(m,x,y,r=.2):
    cv,R=m.canvas(),m.r; a=R.random()*360; k=skia.Path(); k.addArc(skia.Rect.MakeLTRB(x-r,y-r,x+r,y+r),a,315); k.lineTo(x,y); k.close(); shadow(cv,k,.04,.05,.03,110); c=R.choice(['#5d7f3a','#6f8f45','#4d6d38']); cv.drawPath(k,F(c)); cv.drawPath(k,S(lit(c,-.4),.016)); R.random()<.2 and [cv.drawPath(oval(x+math.cos(b)*.05,y+math.sin(b)*.05,.05),F('#e6b8d0')) for b in (0,1.5,3,4.5)]
def fog(m,scale=6,k=.35,c='#b9c7b4',mask=1): n=m.noise(scale,4); m.mix(np.ones_like(m.a)*rgb(c),k*sm(.4,.9,n)*mask)
def boardwalk(m,pts,w=1.1,c='#6f5636'):
    cv,R=m.canvas(),m.r; ms=skia.PathMeasure(spline(pts),False); L=ms.getLength(); t=0
    while t<L:
        p,q=ms.getPosTan(t); 
        if R.random()>.07: cv.save(); cv.translate(p.x(),p.y()); cv.rotate(math.degrees(math.atan2(q.y(),q.x()))+R.uniform(-4,4)); o=R.uniform(-.08,.08); z=rect(-.13,-w/2+o,.27,w,.03); shadow(cv,z,.09,.13,.05,150); k=lit(c,R.uniform(-.2,.16)); cv.drawPath(z,F(k)); [cv.drawLine(R.uniform(-.1,.1),-w/2+o+.1,R.uniform(-.1,.1),w/2+o-.1,S(lit(k,-.35),.012,140)) for _ in range(2)]; cv.drawPath(z,S('#1c120a',.025)); cv.restore()
        t+=.3
def at_(m,A): return lambda u,v:float(A[min(m.H-1,max(0,int(v*C))),min(m.W-1,max(0,int(u*C)))])
def scatter(m,n,rr,ok,fn,T,gap=0,k=.72,tries=80):
    R=m.r; c=0
    for _ in range(n*tries):
        u,v,r=R.uniform(-.6,m.w+.6),R.uniform(-.6,m.h+.6),R.uniform(*rr)
        if ok(u,v,r) and all(math.hypot(u-a,v-b)>(r+q)*k+gap for a,b,q in T): T.append((u,v,r)); fn(u,v,r); c+=1
        if c>=n:break
