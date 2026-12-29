import numpy as np, cv2, skia, math, random
from scipy import ndimage as nd
from scipy.spatial import cKDTree
C=100
import os, json
LIB=bool(os.environ.get('LIB')); KEYS={'Plaine':'plain','Passage':'pass','Grotte':'cave','Village - i':'village','Village - t':'village-roofs','Foret 1':'forest1','Foret 2':'forest2','Foret 3':'forest3','Foret 4':'hag','Ville 0':'city','Ville 1':'gate','Ville 2':'market','Ville 3':'castle'}
def col(h,a=255): h=h.lstrip('#'); return skia.Color(int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),int(a))
def rgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)
def mixh(a,b,t): c=rgb(a)*(1-t)+rgb(b)*t; return '#%02x%02x%02x'%tuple(int(max(0,min(255,v))) for v in c)
def lit(h,k): c=rgb(h); c=c+(255-c)*k if k>0 else c*(1+k); return '#%02x%02x%02x'%tuple(int(v) for v in c)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class M:
    def __init__(s,w,h,seed):
        s.w,s.h=w,h; s.W,s.H=w*C,h*C; s.rs=np.random.RandomState(seed); s.r=random.Random(seed); s.seed=seed
        s.a=np.zeros((s.H,s.W,3),np.float32); s.cv=None; s.e=dict(w=[],d=[],l=[],o=[]); s.sight=0
    # ---- what the Game Table needs: walls, doors, lights, chests
    def wall(s,*p):
        for a,b in zip(p,p[1:]): s.e['w'].append([round(a[0],2),round(a[1],2),round(b[0],2),round(b[1],2)])
    def light(s,x,y,k,gap=1.6):
        if s.cv is not None and s.cv.getSaveCount()>1: return
        if all(math.hypot(x-q[0],y-q[1])>gap for q in s.e['l']): s.e['l'].append([round(float(x),2),round(float(y),2),k])
    def cross(s,x,y,w,h): s.wall((x,y),(x+w,y+h)); s.wall((x+w,y),(x,y+h))
    def contour(s,f,eps=.11,small=2.2):
        g=cv2.resize(f.astype(np.float32),(s.W//5,s.H//5),interpolation=cv2.INTER_AREA); L,_=cv2.findContours((g>0).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); k=C/5
        for c in L:
            if cv2.arcLength(c,True)/k<small: continue
            p=[(q[0][0]/k,q[0][1]/k) for q in cv2.approxPolyDP(c,eps*k,True)]; p.append(p[0])
            for a,b in zip(p,p[1:]):
                if any(max(a[i],b[i])<.12 or min(a[i],b[i])>t-.12 for i,t in ((0,s.w),(1,s.h))): continue
                s.wall(a,b)
    # ---- noise and fields (arrays), sizes in squares
    def noise(s,scale,oct=4,gain=.5):
        o=np.zeros((s.H,s.W),np.float32); amp=1; tot=0
        for i in range(oct):
            sc=scale/2**i; gh,gw=max(2,int(s.h/sc)+4),max(2,int(s.w/sc)+4); g=s.rs.rand(gh,gw).astype(np.float32)
            big=cv2.resize(g,(int(gw*sc*C)+2,int(gh*sc*C)+2),interpolation=cv2.INTER_CUBIC); ox,oy=int(1.2*sc*C),int(1.2*sc*C)
            o+=amp*big[oy:oy+s.H,ox:ox+s.W]; tot+=amp; amp*=gain
        o/=tot; m,d=o.mean(),o.std()+1e-6; return np.clip((o-m)/(d*2.6)*.5+.5,0,1)
    def fine(s,sig=1.0):
        n=s.rs.rand(s.H,s.W).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),sig) if sig else n; return np.clip((n-n.mean())/(n.std()*5)+.5,0,1)
    def grid(s): return np.meshgrid(np.arange(s.W,dtype=np.float32)/C,np.arange(s.H,dtype=np.float32)/C)
    def draw_mask(s,f,sc=2):
        w,h=s.W//sc,s.H//sc; sf=skia.Surface.MakeRaster(skia.ImageInfo.MakeA8(w,h)); c=sf.getCanvas(); c.clear(0); c.scale(C/sc,C/sc); f(c); return np.array(sf.makeImageSnapshot().toarray(colorType=skia.kAlpha_8_ColorType)).reshape(h,w)>127
    def sdf(s,f,sc=2):   # distance in squares, negative inside
        m=s.draw_mask(f,sc); d=nd.distance_transform_edt(~m)-nd.distance_transform_edt(m); return cv2.resize((d*sc/C).astype(np.float32),(s.W,s.H),interpolation=cv2.INTER_LINEAR)
    def path_sdf(s,pts,w): return s.sdf(lambda c:c.drawPath(spline(pts),skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)))
    # ---- ground colours
    def mix(s,rgbimg,m): s.a+= (rgbimg-s.a)*m[...,None]
    def ramp(s,n,cols):
        xs=np.linspace(0,1,len(cols)); cs=np.stack([rgb(c) for c in cols]); return np.stack([np.interp(n,xs,cs[:,i]) for i in range(3)],-1).astype(np.float32)
    def grass(s,cols=('#4f6a30','#63803a','#789345','#8ca251')):
        g=s.ramp(np.clip(.55*s.noise(7,3)+.3*s.noise(1.3,3)+.15*s.fine(2.2),0,1),cols); d=s.fine(.8); g*= (.86+.28*d)[...,None]; return g
    def dirt(s,cols=('#7d6240','#977a50','#ab8d60','#bda073')):
        g=s.ramp(np.clip(.4*s.noise(3,4)+.35*s.noise(.5,3)+.25*s.fine(1.5),0,1),cols); p=s.fine(3); g*= (1+.22*(sm(.62,.7,p)-sm(.68,.8,np.roll(p,(4,4),(0,1)))))[...,None]; return g*(.93+.14*s.fine(.7))[...,None]
    def rockf(s,cols=('#57534d','#6d6860','#827c72','#979084')):
        n=s.noise(2.5,6,.6); gy,gx=np.gradient(cv2.GaussianBlur(n,(0,0),1.5)); sh=np.clip(-(gx+gy)*38,-.5,.5); g=s.ramp(np.clip(.6*n+.4*s.noise(.4,3),0,1),cols); return np.clip(g*(1+sh)[...,None]*(.93+.14*s.fine(.8))[...,None],0,255)
    def stones(s,size=.24,cols=('#7c786f','#8d897f','#9b968a','#87827a','#a39c8c'),mortar='#4d4840',jit=.75,gap=.028,light=.35,sx=1.0):
        # paving made of irregular stones; sx>1 makes them longer
        nx,ny=int(s.w/size/sx)+4,int(s.h/size)+4; gx,gy=np.meshgrid(np.arange(nx),np.arange(ny)); gx=gx+.5*(gy%2); p=np.stack([(gx+(s.rs.rand(ny,nx)-.5)*jit-1.2)*size,(gy+(s.rs.rand(ny,nx)-.5)*jit-1.2)*size],-1).reshape(-1,2); T=cKDTree(p); sc=2
        X,Y=np.meshgrid((np.arange(s.W//sc)+.5)*sc/C/sx,(np.arange(s.H//sc)+.5)*sc/C); q=np.stack([X.ravel(),Y.ravel()],-1); d,i=T.query(q,k=2,workers=-1); e=((d[:,1]-d[:,0])/size).reshape(X.shape).astype(np.float32); idx=i[:,0]
        cs=np.stack([rgb(c) for c in cols]); k=s.rs.randint(0,len(cols),len(p)); base=(cs[k]*(.9+.2*s.rs.rand(len(p),1))).astype(np.float32); g=base[idx].reshape(X.shape+(3,))
        off=(q-p[idx])/size; sh=(-(off[:,0]+off[:,1])*light).reshape(X.shape).astype(np.float32)*(1-sm(.1,.7,e)); g=g*(1+sh)[...,None]; j=sm(gap*2,gap*8,e)[...,None]; g=rgb(mortar)*(1-j)+g*j
        g=cv2.resize(g,(s.W,s.H),interpolation=cv2.INTER_LINEAR); return np.clip(g*(.86+.28*s.fine(.9))[...,None]*(.88+.24*s.noise(3,3))[...,None],0,255)
    def water(s,depth,cols=('#8fb3a4','#5f98a0','#3b7a90','#275f7b')):
        n=s.noise(1.6,4); g=s.ramp(np.clip(depth*.85+.25*(n-.5),0,1),cols); r=s.noise(.55,2); l=np.exp(-((r-.5)/.022)**2)*.16+np.exp(-((s.noise(.9,2)-.52)/.016)**2)*.13; return np.clip(g+l[...,None]*255*.8,0,255)
    def shade(s,m): s.a*=np.clip(m,0,3)[...,None]
    # ---- objects
    def canvas(s):
        if s.cv is None:
            im=np.dstack([np.clip(s.a,0,255).astype(np.uint8),np.full((s.H,s.W),255,np.uint8)]); s.sf=skia.Surface.MakeRasterN32Premul(s.W,s.H); s.cv=s.sf.getCanvas(); s.cv.drawImage(skia.Image.fromarray(im,colorType=skia.kRGBA_8888_ColorType),0,0); s.cv.scale(C,C)
        return s.cv
    def back(s): # objects back into the array
        im=s.sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType); s.a=im[...,:3].astype(np.float32); s.cv=None
    def save(s,name,vig=.1,warm=1.0,q=90):
        if s.cv is not None: s.back()
        x,y=s.grid(); v=1-vig*np.clip(((x/s.w-.5)**2+(y/s.h-.5)**2)*2,0,1)
        a=s.a*v[...,None]*(.975+.05*s.fine(.6))[...,None]; a=np.clip(a*np.array([1.02*warm,1.0,.97/warm],np.float32),0,255).astype(np.uint8)
        if LIB:
            k=next(v for n,v in KEYS.items() if name.startswith(n)); f=(1 if s.w<30 else .9); b=a if f==1 else cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_AREA); cv2.imwrite('/home/claude/maps/libout/'+k+'.webp',b[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,86]); t=min(320/s.W,240/s.H); cv2.imwrite('/home/claude/maps/libout/'+k+'-t.webp',cv2.resize(a,None,fx=t,fy=t,interpolation=cv2.INTER_AREA)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,78]); json.dump(dict(cols=s.w,rows=s.h,w=b.shape[1],h=b.shape[0],e=s.e),open('/home/claude/maps/libout/'+k+'.json','w')); print(k,b.shape,{q:len(v) for q,v in s.e.items()}); return
        cv2.imwrite('/home/claude/maps/out/'+name+'.jpg',a[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,q]); cv2.imwrite('/tmp/pv_'+name.split()[0]+'.jpg',cv2.resize(a,(s.W*2//5,s.H*2//5),interpolation=cv2.INTER_AREA)[...,::-1])

def spline(p,closed=False):
    k=skia.Path(); n=len(p); k.moveTo(*p[0])
    for i in range(n if closed else n-1):
        g=lambda j:p[j%n] if closed else p[max(0,min(n-1,j))]; a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); k.cubicTo(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,c[0],c[1])
    if closed:k.close()
    return k
def poly(p,closed=True):
    k=skia.Path(); k.moveTo(*p[0]); [k.lineTo(*q) for q in p[1:]]
    if closed:k.close()
    return k
def F(c,a=255,**k): return skia.Paint(AntiAlias=True,Color=col(c,a),**k)
def S(c,w,a=255,**k): return skia.Paint(AntiAlias=True,Color=col(c,a),Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join,**k)
def shadow(cv,path,dx=.1,dy=.12,blur=.07,a=120): cv.save(); cv.translate(dx,dy); cv.drawPath(path,F('#0a0c08',a,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))); cv.restore()
def oval(x,y,r,q=None): k=skia.Path(); q=q or r; k.addOval(skia.Rect.MakeLTRB(x-r,y-q,x+r,y+q)); return k
def rect(x,y,w,h,r=0): k=skia.Path(); k.addRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r); return k
def blob(R,x,y,r,n=9,j=.22,sq=1): a0=R.random()*6.3; return [(x+math.cos(a0+i*6.283/n)*r*(1-j+2*j*R.random()),y+math.sin(a0+i*6.283/n)*r*sq*(1-j+2*j*R.random())) for i in range(n)]

