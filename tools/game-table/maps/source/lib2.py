from lib import *
def roll(a,dx,dy): # shift with the border repeated
    dx,dy=int(dx*C),int(dy*C); p=np.pad(a,((abs(dy),)*2,(abs(dx),)*2),'edge'); h,w=a.shape; return p[abs(dy)-dy:abs(dy)-dy+h,abs(dx)-dx:abs(dx)-dx+w]
def relief(H,k=1.0,blur=2): g=cv2.GaussianBlur(H,(0,0),blur); gy,gx=np.gradient(g); return np.clip((gx+gy)*C*k,-1,1)
def cast(H,reach=.9,soft=6): # shadow thrown to the south-east by what is higher
    s=np.zeros_like(H)
    for i in range(1,6): t=reach*i/5; s=np.maximum(s,np.clip(roll(H,t,t*1.15)-H-.12*i/5,0,1))
    return cv2.GaussianBlur(np.clip(s*1.6,0,1),(0,0),soft)
def glow(m,x,y,r,c,a=120): m.canvas().drawPath(oval(x,y,r),skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kScreen,Shader=skia.GradientShader.MakeRadial((x,y),r,[col(c,a),col(c,0)])))
def crystal(m,x,y,r,c='#6fc3e8',n=6):
    m.light(x,y,'blue' if c=='#6fc3e8' else 'purple')
    cv,R=m.canvas(),m.r; glow(m,x,y,r*3.2,c,110); L=sorted([(R.uniform(-2.9,-.2) if i%3 else R.uniform(0,6.3),r*R.uniform(.6,1.15)) for i in range(n)],key=lambda q:-q[1])
    for a,l in L:
        w=l*.2; u,v=math.cos(a),math.sin(a); p=[(x-v*w*.7,y+u*w*.7),(x+u*l*.72-v*w,y+v*l*.72+u*w),(x+u*l,y+v*l),(x+u*l*.72+v*w,y+v*l*.72-u*w),(x+v*w*.7,y-u*w*.7)]; k=poly(p); shadow(cv,k,.05,.07,.04,120); cv.drawPath(k,F(lit(c,-.25))); cv.drawPath(poly([p[0],p[1],p[2],(x,y)]),F(lit(c,.3))); cv.drawPath(k,S(lit(c,-.6),.02)); cv.drawLine(x,y,*p[2],S('#ffffff',.018,150))
    [rock(m,x+R.uniform(-.5,.5)*r,y+R.uniform(.05,.4)*r,r*.2,'#6d6a68') for _ in range(4)]
def shroom(m,x,y,r,c='#b04a3e',g=None):
    g and r>.23 and m.light(x,y,'glow',2.4)
    cv,R=m.canvas(),m.r; g and glow(m,x,y,r*4,g,100); p=spline(blob(R,x,y,r,9,.05),True); shadow(cv,p,.07,.09,.05,140); cv.drawPath(p,F(lit(c,-.2))); cv.drawPath(oval(x-r*.1,y-r*.12,r*.75),F(c)); cv.drawPath(oval(x-r*.25,y-r*.28,r*.38),F(lit(c,.3),170)); 
    for _ in range(5): a,d=R.random()*6.3,R.uniform(.2,.75)*r; cv.drawPath(oval(x+math.cos(a)*d,y+math.sin(a)*d,r*R.uniform(.07,.14)),F('#f2ead8' if not g else lit(g,.6),220))
    cv.drawPath(p,S('#1c120a',.02))
def stalag(m,x,y,r,c='#7d7468'):
    cv,R=m.canvas(),m.r; b=blob(R,x,y,r,11,.1); p=poly(b); shadow(cv,p,.12+.2*r,.16+.24*r,.08,170); cv.drawPath(p,F(lit(c,-.45))); tx,ty=x-r*.12,y-r*.14; n=len(b)
    for i in range(n): q=(b[i],b[(i+1)%n],(tx,ty)); l=-((q[0][0]+q[1][0])/2-x+(q[0][1]+q[1][1])/2-y)/(r*1.7); cv.drawPath(poly(q),F(lit(c,max(-.55,min(.4,l*.55+R.uniform(-.05,.05))))))
    for k in (.72,.45): cv.drawPath(poly([(tx+(u-tx)*k,ty+(v-ty)*k) for u,v in b]),S(lit(c,-.5),.014,110))
    cv.drawPath(p,S('#1f1a16',.03)); cv.drawPath(oval(tx,ty,r*.09),F(lit(c,.5)))
def bones(m,x,y,a=0,s=1):
    cv,R=m.canvas(),m.r; cv.save(); cv.translate(x,y); cv.rotate(math.degrees(a)); cv.scale(s,s); b='#ded5bd'
    def bn(u,v,p,q,w=.055): cv.drawLine(u,v,p,q,S('#3a3020',w+.03)); cv.drawLine(u,v,p,q,S(b,w)); [cv.drawPath(oval(z[0]+d,z[1],w*.7),F(b)) for z in ((u,v),(p,q)) for d in (-.02,.02)]
    cv.drawPath(oval(0,-.62,.17,.19),F(b)); cv.drawPath(oval(0,-.62,.17,.19),S('#3a3020',.02)); [cv.drawPath(oval(d,-.6,.042),F('#2a2118')) for d in (-.065,.065)]; bn(0,-.42,0,.22,.05); [bn(-.2+.03*i,-.33+i*.13,.2-.03*i,-.33+i*.13,.03) for i in range(4)]; bn(-.2,-.36,-.42,-.02); bn(-.42,-.02,-.3,.24); bn(.2,-.36,.46,-.16); bn(.46,-.16,.6,.08); bn(-.08,.26,-.2,.62); bn(-.2,.62,-.12,.98); bn(.08,.26,.26,.58); bn(.26,.58,.2,.96); cv.restore()
