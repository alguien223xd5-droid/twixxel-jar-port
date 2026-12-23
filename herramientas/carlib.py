# Parametric car builder: original designs made from plan/side curves. Units: metres, y up, +z forward.
import numpy as np, math, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cairocffi as cairo, cv2
from scipy.interpolate import PchipInterpolator as Pchip
from scipy.ndimage import gaussian_filter1d
from ray import BVH, vnormals
TW,TH=2048,1024
def sm(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def curve(k): k=sorted(k); a=np.array(k,float); return Pchip(a[:,0],a[:,1],extrapolate=True)
class Plan:
    """half outline from front centre, along +x side, to rear centre"""
    def __init__(s,zf,zr,w,bowF,bowR,rF,rR,pw=2.0):
        n=400; u=np.linspace(0,1,n); wF=float(w(zf-bowF)); wR=float(w(zr+bowR))
        a=np.stack([wF*u,zf-bowF*u**pw],1); z=np.linspace(zf-bowF,zr+bowR,1200)[1:-1]; b=np.stack([w(z),z],1); c=np.stack([wR*u[::-1],zr+bowR*u[::-1]**pw],1)
        p=np.concatenate([a,b,c]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; m=int(d[-1]/.004); t=np.linspace(0,d[-1],m); q=np.stack([np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])],1); st=d[-1]/(m-1)
        def smooth(q,sig):
            x=np.r_[-q[::-1][:-1,0],q[:,0],-q[::-1][1:,0]]; z=np.r_[q[::-1][:-1,1],q[:,1],q[::-1][1:,1]]; k=len(q)-1; return np.stack([gaussian_filter1d(x,sig)[k:k+len(q)],gaussian_filter1d(z,sig)[k:k+len(q)]],1)
        qf=smooth(q,rF/st*.55); qr=smooth(q,rR/st*.55); h=sm(.45,.55,t/d[-1])[:,None]; q=qf*(1-h)+qr*h; q[0,0]=q[-1,0]=0
        s.q=q; s.s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s.L=s.s[-1]; g=np.gradient(q,axis=0); g/=np.linalg.norm(g,axis=1,keepdims=True); s.n=np.stack([-g[:,1],g[:,0]],1)
        a=np.argmax(s.n[:,0]>.7071); b=len(s.n)-1-np.argmax(s.n[::-1,0]>.7071); s.cA=s.s[a]; s.cC=s.s[b]
    def at(s,x): x=np.asarray(x,float); return np.stack([np.interp(x,s.s,s.q[:,0]),np.interp(x,s.s,s.q[:,1])],-1)
    def nrm(s,x): x=np.asarray(x,float); n=np.stack([np.interp(x,s.s,s.n[:,0]),np.interp(x,s.s,s.n[:,1])],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
    def s_of_z(s,z): 
        m=(s.s>s.cA*.98)&(s.s<s.cC*1.02); return np.interp(-np.asarray(z,float),-s.q[m][:,1],s.s[m])
    def t2s(s,t): return np.interp(t,[0,1,2,3],[0,s.cA,s.cC,s.L])
class Mesh:
    def __init__(s): s.V=[];s.N=[];s.UV=[];s.T=[];s.G=[];s.n=0
    def add(s,V,T,UV,N=None,g=0,weld=True):
        V=np.asarray(V,float).reshape(-1,3);T=np.asarray(T,int).reshape(-1,3);UV=np.broadcast_to(np.asarray(UV,float),(len(V),2)) if np.ndim(UV)==1 else np.asarray(UV,float).reshape(-1,2)
        if N is None:
            if weld:
                k=np.round(V*20000).astype(np.int64);_,i=np.unique(k,axis=0,return_inverse=True);i=i.ravel();f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);a=np.zeros((i.max()+1,3))
                for q in range(3): np.add.at(a,i[T[:,q]],f)
                N=a[i]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
            else: N=vnormals(V,T)
        s.V.append(V);s.N.append(N);s.UV.append(UV);s.T.append(T+s.n);s.G.append(np.full(len(V),g));s.n+=len(V)
    def out(s): return np.concatenate(s.V),np.concatenate(s.N),np.concatenate(s.UV),np.concatenate(s.T),np.concatenate(s.G)
def grid(a,b,flip=False):
    o=[]
    for i in range(a-1):
        for j in range(b-1):
            q=[i*b+j,(i+1)*b+j,(i+1)*b+j+1,i*b+j+1]; o+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])] if not flip else [(q[0],q[2],q[1]),(q[0],q[3],q[2])]
    return np.array(o,int)