LEAF=[('#24381a','#3c5a24','#5d7f33','#86a54a'),('#2b3d1b','#4a6428','#6f8a37','#9bb055'),('#1f3520','#33552c','#4d7a3a','#74a052'),('#3b3a1a','#665f25','#928436','#bca84e')]
AUT=[('#4a2412','#80401b','#b5622a','#dc8f45'),('#4d3510','#8a6418','#bf9129','#e3bd55')]
def tree(m,x,y,r,p=None,sh=150):
    cv,R=m.canvas(),m.r; q_=r*.42; m.sight and r>.85 and m.cross(x-q_,y-q_,2*q_,2*q_)
    p=p or R.choice(LEAF); out=spline(blob(R,x,y,r,int(9+r*5),.1),True); shadow(cv,out,.16+.12*r,.2+.14*r,.12,sh); cv.drawPath(out,F(p[0])); n=int(150*r*r+60)
    L=[]
    for _ in range(n):
        a,d=R.random()*6.283,math.sqrt(R.random())*r*.97; L.append((d,x+math.cos(a)*d,y+math.sin(a)*d))
    L.sort(key=lambda q:-q[0])
    for d,u,v in L:
        l=.5-((u-x)+(v-y))/(r*2.6)+.22*(1-d/r)+R.uniform(-.2,.2); l=max(0,min(.999,l)); i=int(l*3); c=mixh(p[i],p[i+1],l*3-i); q=R.uniform(.07,.14)*(.7+.4*min(r,1.6)); cv.drawPath(oval(u,v,q,q*R.uniform(.7,1)),F(c,235)); 
        if l>.62 and R.random()<.35: cv.drawPath(oval(u-q*.25,v-q*.3,q*.4),F(lit(c,.25),150))