def chest(m,x,y,a=0,s=1):
    if LIB: m.e['o'].append([round(x-.5),round(y-.5)]); return
    cv=m.canvas(); cv.save(); cv.translate(x,y); cv.rotate(math.degrees(a)); cv.scale(s,s); p=rect(-.38,-.26,.76,.52,.06); shadow(cv,p,.09,.11,.05,160); cv.drawPath(p,F('#9c6833')); cv.drawPath(rect(-.38,-.26,.76,.2,.06),F('#b57d42')); [cv.drawPath(rect(u,-.26,.07,.52),F('#c9a24a')) for u in (-.3,.23)]; cv.drawLine(-.38,.02,.38,.02,S('#2a1b0e',.02)); cv.drawPath(rect(-.06,-.05,.12,.15,.02),F('#e2b64c')); cv.drawPath(p,S('#2a1b0e',.03)); cv.restore()
def gold(m,x,y,r,n=60):
    cv,R=m.canvas(),m.r; cv.drawPath(spline(blob(R,x,y,r*.7,9,.15),True),F('#8f6a1e',200))
    for _ in range(n): a,d=R.random()*6.3,abs(R.gauss(0,.5))*r; u,v=x+math.cos(a)*d,y+math.sin(a)*d; cv.drawPath(oval(u,v,.045),F(R.choice(['#f0c14a','#d9a332','#ffe08a']))); cv.drawPath(oval(u,v,.045),S('#6b4a10',.01))
    for c in ('#d9423f','#3f8ad9','#4fb56a'): a=R.random()*6.3; cv.drawPath(poly(blob(R,x+math.cos(a)*r*.4,y+math.sin(a)*r*.4,.07,5,.1)),F(c))
def dead(m,x,y,r,c='#4d4036',depth=4): # leafless twisted tree
    cv,R=m.canvas(),m.r; L=[]
    def br(u,v,a,l,w,d):
        k=[(u,v)]
        for i in range(4): a+=R.uniform(-.42,.42); u+=math.cos(a)*l/4; v+=math.sin(a)*l/4; k.append((u,v))
        L.append((k,w)); 
        if d>0:
            for s in (-1,1): br(u,v,a+s*R.uniform(.35,.85),l*R.uniform(.55,.75),w*.6,d-1)
            if R.random()<.5: br(k[2][0],k[2][1],a+R.choice([-1,1])*R.uniform(.7,1.2),l*.5,w*.45,d-2)
    n=R.randint(5,6); a0=R.random()*6; [br(x,y,a0+i*6.283/n+R.uniform(-.2,.2),r*.42,r*.13,depth-1) for i in range(n)]
    cv.save(); cv.translate(.22+.1*r,.3+.12*r); [cv.drawPath(spline(k),S('#06080a',w,80)) for k,w in L]; cv.restore(); [cv.drawPath(spline(k),S('#1a1410',w+.035)) for k,w in L]; [cv.drawPath(spline(k),S(c,w)) for k,w in L]; [cv.drawPath(spline([(p-w*.18,q-w*.2) for p,q in k]),S(lit(c,.28),w*.3,190)) for k,w in L if w>.05]
    cv.drawPath(poly(blob(R,x,y,r*.13,9,.2)),F(lit(c,.12))); cv.drawPath(oval(x,y,r*.05),F(lit(c,-.4)))
def stump(m,x,y,r=.35):
    cv,R=m.canvas(),m.r; p=spline(blob(R,x,y,r,10,.1),True); shadow(cv,p,.08,.1,.05,140); cv.drawPath(p,F('#5a4028')); cv.drawPath(oval(x-.02,y-.02,r*.78),F('#c29b66')); [cv.drawPath(oval(x-.02,y-.02,r*k),S('#8a6638',.016)) for k in (.6,.42,.24,.1)]; cv.drawPath(p,S('#2a1b0e',.025))
def tent(m,x,y,a=0,c='#a89468',w=2,l=2.4):
    cv=m.canvas(); cv.save(); cv.translate(x,y); cv.rotate(math.degrees(a)); shadow(cv,rect(-l/2,-w/2,l,w),.2,.26,.12,160); cv.drawPath(rect(-l/2,-w/2,l,w/2),F(lit(c,.16))); cv.drawPath(rect(-l/2,0,l,w/2),F(lit(c,-.2))); [cv.drawLine(-l/2+i*l/5,-w/2,-l/2+i*l/5,w/2,S(lit(c,-.4),.014,110)) for i in range(1,5)]; cv.drawLine(-l/2-.1,0,l/2+.1,0,S('#2a1b0e',.08)); cv.drawLine(-l/2-.1,0,l/2+.1,0,S('#8a6a42',.045)); cv.drawPath(poly([(l/2,-w*.22),(l/2-.7,0),(l/2,w*.22)]),F('#241c12')); cv.drawPath(rect(-l/2,-w/2,l,w),S('#2a1b0e',.03)); [cv.drawLine(sx*l/2,sy*w/2,sx*(l/2+.25),sy*(w/2+.25),S('#d9cba8',.018)) for sx in (-1,1) for sy in (-1,1)]; cv.restore()