def mirror(V): V=np.asarray(V).copy();V[...,0]*=-1;return V
# ------------------------------------------------------------------ textures
class Tex:
    """vector layers drawn in metres inside atlas strips"""
    L=('r','g','b','paint','rough','metal','emis','glass','h')
    def __init__(s):
        s.sf={k:cairo.ImageSurface(cairo.FORMAT_A8,TW,TH) for k in s.L}; s.a={}
        s.base={k:np.zeros((TH,TW),np.float32) for k in s.L}; s.zone=None
    def setzone(s,x0,y0,sx,sy,ox=0,oy=0): s.zone=(x0,y0,sx,sy,ox,oy)   # pixel = x0+(X-ox)*sx , y0-(Y-oy)*sy
    def fillrect(s,x0,y0,x1,y1,**k):
        for n,v in k.items(): s.base[n][y0:y1,x0:x1]=v
    def cov(s,draw,blur=0):
        sf=cairo.ImageSurface(cairo.FORMAT_A8,TW,TH); c=cairo.Context(sf); x0,y0,sx,sy,ox,oy=s.zone; c.translate(x0,y0); c.scale(sx,-sy); c.translate(-ox,-oy); c.set_source_rgba(0,0,0,1); draw(c)
        a=np.frombuffer(sf.get_data(),np.uint8).reshape(TH,sf.get_stride())[:,:TW].astype(np.float32)/255.
        if blur: a=cv2.GaussianBlur(a,(0,0),blur)
        return a
    def put(s,m,rgb=None,k=1.0,add=False,**kw):
        if rgb is not None:
            for n,v in zip('rgb',rgb): s.base[n]=s.base[n]*(1-m*k)+v*m*k
        for n,v in kw.items():
            if n=='h': s.base['h']=s.base['h']+m*v
            else: s.base[n]=s.base[n]*(1-m*k)+v*m*k
    def poly(s,pts,r=0,**kw): m=s.cov(lambda c:rpoly(c,pts,r)); s.put(m,**kw); return m
    def line(s,pts,w,blur=0,close=False,curve_=False,**kw):
        def d(c):
            c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); path(c,pts,close,curve_); c.stroke()
        m=s.cov(d,blur); s.put(m,**kw); return m
    def circ(s,x,y,r,ry=None,**kw):
        def d(c): c.save(); c.translate(x,y); c.scale(1,(ry or r)/r); c.arc(0,0,r,0,2*math.pi); c.restore(); c.fill()
        m=s.cov(d); s.base['h']*=1-(m>.5)*(1. if kw.get('metal') else 0.); s.put(m,**kw); return m
    def gap(s,pts,close=False,w=.006,curve_=True):  # panel gap
        m=s.line(pts,w*2.2,.8,close,curve_,rgb=(.02,.02,.022),k=.55); m=s.line(pts,w,0,close,curve_,rgb=(.012,.012,.014),k=.95,rough=.8,paint=0,h=-.006); 
def path(c,pts,close=False,cur=False):
    pts=[tuple(p) for p in pts]
    if not cur or len(pts)<3:
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
    else:
        P=pts; n=len(P); c.move_to(*P[0]); 
        for i in range(n-1 if not close else n):
            p0=P[(i-1)%n] if (close or i>0) else P[0]; p1=P[i]; p2=P[(i+1)%n]; p3=P[(i+2)%n] if (close or i+2<n) else P[-1]; k=6.5
            c.curve_to(p1[0]+(p2[0]-p0[0])/k,p1[1]+(p2[1]-p0[1])/k,p2[0]-(p3[0]-p1[0])/k,p2[1]-(p3[1]-p1[1])/k,p2[0],p2[1])
    if close: c.close_path()
def rpoly(c,pts,r):
    n=len(pts)
    if r<=0: path(c,pts,True); c.fill(); return
    P=[np.array(p,float) for p in pts]; c.new_path()
    for i in range(n):
        a,b,d=P[i-1],P[i],P[(i+1)%n]; u=a-b; v=d-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); q=min(r,lu*.49,lv*.49); p1=b+u/lu*q; p2=b+v/lv*q
        if i==0: c.move_to(*p1)
        else: c.line_to(*p1)
        c.curve_to(*(p1+(b-p1)*.56),*(p2+(b-p2)*.56),*p2)
    c.close_path(); c.fill()
def finish(tex,hscale=1.0):
    b=tex.base; rgb=np.stack([b['r'],b['g'],b['b']],2); enc=lambda c: np.where(np.clip(c,0,1)<=.0031308,np.clip(c,0,1)*12.92,1.055*np.clip(c,1e-6,1)**(1/2.4)-.055)
    A=(enc(rgb)*255+.5).astype(np.uint8)
    # B: paint mask, roughness, emissive code
    B=np.stack([np.clip(b['paint'],0,1),np.clip(b['rough'],0.02,1),np.clip(b['emis'],0,1)],2); B=(B*255+.5).astype(np.uint8)
    H=b['h'].astype(np.float32); px=tex.px if hasattr(tex,'px') else 350.; gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3)/8*px*hscale; gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3)/8*px*hscale; n=np.stack([-gx,gy,np.ones_like(gx)],2); n/=np.linalg.norm(n,axis=2,keepdims=True)
    met=np.clip(b['metal'],0,1)*.6; met=np.where(b['glass']>.5,1.0,met)      # C.b: 0..0.6 metalness, 1 = glass
    C=np.stack([n[...,0]*.5+.5,n[...,1]*.5+.5,met],2); C=(C*255+.5).astype(np.uint8); return A,B,C