def pine(m,x,y,r,snow=0):
    cv,R=m.canvas(),m.r; P=('#16291c','#24402a','#35583a','#4c7449'); n=R.randint(11,14); a0=R.random()*6
    star=lambda q,k:poly([(x+math.cos(a0+k+i*3.1416/n)*q*(1 if i%2==0 else .72)*R.uniform(.93,1.05),y+math.sin(a0+k+i*3.1416/n)*q*(1 if i%2==0 else .72)*R.uniform(.93,1.05)) for i in range(2*n)])
    shadow(cv,star(r,0),.14+.14*r,.18+.16*r,.09,150)
    for i in range(5): q=r*(1-i*.2); cv.drawPath(star(q,i*.4),F(P[min(3,i)] if i<4 else '#5f8a58')); 
    for i in range(n): a=a0+i*6.283/n; l=max(0,-math.cos(a-.785)); cv.drawLine(x+math.cos(a)*r*.12,y+math.sin(a)*r*.12,x+math.cos(a)*r*.86,y+math.sin(a)*r*.86,S('#0f1d13' if l<.3 else '#6b9760',.025,120))
    if snow:
        for _ in range(int(26*r)): a,d=R.uniform(2.6,5.2),R.random()*r*.85; cv.drawPath(oval(x+math.cos(a)*d,y+math.sin(a)*d,R.uniform(.04,.13)*r),F('#eef3f5',220))
def bush(m,x,y,r,p=None,fl=None):
    cv,R=m.canvas(),m.r; tree(m,x,y,r,p,110)
    if fl:
        for _ in range(int(30*r)): a,d=R.random()*6.3,math.sqrt(R.random())*r*.8; cv.drawPath(oval(x+math.cos(a)*d,y+math.sin(a)*d,.035),F(fl))
