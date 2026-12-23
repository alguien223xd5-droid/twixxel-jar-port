# Original facades drawn as vector layers over public-domain wall materials
import numpy as np, math, cairocffi as cairo, cv2, sys, os
from PIL import Image
SRC='./fuentes/src/'; OUT='./temporal/env/'
lin=lambda a: (np.asarray(a,np.float32)/255.)**2.2
def enc(c): return (np.clip(c,0,1)**(1/2.2)*255+.5).astype(np.uint8)
def load(n,k): 
    d=SRC+n+'/'; 
    for f in os.listdir(d):
        if any(f.endswith(x) or x in f for x in k): return np.asarray(Image.open(d+f))
def mat(n):
    if n[0].isupper(): c=load(n,['_Color.jpg']);nn=load(n,['_NormalGL.jpg']);r=load(n,['_Roughness.jpg']);a=load(n,['_AmbientOcclusion.jpg'])
    else: c=load(n,['_diff_']);nn=load(n,['_nor_gl_']);r=load(n,['_rough_1k']);a=load(n,['_ao_1k'])
    r=r if r.ndim==2 else r[...,0]; a=np.full(r.shape,255,np.uint8) if a is None else (a if a.ndim==2 else a[...,0]); H,W=r.shape; t=(max(1,W//H),max(1,H//W)); c,nn,r,a=[np.tile(q,t+((1,) if q.ndim==3 else ())) for q in(c,nn,r,a)]; return lin(c[...,:3]),nn[...,:3].astype(np.float32)/255*2-1,r.astype(np.float32)/255,a.astype(np.float32)/255
rng=np.random.default_rng(11)
class Fac:
    def __init__(s,W,H,mw,mh):
        s.W,s.H,s.mw,s.mh=W,H,mw,mh; s.k=W/mw; s.ky=H/mh; s.c=np.zeros((H,W,3),np.float32); s.n=np.zeros((H,W,2),np.float32); s.r=np.full((H,W),.85,np.float32); s.h=np.zeros((H,W),np.float32); s.keep=np.ones((H,W),np.float32); s.dirt=np.zeros((H,W),np.float32); s.Y,s.X=np.mgrid[0:H,0:W].astype(np.float32); s.X=s.X/s.k; s.Y=(H-s.Y)/s.ky
    def wall(s,name,tile,tint=None,bright=1.,sat=1.,rough=0,mask=None):
        c,n,r,a=mat(name); tx=max(1,round(s.mw/tile)); ty=max(1,round(s.mh/tile)); w=max(2,s.W//tx);h=max(2,s.H//ty); f=lambda q: np.tile(cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA),(ty+1,tx+1)+((1,) if q.ndim==3 else ()))[:s.H,:s.W]
        c=f(c*(.55+.45*a[...,None])); 
        if sat!=1: g=c.mean(2,keepdims=True); c=g+(c-g)*sat
        c=c*bright; c=c*np.asarray(tint,np.float32) if tint is not None else c; m=np.ones((s.H,s.W),np.float32) if mask is None else mask; s.c=s.c*(1-m[...,None])+c*m[...,None]; s.n=s.n*(1-m[...,None])+f(n)[...,:2]*m[...,None]; s.r=s.r*(1-m)+np.clip(f(r)+rough,0,1)*m
    def cov(s,draw,blur=0):
        sf=cairo.ImageSurface(cairo.FORMAT_A8,s.W,s.H); c=cairo.Context(sf); c.translate(0,s.H); c.scale(s.k,-s.ky); c.set_source_rgba(0,0,0,1); draw(c); a=np.frombuffer(sf.get_data(),np.uint8).reshape(s.H,sf.get_stride())[:,:s.W].astype(np.float32)/255.; return cv2.GaussianBlur(a,(0,0),blur) if blur else a
    def put(s,m,rgb=None,r=None,z=None,dz=None,flat=True,k=1.):
        m=m*k
        if rgb is not None: s.c=s.c*(1-m[...,None])+np.asarray(rgb,np.float32)*m[...,None]
        if r is not None: s.r=s.r*(1-m)+r*m
        if z is not None: s.h=s.h*(1-m)+z*m
        if dz is not None: s.h=s.h+dz*m
        if flat: s.n=s.n*(1-m[...,None])
    def rect(s,x,y,w,h,rgb=None,rad=0,**k):
        def d(c):
            if rad<=0: c.rectangle(x,y,w,h)
            else:
                r=min(rad,w/2,h/2); c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
            c.fill()
        m=s.cov(d); s.put(m,rgb,**k); return m
    def poly(s,p,rgb=None,**k):
        def d(c): c.move_to(*p[0]);[c.line_to(*q) for q in p[1:]];c.close_path();c.fill()
        m=s.cov(d); s.put(m,rgb,**k); return m
    def line(s,p,w,rgb=None,close=False,**k):
        def d(c): c.set_line_width(w);c.set_line_cap(cairo.LINE_CAP_BUTT);c.move_to(*p[0]);[c.line_to(*q) for q in p[1:]];(c.close_path() if close else None);c.stroke()
        m=s.cov(d); s.put(m,rgb,**k); return m
    def lines(s,segs,w,rgb=None,**k):
        def d(c):
            c.set_line_width(w)
            for a,b in segs: c.move_to(*a);c.line_to(*b)
            c.stroke()
        m=s.cov(d); s.put(m,rgb,**k); return m
    def arch(s,x,y,w,h,rgb=None,**k):
        def d(c): r=w/2; c.move_to(x,y);c.line_to(x+w,y);c.line_to(x+w,y+h-r);c.arc(x+r,y+h-r,r,0,math.pi);c.line_to(x,y);c.close_path();c.fill()
        m=s.cov(d); s.put(m,rgb,**k); return m
    def glass(s,m,cur=None,x=0,y=0,w=1,h=1):
        # dark glass with soft gradient + optional curtains / blinds
        g=.018+.022*np.clip((s.Y-y)/h,0,1); col=np.stack([g*.80,g*.95,g*1.05],2)
        if cur=='cortina':
            t=rng.uniform(.25,.95); e=np.clip((np.abs(s.X-(x+w/2))-(w/2)*(1-t))/.03,0,1); f=.55+.45*np.sin((s.X-x)*2*math.pi/.085+np.sin(s.Y*3)*.6); c=np.array(rng.choice([(.34,.30,.24),(.40,.39,.36),(.26,.28,.30),(.36,.24,.18)])); col=col*(1-e[...,None])+c*(.35+.4*f)[...,None]*e[...,None]*.62
        elif cur=='persiana':
            t=rng.uniform(.2,1.); e=(s.Y>(y+h*(1-t))).astype(np.float32); f=.6+.4*np.sin(s.Y*2*math.pi/.05); col=col*(1-e[...,None])+np.array([.42,.41,.38])*(f*.6)[...,None]*e[...,None]*.7
        elif cur=='luz': col=col+np.array([.05,.035,.015])
        s.c=s.c*(1-m[...,None])+col*m[...,None]; s.r=s.r*(1-m)+.045*m; s.n=s.n*(1-m[...,None])
    def window(s,x,y,w,h,fr=(.72,.72,.70),ft=.055,rec=.14,cur=None,mull=1,trans=None,sill=True,arch=False,sillc=None,deep=None):
        f=s.arch if arch else s.rect; base=float(-rec)
        f(x-.02,y-.02,w+.04,h+.04,(.05,.05,.05),z=base); f(x,y,w,h,fr,r=.45,z=base+.03)
        n=mull+1; pw=(w-ft*(n+1))/n; ys=[(y+ft,h-2*ft)] if trans is None else [(y+ft,h*trans-ft*1.5),(y+h*trans+ft*.5,h*(1-trans)-ft*1.5)]
        for i in range(n):
            for (yy,hh) in ys:
                X0=x+ft+i*(pw+ft); 
                if arch and yy+hh>y+h-w/2: 
                    def d(c,X0=X0,yy=yy,hh=hh): r=w/2-ft; c.save(); c.rectangle(X0,yy,pw,hh); c.clip(); c.move_to(x+ft,y); c.line_to(x+w-ft,y); c.line_to(x+w-ft,y+h-w/2); c.arc(x+w/2,y+h-w/2,r,0,math.pi); c.close_path(); c.fill(); c.restore()
                    m=s.cov(d)
                else: m=s.cov(lambda c,X0=X0,yy=yy,hh=hh:(c.rectangle(X0,yy,pw,hh),c.fill()))
                s.glass(m,cur,x,y,w,h); s.h=s.h*(1-m)+(base)*m
        if sill: s.rect(x-.08,y-.10,w+.16,.09,sillc if sillc is not None else (.42,.41,.39),r=.8,z=.07); s.streak(x-.05,y-.10,w+.1,.8)
    def streak(s,x,y,w,l,k=.5):
        m=((s.X>x)&(s.X<x+w)&(s.Y<y)&(s.Y>y-l)).astype(np.float32); n=cv2.resize(rng.random((3,220)).astype(np.float32),(s.W,s.H),interpolation=cv2.INTER_CUBIC); s.dirt=np.maximum(s.dirt,m*np.clip(1-(y-s.Y)/l,0,1)**1.4*np.clip(n*1.6-.5,0,1)*k)
    def rail(s,x,y,w,h=.95,col=(.03,.03,.032),bars=.115,top=.05,H=.45,glassy=False):
        if glassy: m=s.rect(x,y,w,h,(.10,.13,.14),r=.12,z=H,k=.55)
        else: n=int(w/bars); s.lines([((x+i*w/n,y),(x+i*w/n,y+h)) for i in range(n+1)],.022,col,r=.5,z=H)
        s.rect(x-.02,y+h-top/2,w+.04,top,col if not glassy else (.5,.5,.51),r=.35,z=H+.03); s.rect(x-.02,y,w+.04,.035,col,r=.5,z=H)
    def ac(s,x,y): s.rect(x,y,.82,.56,(.62,.62,.59),r=.6,z=.34,rad=.03); 
    def ac_detail(s,x,y):
        m=s.cov(lambda c:(c.arc(x+.33,y+.28,.22,0,6.3),c.fill())); s.put(m,(.10,.10,.10),r=.7); s.lines([((x+.12,y+.10+i*.045),(x+.54,y+.10+i*.045)) for i in range(9)],.012,(.45,.45,.43),r=.6); s.streak(x+.1,y,.6,1.4,.7)
    def slab(s,y,h=.22,rgb=(.45,.44,.42),out=.12,x=0,w=None): s.rect(x,y,s.mw if w is None else w,h,rgb,r=.8,z=out); s.streak(x,y,s.mw if w is None else w,.7,.45)
    def finish(s,name,aok=1.0,var=.10):
        # large scale tone variation (tileable), grime, relief occlusion
        g=rng.random((6,6)).astype(np.float32); g=np.tile(g,(3,3)); v=cv2.resize(g,(s.W*3,s.H*3),interpolation=cv2.INTER_CUBIC)[s.H:2*s.H,s.W:2*s.W]; gl=s.r<.10; s.c=s.c*np.where(gl,1,1+(v-.5)*var*2)[...,None]; s.c=s.c*(1-np.where(gl,0,s.dirt)*.55)[...,None]
        T=lambda a:np.tile(a,(3,3)); C=lambda a:a[s.H:2*s.H,s.W:2*s.W]; hh=T(s.h); ao=np.ones_like(s.h)
        for R,w in((.06,.35),(.16,.35),(.42,.30)): b=C(cv2.GaussianBlur(hh,(0,0),R*s.k)); ao-=np.clip((b-s.h)/(R*2.0),0,1)*w*aok
        # contact shade cast downwards by ledges
        sh=np.zeros_like(s.h)
        for d in(.10,.22,.38,.60): 
            q=int(d*s.ky); up=np.roll(s.h,q,0); sh=np.maximum(sh,np.clip((up-s.h-d*.22)*2.4,0,1)*(1-d*.9))
        ao*=1-.42*cv2.GaussianBlur(sh,(0,0),1.2); s.c=s.c*np.clip(ao,.18,1)[...,None]
        hs=cv2.GaussianBlur(hh,(0,0),.7); gx=C(cv2.Sobel(hs,cv2.CV_32F,1,0,ksize=3))/8*s.k; gy=C(cv2.Sobel(hs,cv2.CV_32F,0,1,ksize=3))/8*s.ky; nx=np.clip(-gx*.55,-1.6,1.6)+s.n[...,0]*.8; ny=np.clip(gy*.55,-1.6,1.6)+s.n[...,1]*.8; q=1/np.sqrt(nx*nx+ny*ny+1); 
        N=np.stack([nx*q*.5+.5,ny*q*.5+.5,np.clip(s.r,0.02,1)],2); Image.fromarray(enc(s.c)).save(OUT+name+'_c.png'); Image.fromarray((np.clip(N,0,1)*255+.5).astype(np.uint8)).save(OUT+name+'_n.png'); return enc(s.c)
CUR=['cortina','persiana',None,'cortina','luz','persiana','cortina',None]
def pick(): return CUR[rng.integers(len(CUR))]
def apto_balcon():
    f=Fac(1024,1024,14.,12.8); f.wall('PaintedPlaster017',3.5,(1.0,.985,.95),.92); F=3.2
    for j in range(4):
        y=j*F; f.slab(y-.0,.20,(.50,.49,.47),.10)
        for i in range(4):
            x=i*3.5
            if i%2==0: f.window(x+.55,y+.28,2.35,2.35,(.10,.10,.105),.05,.22,pick(),1,None,False)
            else: f.window(x+.75,y+1.05,1.75,1.45,(.10,.10,.105),.05,.14,pick(),1)
        for i in(0,2): x=i*3.5+.2; f.rect(x,y+.0,3.05,.20,(.56,.55,.53),r=.8,z=.95); f.rail(x+.03,y+.20,2.98,1.0,glassy=(j%2==0) or True,H=.95)
    if True: f.ac(12.4,3.9); f.ac_detail(12.4,3.9); f.ac(5.2,10.35); f.ac_detail(5.2,10.35)
    return f.finish('f_apto_balcon')
def apto_ladrillo():
    f=Fac(1024,1024,14.,12.8); f.wall('brick_wall_10',2.4,(1.05,.98,.95),1.15,1.05); F=3.2
    for j in range(4):
        y=j*F; f.slab(y,.24,(.60,.585,.55),.05)
        for i in range(4):
            x=i*3.5; w=1.9 if i%2 else 1.5; f.window(x+(3.5-w)/2,y+1.0,w,1.55,(.80,.80,.78),.06,.16,pick(),1 if w>1.6 else 0,.72); f.rect(x+(3.5-w)/2-.1,y+2.55,w+.2,.20,(.60,.585,.55),r=.8,z=.03)
    for i in(1,3): f.rect(i*3.5-.18,0,.36,12.8,(.40,.30,.24),r=.9,z=.06,k=.35,flat=False)
    return f.finish('f_apto_ladrillo')
def colonial():
    f=Fac(1024,1024,12.,10.5); f.wall('PaintedPlaster017',3.0,(1,1,1),.95); F=3.5; wood=(.10,.052,.028)
    for j in range(3):
        y=j*F; f.rect(0,y,12,.16,(.86,.85,.82),r=.8,z=.10); f.rect(0,y+.16,12,.05,(.80,.79,.76),r=.8,z=.05); f.streak(0,y,12,.7,.4)
        for i in range(4):
            x=i*3.0+.95; f.rect(x-.16,y+.21,1.42,2.72,(.88,.87,.84),r=.8,z=.045); f.window(x,y+.21,1.1,2.5,wood,.07,.12,pick() if (i+j)%3 else None,1,.74,False)
            op=(i*7+j*3)%4!=1
            for sg in(-1,1):
                sx=x-.56 if sg<0 else x+1.12
                if op: f.rect(sx,y+.25,.54,2.42,wood,r=.65,z=.07); f.lines([((sx+.06,y+.35+k*.065),(sx+.48,y+.35+k*.065)) for k in range(35)],.018,(.045,.022,.012),r=.7,dz=-.015)
            if (i+j)%2==0: f.rect(x-.62,y+.0,2.34,.20,(.35,.33,.30),r=.8,z=.75); f.rail(x-.58,y+.2,2.26,.98,(.022,.022,.022),.10,.05,.75)
    return f.finish('f_colonial')
def moderno():
    f=Fac(1024,1024,16.,14.4); f.wall('concrete_wall_008',4.0,(1,1,1),1.35); F=3.6
    for j in range(4):
        y=j*F; f.rect(0,y+1.05,16,1.75,(.035,.036,.038),r=.4,z=-.10); 
        for i in range(8): 
            x=i*2.0; m=f.cov(lambda c,x=x:(c.rectangle(x+.035,y+1.09,1.93,1.67),c.fill())); f.glass(m,pick(),x,y+1.1,2.,1.7); f.h=f.h*(1-m)-.16*m
        f.lines([((i*2.0,y+1.05),(i*2.0,y+2.8)) for i in range(9)],.06,(.30,.31,.32),r=.35,z=-.04); f.rect(0,y+.98,16,.09,(.55,.55,.54),r=.5,z=.10); f.streak(0,y+.98,16,.9,.6); f.lines([((i*4.0+.01,y-.8),(i*4.0+.01,y+1.0)) for i in range(4)],.02,(.12,.12,.12),dz=-.02)
        if j%2==0: f.ac(4.6+j,y+.18); f.ac_detail(4.6+j,y+.18)
    return f.finish('f_moderno')
def hotel():
    f=Fac(1024,1024,16.,12.8); f.wall('white_stucco',4.0,(1,1,1),1.02); F=3.2
    for j in range(4):
        y=j*F
        for i in range(4):
            x=i*4.0; f.rect(x+.18,y+.25,3.64,2.55,(.58,.57,.55),r=.8,z=-.9); f.window(x+.55,y+.25,2.9,2.35,(.55,.56,.57),.05,1.0,pick(),2,None,False); f.rect(x+.05,y-.02,3.9,.27,(.90,.89,.87),r=.7,z=.25); f.rail(x+.10,y+.25,3.8,1.0,glassy=True,H=.25)
        for i in range(5): f.rect(i*4.0-.14,y,.28,3.2,(.88,.875,.85),r=.75,z=.30)
    return f.finish('f_hotel',.8)
def medio():
    f=Fac(1024,1024,14.,12.8); f.wall('PaintedPlaster017',3.5,(1,1,1),.95); F=3.2
    for j in range(4):
        y=j*F
        for i in range(4):
            x=i*3.5+.65; f.rect(x-.12,y+.85,2.44,1.80,(.62,.61,.58),r=.8,z=.04); f.window(x,y+.97,2.2,1.55,(.55,.56,.57),.05,.13,pick(),2)
            if (i*5+j*3)%7==2: f.ac(x+.7,y+.12); f.ac_detail(x+.7,y+.12)
        f.rect(0,y+3.05,14,.15,(.50,.49,.46),r=.8,z=.07)
    f.lines([((3.45,0),(3.45,12.8)),((10.52,0),(10.52,12.8))],.10,(.30,.30,.29),r=.5,z=.10)
    return f.finish('f_medio')
def bodega():
    f=Fac(1024,1024,16.,8.); f.wall('CorrugatedSteel005',2.0,(1.,1.,1.),1.6,0.); f.r=np.clip(f.r,.45,1); f.rect(0,0,16,1.0,(.42,.41,.39),r=.9,z=.05)
    for i in range(4): f.window(i*4+.9,5.7,2.2,1.1,(.20,.21,.21),.05,.05,None,3,None,False)
    f.lines([((i*4.0,0),(i*4.0,8)) for i in range(4)],.12,(.22,.23,.23),r=.5,z=.10); f.streak(0,5.7,16,4.5,.8); f.streak(0,8,16,5,.6)
    return f.finish('f_bodega')
def casa():
    f=Fac(1024,512,14.,7.); f.wall('PaintedPlaster017',3.5,(1,1,1),.98); w=(.86,.86,.84)
    for j in range(2):
        y=j*3.5
        for i in range(4):
            x=i*3.5
            if j==0 and i==1: f.rect(x+1.0,0,1.25,2.45,(.90,.89,.86),r=.7,z=.05); f.rect(x+1.12,0,1.0,2.3,(.20,.085,.045),r=.45,z=-.06); f.rect(x+1.22,.2,.8,.8,(.15,.06,.03),r=.45,z=-.08); f.rect(x+1.22,1.15,.8,.95,(.15,.06,.03),r=.45,z=-.08)
            else: f.rect(x+.85,y+.82,1.8,1.72,w,r=.7,z=.04); f.window(x+.95,y+.92,1.6,1.5,w,.055,.10,pick(),1,None,True,sillc=(.8,.79,.76))
        f.rect(0,y+3.28,14,.2,(.80,.79,.76),r=.8,z=.06)
    return f.finish('f_casa')