def rock(m,x,y,r,c='#87827a',snow=0,moss=0):
    cv,R=m.canvas(),m.r; b=blob(R,x,y,r,R.randint(8,11),.16,R.uniform(.78,1)); p=poly(b); shadow(cv,p,.05+.13*r,.07+.16*r,.05+.03*r,150); cv.drawPath(p,F(lit(c,-.32))); t=[(x-r*.13+(u-x)*.66,y-r*.16+(v-y)*.66) for u,v in b]; n=len(b)
    for i in range(n):
        q=(b[i],b[(i+1)%n],t[(i+1)%n],t[i]); mx=(q[0][0]+q[1][0])/2-x; my=(q[0][1]+q[1][1])/2-y; l=-(mx+my)/(r*1.6); cv.drawPath(poly(q),F(lit(c,max(-.5,min(.3,l*.42-.08+R.uniform(-.05,.05))))))
    cv.drawPath(poly(t),F(lit(c,.16 if not snow else .75))); cv.drawPath(p,S('#2b2722',.02+.012*r,190))
    for _ in range(2): a=R.random()*6.3; cv.drawPath(poly([(x+math.cos(a)*r*.5,y+math.sin(a)*r*.45),(x+R.uniform(-.1,.1)*r,y+R.uniform(-.1,.1)*r),(x+math.cos(a+2.4)*r*.4,y+math.sin(a+2.4)*r*.4)],False),S('#2b2722',.015,120))
    if moss:
        for _ in range(int(14*r)): cv.drawPath(oval(x+R.uniform(-.5,.4)*r,y+R.uniform(-.5,.3)*r,R.uniform(.03,.09)),F('#6d8a3c',170))
def tufts(m,ok,n,cols=('#40591f','#6d8a3c','#a2b85e'),l=.16):
    cv,R=m.canvas(),m.r
    for _ in range(n):
        x,y=R.random()*m.w,R.random()*m.h
        if not ok(x,y):continue
        c=R.choice(cols)
        for k in range(R.randint(3,6)): a=-1.57+R.uniform(-.8,.8); q=l*R.uniform(.5,1.1); u=x+R.uniform(-.07,.07); cv.drawLine(u,y,u+math.cos(a)*q,y+math.sin(a)*q,S(c,.018,190))
def flowers(m,ok,n,cols=('#f0e8d2','#e7c34b','#c96a77','#8c79c9')):
    cv,R=m.canvas(),m.r
    for _ in range(n):
        x,y=R.random()*m.w,R.random()*m.h
        if not ok(x,y):continue
        c=R.choice(cols)
        for k in range(R.randint(4,11)): u,v=x+R.gauss(0,.22),y+R.gauss(0,.22); cv.drawPath(oval(u,v,.032),F(c)); cv.drawPath(oval(u,v,.012),F('#6b5a20'))
def reeds(m,x,y,n=14):
    cv,R=m.canvas(),m.r
    for _ in range(n): u,v=x+R.gauss(0,.22),y+R.gauss(0,.16); a=-1.57+R.uniform(-.5,.5); q=R.uniform(.2,.42); cv.drawLine(u,v,u+math.cos(a)*q,v+math.sin(a)*q,S(R.choice(['#5d7430','#7f9040','#97a452']),.028,230)); R.random()<.3 and cv.drawLine(u+math.cos(a)*q*.8,v+math.sin(a)*q*.8,u+math.cos(a)*q,v+math.sin(a)*q,S('#5b3a1c',.05))

# ---- wood, furniture and building parts
def planks(m,x,y,w,h,vert=False,c='#8d6237',pw=.25,sh=True,seams=True,edge=True):
    cv,R=m.canvas(),m.r; cv.save(); cv.clipPath(rect(x,y,w,h),True); cv.drawPath(rect(x,y,w,h),F(lit(c,-.45))); L,T=(h,w) if vert else (w,h); i=0; t=0
    while t<T:
        l=-R.random()*2.2
        while l<L:
            q=R.uniform(1.4,3) if seams else L*2+5; k=lit(c,R.uniform(-.16,.13)); a,b=(x+t,y+l) if vert else (x+l,y+t); cv.drawPath(rect(a+.01,b+.01,(pw if vert else q)-.02,(q if vert else pw)-.02,.015),F(k))
            for _ in range(3): o=R.uniform(.15,.85)*pw; g=R.uniform(0,.3)*q; e=R.uniform(.5,1)*q; (cv.drawLine(a+o,b+g,a+o+R.uniform(-.02,.02),b+e,S(lit(k,-.28),.012,130)) if vert else cv.drawLine(a+g,b+o,a+e,b+o+R.uniform(-.02,.02),S(lit(k,-.28),.012,130)))
            for e in (.06,q-.06):
                for o in (.25,.75): cv.drawPath(oval(*( (a+pw*o,b+e) if vert else (a+e,b+pw*o)),.013),F('#2a1b0e',200))
            l+=q
        t+=pw
    cv.restore(); edge and cv.drawPath(rect(x,y,w,h),S('#2a1b0e',.03,200))
def log(m,x,y,l,a=0,r=.13,c='#7a5531'):
    cv=m.canvas(); cv.save(); cv.translate(x,y); cv.rotate(math.degrees(a)); p=rect(-l/2,-r,l,2*r,r*.4); shadow(cv,p,.08,.1,.05,130); cv.drawPath(p,F(c)); cv.drawPath(rect(-l/2,-r,l,r*.7,r*.4),F(lit(c,.22),160)); cv.drawPath(p,S('#2a1b0e',.025)); cv.drawPath(oval(l/2-.02,0,r*.35,r*.9),F('#c79f69')); cv.drawPath(oval(l/2-.02,0,r*.35,r*.9),S('#2a1b0e',.018)); cv.restore()
def crate(m,x,y,s=.7,a=0,c='#a57a45'):
    cv=m.canvas(); cv.save(); cv.translate(x,y); cv.rotate(math.degrees(a)); p=rect(-s/2,-s/2,s,s,.02); shadow(cv,p,.09,.11,.05,150); cv.drawPath(p,F(c)); [cv.drawLine(-s/2+s*i/4,-s/2,-s/2+s*i/4,s/2,S('#4a3018',.015)) for i in (1,2,3)]; q=s*.1
    for z in ((-s/2,-s/2,s,q),(-s/2,s/2-q,s,q),(-s/2,-s/2,q,s),(s/2-q,-s/2,q,s)): cv.drawPath(rect(*z),F(lit(c,.13))); cv.drawPath(rect(*z),S('#4a3018',.014))
    cv.drawLine(-s/2+q,-s/2+q,s/2-q,s/2-q,S(lit(c,.13),q*.9)); cv.drawPath(p,S('#2a1b0e',.025)); cv.restore()
def barrel(m,x,y,r=.32,c='#8c5d31'):
    cv=m.canvas(); p=oval(x,y,r); shadow(cv,p,.09,.11,.05,150); cv.drawPath(p,F(lit(c,-.2))); cv.drawPath(oval(x,y,r*.84),F(c)); cv.save(); cv.clipPath(oval(x,y,r*.84),True); [cv.drawLine(x+r*k,y-r,x+r*k,y+r,S('#3a2412',.015)) for k in (-.55,-.18,.18,.55)]; cv.restore(); cv.drawPath(oval(x,y,r*.9),S('#7b7a75',.04)); cv.drawPath(p,S('#2a1b0e',.025)); cv.drawPath(oval(x-r*.25,y-r*.3,r*.3),F('#ffffff',28))
def sack(m,x,y,r=.24,c='#b79a68'):
    cv,R=m.canvas(),m.r; p=spline(blob(R,x,y,r,7,.08),True); shadow(cv,p,.07,.09,.04,130); cv.drawPath(p,F(c)); cv.drawPath(oval(x-r*.2,y-r*.2,r*.5),F(lit(c,.25),130)); cv.drawPath(p,S('#4a3a1c',.02)); cv.drawPath(oval(x,y,r*.22),F(lit(c,-.35)))
def table(m,x,y,w,h,c='#8a5e35',r=.05): cv=m.canvas(); shadow(cv,rect(x,y,w,h,r),.08,.1,.05,140); cv.save(); cv.clipPath(rect(x,y,w,h,r),True); planks(m,x,y,w,h,h>w,c,.22,edge=False,seams=False); cv.restore(); cv.drawPath(rect(x,y,w,h,r),S('#2a1b0e',.03))
def rtable(m,x,y,r=.5,c='#8a5e35'): cv=m.canvas(); shadow(cv,oval(x,y,r),.08,.1,.05,140); cv.save(); cv.clipPath(oval(x,y,r),True); planks(m,x-r,y-r,2*r,2*r,False,c,.2,edge=False,seams=False); cv.restore(); cv.drawPath(oval(x,y,r),S('#2a1b0e',.03))
def stool(m,x,y,r=.17,c='#9c7244'): cv=m.canvas(); shadow(cv,oval(x,y,r),.05,.06,.03,130); cv.drawPath(oval(x,y,r),F(c)); cv.drawPath(oval(x-.03,y-.03,r*.6),F(lit(c,.18),150)); cv.drawPath(oval(x,y,r),S('#2a1b0e',.022))
def mug(m,x,y): cv=m.canvas(); cv.drawPath(oval(x,y,.065),F('#c9c2b2')); cv.drawPath(oval(x,y,.045),F('#8a5a20')); cv.drawPath(oval(x,y,.065),S('#2a1b0e',.012))
def bed(m,x,y,w=.95,h=1.8,c='#8c3b38'):
    cv=m.canvas(); shadow(cv,rect(x,y,w,h,.05),.08,.1,.05,140); cv.drawPath(rect(x,y,w,h,.05),F('#6b4522')); cv.drawPath(rect(x+.06,y+.08,w-.12,h-.14,.06),F('#e8e0cf')); cv.drawPath(rect(x+.06,y+.62,w-.12,h-.7,.06),F(c)); cv.drawPath(rect(x+.06,y+.62,w-.12,.16,.04),F(lit(c,.25))); cv.drawPath(rect(x+.14,y+.14,w-.28,.36,.1),F('#fbf7ec')); cv.drawPath(rect(x+.14,y+.14,w-.28,.36,.1),S('#a89f8a',.016)); cv.drawPath(rect(x,y,w,h,.05),S('#2a1b0e',.028))
def rug(m,x,y,w,h,c='#8c3b38',d='#d9b45f'): cv=m.canvas(); cv.drawPath(rect(x,y,w,h,.03),F(c)); [cv.drawPath(rect(x+i,y+i,w-2*i,h-2*i,.02),S(d,.035,220)) for i in (.1,.2)]; cv.drawPath(poly([(x+w/2,y+h*.28),(x+w*.72,y+h/2),(x+w/2,y+h*.72),(x+w*.28,y+h/2)]),S(d,.04,220)); cv.drawPath(rect(x,y,w,h,.03),S('#2a1b0e',.02,150))
def shelf(m,x,y,w,h,kind='mix'):
    cv,R=m.canvas(),m.r; shadow(cv,rect(x,y,w,h),.06,.08,.04,130); cv.drawPath(rect(x,y,w,h),F('#6d4826')); cv.drawPath(rect(x+.04,y+.04,w-.08,h-.08),F('#4a3018')); L=max(w,h); t=.08
    while t<L-.14:
        q=R.uniform(.07,.16); c=R.choice(['#a8423c','#3f6a8a','#5d8a4a','#c9a24a','#8a5ea0','#c9c2b2','#b0763d']); a=(x+t,y+.07,q*.85,h-.14) if w>h else (x+.07,y+t,w-.14,q*.85); cv.drawPath(rect(*a,.02) if kind!='pot' else oval(a[0]+a[2]/2,a[1]+a[3]/2,.07),F(c)); cv.drawPath(rect(*a,.02) if kind!='pot' else oval(a[0]+a[2]/2,a[1]+a[3]/2,.07),S('#1c120a',.012)); t+=q
    cv.drawPath(rect(x,y,w,h),S('#2a1b0e',.028))
def fire(m,x,y,r=.4,stones=True):
    m.light(x,y,'fire')
    cv,R=m.canvas(),m.r; cv.drawPath(oval(x,y,r*3.2),skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((x,y),r*3.2,[col('#ffb04a',120),col('#ff8a2a',0)]))); cv.drawPath(oval(x,y,r*.95),F('#2a2320'))
    if stones: [rock(m,x+math.cos(a)*r,y+math.sin(a)*r,r*.3,'#8a857c') for a in [i*6.283/9 for i in range(9)]]
    for a in (.4,1.5,2.6): log(m,x,y,r*1.3,a,.06)
    for q,c in ((.62,'#e2551c'),(.44,'#f7962a'),(.24,'#ffe08a')): cv.drawPath(spline(blob(R,x,y,r*q,9,.3),True),F(c,235))
def fence(m,pts,c='#8a6a42'):
    cv=m.canvas()
    for (a,b),(d,e) in zip(pts,pts[1:]):
        L=math.hypot(d-a,e-b); n=max(1,round(L/.95)); k=poly([(a,b),(d,e)],False); cv.save(); cv.translate(.07,.09); cv.drawPath(k,S('#0a0c08',.09,90)); cv.restore(); cv.drawPath(k,S('#2a1b0e',.1)); cv.drawPath(k,S(c,.065))
        for i in range(n+1): u,v=a+(d-a)*i/n,b+(e-b)*i/n; shadow(cv,oval(u,v,.075),.06,.08,.03,120); cv.drawPath(oval(u,v,.08),F(lit(c,.1))); cv.drawPath(oval(u,v,.08),S('#2a1b0e',.022))
def cart(m,x,y,a=0,load=None):
    cv=m.canvas(); cv.save(); cv.translate(x,y); cv.rotate(math.degrees(a)); shadow(cv,rect(-.95,-.6,1.9,1.2),.12,.15,.07,150)
    for s in (-1,1): cv.drawPath(rect(-.42,s*.66-.06,.85,.12,.04),F('#4a3018')); cv.drawPath(rect(-.42,s*.66-.06,.85,.12,.04),S('#1c120a',.02)); cv.drawLine(.9,s*.36,2,s*.26,S('#2a1b0e',.09)); cv.drawLine(.9,s*.36,2,s*.26,S('#8a6a42',.055))
    planks(m,-.95,-.55,1.9,1.1,False,'#94693b',.22,seams=False); [cv.drawPath(rect(*z),F('#7a5531')) or cv.drawPath(rect(*z),S('#2a1b0e',.02)) for z in ((-.95,-.55,1.9,.09),(-.95,.46,1.9,.09),(-.95,-.55,.09,1.1),(.86,-.55,.09,1.1))]
    if load=='hay': hay(m,0,0,.72,.38)
    if load=='sack': [sack(m,u,v) for u,v in ((-.55,-.2),(-.1,-.22),(.35,-.18),(-.4,.2),(.1,.22))]
    if load=='barrel': [barrel(m,u,v,.24) for u,v in ((-.55,-.2),(0,-.2),(.5,-.18),(-.3,.22),(.25,.24))]
    cv.restore()
def hay(m,x,y,w,h):
    cv,R=m.canvas(),m.r; p=spline(blob(R,x,y,w,12,.08,h/w),True); shadow(cv,p,.08,.1,.05,120); cv.drawPath(p,F('#b8963f'))
    for _ in range(int(500*w*h)+40): a,d=R.random()*6.3,math.sqrt(R.random()); u,v=x+math.cos(a)*d*w*.95,y+math.sin(a)*d*h*.95; b=R.random()*3.14; q=R.uniform(.05,.14); cv.drawLine(u,v,u+math.cos(b)*q,v+math.sin(b)*q,S(R.choice(['#d9bb63','#e8d083','#9a7a2c','#c9a54c']),.016,220))
def well(m,x,y,r=.75):
    cv,R=m.canvas(),m.r; shadow(cv,oval(x,y,r),.14,.18,.08,160); cv.drawPath(oval(x,y,r),F('#4d4840')); n=14
    for k,(q,w) in enumerate(((.86,.24),)):
        for i in range(n): a=i*6.283/n; cv.save(); cv.translate(x+math.cos(a)*r*q,y+math.sin(a)*r*q); cv.rotate(math.degrees(a)); z=rect(-r*w/2,-r*.17,r*w,r*.35,.04); c=lit(R.choice(['#8d897f','#9b968a','#7f7b72']),-.25*math.cos(a-.785)); cv.drawPath(z,F(c)); cv.drawPath(z,S('#3a362f',.02)); cv.restore()
    cv.drawPath(oval(x,y,r*.72),F('#14222a')); cv.drawPath(oval(x+.06,y+.08,r*.58),F('#2f5d70')); cv.drawPath(oval(x-.06,y-.02,r*.2,r*.1),F('#8fc0cc',90)); cv.drawPath(oval(x,y,r*.72),S('#26221c',.03)); cv.drawLine(x-r*1.05,y,x+r*1.05,y,S('#2a1b0e',.15)); cv.drawLine(x-r*1.05,y,x+r*1.05,y,S('#8a6a42',.1)); cv.drawPath(oval(x,y,.12),F('#b79a68')); cv.drawPath(oval(x,y,.12),S('#2a1b0e',.02))
def fountain(m,x,y,r=2):
    cv,R=m.canvas(),m.r; shadow(cv,oval(x,y,r),.18,.24,.12,160)
    def ring(q0,q1,n,c):
        for i in range(n):
            a,b=i*6.2832/n,(i+1)*6.2832/n; k=skia.Path(); k.moveTo(x+math.cos(a)*r*q1,y+math.sin(a)*r*q1); g=(a+b)/2; [k.lineTo(x+math.cos(a+(b-a)*t/6)*r*q1,y+math.sin(a+(b-a)*t/6)*r*q1) for t in range(7)]; [k.lineTo(x+math.cos(b-(b-a)*t/6)*r*q0,y+math.sin(b-(b-a)*t/6)*r*q0) for t in range(7)]; k.close(); cv.drawPath(k,F(lit(c,-.2*math.cos(g-.785)+R.uniform(-.04,.04)))); cv.drawPath(k,S('#4a463e',.022))
    ring(.84,1,26,'#b3ac9c'); w=lambda q,c,a=255:cv.drawPath(oval(x,y,r*q),F(c,a)); w(.84,'#2f6f86'); w(.8,'#3f8aa0'); w(.66,'#57a2b4',150)
    for q in (.72,.6,.47): cv.drawPath(oval(x,y,r*q),S('#d8f0f2',.025,120))
    shadow(cv,oval(x,y,r*.34),.12,.16,.08,120); ring(.26,.36,14,'#c4bdac'); w(.26,'#4b98ab'); shadow(cv,oval(x,y,r*.12),.07,.1,.04,120); w(.12,'#d1cab9'); cv.drawPath(oval(x,y,r*.12),S('#4a463e',.025)); w(.05,'#8a8475')
    for i in range(8): a=i*.785+.2; k=skia.Path(); k.moveTo(x+math.cos(a)*r*.1,y+math.sin(a)*r*.1); k.lineTo(x+math.cos(a)*r*.3,y+math.sin(a)*r*.3); cv.drawPath(k,S('#eefafa',.035,190)); cv.drawPath(oval(x+math.cos(a)*r*.5,y+math.sin(a)*r*.5,.07),F('#eefafa',150))
ROOF=['#8f4a34','#9c5a3b','#7a4334','#6b6158','#59656d','#a0683f','#7d5a3c']
def slope(m,pts,dirv,c,sh):  # a side of a roof: rows of shingles going along the eave
    cv,R=m.canvas(),m.r; xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; cv.save(); cv.clipPath(poly(pts),True); cv.drawPath(poly(pts),F(lit(c,-.45+sh))); x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys); T,Wd=.24,.3; dx,dy=dirv
    L=(y1-y0) if dy else (x1-x0); A=(x1-x0) if dy else (y1-y0); n=int(L/T)+2
    for i in range(n):
        t=i*T; o=-(.5*Wd if i%2 else 0)-.05
        while o<A+Wd:
            w=Wd*R.uniform(.92,1.06); k=lit(c,sh+R.uniform(-.1,.1)); pos=(y0+t if dy>0 else y1-t-T*1.25) if dy else (x0+t if dx>0 else x1-t-T*1.25); z=rect(x0+o,pos,w-.015,T*1.25,.04) if dy else rect(pos,y0+o,T*1.25,w-.015,.04); cv.drawPath(z,F(k)); cv.drawPath(z,S(lit(c,-.6),.014,150)); o+=w
    cv.restore()
def roof(m,x,y,w,h,c=None,hip=False,chim=True,ax=None,ov=.18):
    m.canvas(); m.cv.getSaveCount()==1 and w>1.8 and h>1.5 and m.cross(x,y,w,h)
    cv,R=m.canvas(),m.r; c=c or R.choice(ROOF); x-=ov;y-=ov;w+=2*ov;h+=2*ov; hz=(w>=h) if ax is None else ax=='h'; shadow(cv,rect(x,y,w,h),.32,.4,.16,175); cx,cy=x+w/2,y+h/2
    if hz:
        i=min(h/2,w/2-.1) if hip else 0; a,b=(x+i,cy),(x+w-i,cy); slope(m,[(x,y),(x+w,y),b,a],(0,-1),c,.14); slope(m,[(x,y+h),(x+w,y+h),b,a],(0,1),c,-.18)
        if hip: slope(m,[(x,y),a,(x,y+h)],(-1,0),c,.06); slope(m,[(x+w,y),b,(x+w,y+h)],(1,0),c,-.1)
    else:
        i=min(w/2,h/2-.1) if hip else 0; a,b=(cx,y+i),(cx,y+h-i); slope(m,[(x,y),(x,y+h),b,a],(-1,0),c,.14); slope(m,[(x+w,y),(x+w,y+h),b,a],(1,0),c,-.18)
        if hip: slope(m,[(x,y),a,(x+w,y)],(0,-1),c,.06); slope(m,[(x,y+h),b,(x+w,y+h)],(0,1),c,-.1)
    if hip:
        for q,e in (((x,y),a),((x,y+h),a if hz else b),((x+w,y),b if hz else a),((x+w,y+h),b)): cv.drawLine(*q,*e,S(lit(c,-.5),.11)); cv.drawLine(*q,*e,S(lit(c,.05),.06))
    cv.drawLine(*a,*b,S(lit(c,-.55),.17)); cv.drawLine(*a,*b,S(lit(c,.22),.1)); cv.drawPath(rect(x,y,w,h),S('#1c120a',.035))
    if chim:
        t=R.uniform(.2,.35) if R.random()<.5 else R.uniform(.65,.8); u,v=(x+w*t,cy-h*.17) if hz else (cx-w*.17,y+h*t); z=rect(u-.25,v-.25,.5,.5); shadow(cv,z,.2,.26,.08,160); cv.drawPath(z,F('#8a8378')); cv.drawPath(rect(u-.25,v-.25,.5,.1),F('#aaa396')); cv.drawPath(z,S('#2b2722',.028)); cv.drawPath(rect(u-.13,v-.13,.26,.26),F('#17130f'))
def walls(m,x,y,w,h,doors=(),wins=(),t=.24,c='#6e5136',stone=False,inner=()):
    """walls on the grid lines. doors/windows: (side 'n s w e', start, length); inner: (x0,y0,x1,y1)"""
    m.wall((x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)); m.e['d']+=[{'n':[x+a,y,x+a+l,y],'s':[x+a,y+h,x+a+l,y+h],'w':[x,y+a,x,y+a+l],'e':[x+w,y+a,x+w,y+a+l]}[s] for s,a,l in doors]
    cv,R=m.canvas(),m.r; seg=[]; gaps={k:[(a,a+l) for s,a,l in list(doors) if s==k] for k in 'nswe'}
    def cut(a,b,G):
        L=[(a,b)]
        for g0,g1 in G: L=[z for p,q in L for z in ((p,min(q,g0)),(max(p,g1),q)) if z[1]-z[0]>.01] if G else L
        return L
    for k,(X,Y,L,hz) in {'n':(x,y,w,1),'s':(x,y+h,w,1),'w':(x,y,h,0),'e':(x+w,y,h,0)}.items():
        for p,q in cut(0,L,gaps[k]): e0=t/2 if p==0 else 0; e1=t/2 if q==L else 0; seg.append((X+p-e0,Y-t/2,q-p+e0+e1,t) if hz else (X-t/2,Y+p-e0,t,q-p+e0+e1))
    for a,b,d,e in inner: seg.append((a,b-t*.35,d-a,t*.7) if b==e else (a-t*.35,b,t*.7,e-b))
    P=skia.Path(); [P.addRect(skia.Rect.MakeXYWH(*z)) for z in seg]; cv.save(); cv.clipPath(rect(x-3,y-3,w+6,h+6),True); shadow(cv,P,.17,.22,.09,170); cv.restore()
    cv.drawPath(P,F(c)); cv.save(); cv.clipPath(P,True)
    for z in seg:
        L=max(z[2],z[3]); a=0
        while a<L: q=R.uniform(.3,.55) if stone else R.uniform(.9,1.8); u=(z[0]+a,z[1],q,z[3]) if z[2]>z[3] else (z[0],z[1]+a,z[2],q); cv.drawPath(rect(*u),F(lit(c,R.uniform(-.12,.14)))); cv.drawPath(rect(*u),S(lit(c,-.5),.018,170)); a+=q
    cv.restore()
    for z in seg: cv.drawPath(rect(*z),S('#17110b',.03)); cv.drawLine(z[0]+.03,z[1]+.035,z[0]+(z[2] if z[2]>z[3] else .03)-.03,z[1]+(z[3] if z[3]>z[2] else .035)-.03+(.03 if z[2]>z[3] else 0),S('#ffffff',.03,70))
    for s,a,l in wins:
        z={'n':(x+a,y-t/2,l,t),'s':(x+a,y+h-t/2,l,t),'w':(x-t/2,y+a,t,l),'e':(x+w-t/2,y+a,t,l)}[s]; cv.drawPath(rect(*z),F('#9cc7d6')); cv.drawPath(rect(*z),S('#17110b',.03)); u=z[2]>z[3]; [cv.drawLine(z[0]+z[2]*f,z[1],z[0]+z[2]*f,z[1]+z[3],S('#3a2412',.025)) if u else cv.drawLine(z[0],z[1]+z[3]*f,z[0]+z[2],z[1]+z[3]*f,S('#3a2412',.025)) for f in (.33,.67)]
    for s,a,l in doors:
        z={'n':(x+a,y-t/2,l,t),'s':(x+a,y+h-t/2,l,t),'w':(x-t/2,y+a,t,l),'e':(x+w-t/2,y+a,t,l)}[s]; cv.drawPath(rect(*z),F('#5a3c1f')); u=z[2]>z[3]
        if LIB: continue
        d=rect(z[0]+.04,z[1]+z[3]/2-.05,z[2]-.08,.1,.02) if u else rect(z[0]+z[2]/2-.05,z[1]+.04,.1,z[3]-.08,.02); cv.drawPath(d,F('#a87843')); cv.drawPath(d,S('#1c120a',.022))
def floor_shadow(m,x,y,w,h,a=110): # the walls darken the floor near them
    cv=m.canvas(); cv.save(); cv.clipPath(rect(x,y,w,h),True); k=skia.Path(); k.addRect(skia.Rect.MakeXYWH(x-1,y-1,w+2,h+2)); k.addRect(skia.Rect.MakeXYWH(x+.1,y+.1,w,h)); k.setFillType(skia.PathFillType.kEvenOdd); cv.drawPath(k,F('#0a0805',a,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,.2))); cv.restore()
def tex(m,img,path,alpha=1.0): # paint an array (the whole map's size) inside a path
    cv=m.canvas(); im=np.dstack([np.clip(img,0,255).astype(np.uint8),np.full(img.shape[:2],int(255*alpha),np.uint8)]); cv.save(); cv.clipPath(path,True); cv.drawImageRect(skia.Image.fromarray(im,colorType=skia.kRGBA_8888_ColorType),skia.Rect.MakeWH(m.w,m.h)); cv.restore()
