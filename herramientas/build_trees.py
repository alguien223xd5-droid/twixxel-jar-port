import numpy as np, cv2, math, cairocffi as cairo, json, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image; from build_cars import tube, grid
from ray import vnormals
S='./fuentes/src/'; OUT='./temporal/plants/'; os.makedirs(OUT+'raw',exist_ok=True); rng=np.random.default_rng(21); N=1024
A=np.zeros((N,N,4),np.float32)
def leaves(n):
    c=np.asarray(Image.open(f'{S}{n}/{n}_1K-JPG_Color.jpg').convert('RGB')).astype(np.float32)/255; a=np.asarray(Image.open(f'{S}{n}/{n}_1K-JPG_Opacity.jpg').convert('L')); m=(a>128).astype(np.uint8); k,l,s,_=cv2.connectedComponentsWithStats(m); o=[]
    for i in range(1,k):
        x,y,w,h,ar=s[i]
        if ar<1500: continue
        o.append(np.dstack([c[y:y+h,x:x+w],(l[y:y+h,x:x+w]==i).astype(np.float32)]))
    return o
def stamp(dst,leaf,cx,cy,size,ang,tone):
    h,w=leaf.shape[:2]; k=size/max(h,w); M=cv2.getRotationMatrix2D((w/2,h/2),ang,k); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2; H,W=dst.shape[:2]; pm=leaf.copy(); pm[...,:3]*=pm[...,3:]; r=cv2.warpAffine(pm,M,(W,H),flags=cv2.INTER_AREA); a=r[...,3:4]; dst[...,:3]=dst[...,:3]*(1-a)+r[...,:3]*np.asarray(tone); dst[...,3:4]=dst[...,3:4]*(1-a)+a
def cluster(n,size,ls,count,lo,hi,tone,spread=.40,flowers=None):
    d=np.zeros((size,size,4),np.float32); twig=(.16,.11,.07)
    for t in range(9):
        a=2*math.pi*t/9+rng.uniform(-.3,.3); L=size*spread*rng.uniform(.7,1.05); m=np.zeros((size,size),np.uint8); p=np.array([size/2,size/2]); 
        for s in range(5): q=p+np.array([math.cos(a),math.sin(a)])*L/5; a+=rng.uniform(-.25,.25); cv2.line(m,tuple(p.astype(int)),tuple(q.astype(int)),255,max(1,int(4-s*.7)),cv2.LINE_AA); p=q
        mm=(m/255.)[...,None]; d[...,:3]=d[...,:3]*(1-mm)+np.array(twig)*mm; d[...,3:4]=np.maximum(d[...,3:4],mm)
    for i in range(count):
        f=i/count; r=size*spread*math.sqrt(rng.random())*(1.12-.25*f); a=rng.uniform(0,2*math.pi); depth=.45+.55*f; tn=np.array(tone)*depth*rng.uniform(.8,1.2)*np.array([rng.uniform(.92,1.10),1,rng.uniform(.85,1.1)]); stamp(d,ls[rng.integers(len(ls))],size/2+r*math.cos(a),size/2+r*math.sin(a),size*rng.uniform(lo,hi),math.degrees(-a)+rng.uniform(-50,50),tn)
    if flowers:
        for i in range(flowers[1]):
            r=size*spread*1.05*math.sqrt(rng.random()); a=rng.uniform(0,2*math.pi); c=(size/2+r*math.cos(a),size/2+r*math.sin(a)); col=np.array(flowers[0])*rng.uniform(.7,1.15)
            for k in range(5): m=np.zeros((size,size),np.uint8); b=k*1.2566+a; cv2.ellipse(m,(int(c[0]+4*math.cos(b)),int(c[1]+4*math.sin(b))),(5,3),math.degrees(b),0,360,255,-1,cv2.LINE_AA); mm=(m/255.)[...,None]; d[...,:3]=d[...,:3]*(1-mm)+np.clip(col,0,1)*mm; d[...,3:4]=np.maximum(d[...,3:4],mm)
    return d
def frond(w,h,dry=0.):
    d=np.zeros((h,w,4),np.float32); n=62
    for sg in(1,-1):
        for i in range(n):
            f=i/(n-1); x=w*(.05+.90*f); L=h*.47*(math.sin(math.pi*min(1,.18+f*.86))**.7)*rng.uniform(.88,1.04); a=math.radians(62-34*f)*sg; y0=h/2; x1=x+L*math.cos(abs(a))*1.0; y1=y0-L*math.sin(a); g=np.array([.20,.36,.10])*rng.uniform(.72,1.2); g=g*(1-dry)+np.array([.46,.38,.18])*dry*rng.uniform(.7,1.1); wd=h*.0125+1.2; nx,ny=-(y1-y0),(x1-x); q=math.hypot(nx,ny)+1e-6; nx/=q;ny/=q; mx,my=(x*.55+x1*.45),(y0*.55+y1*.45)-sg*3; pts=np.array([(x-nx*wd*.5,y0-ny*wd*.5),(mx-nx*wd,my-ny*wd),(x1,y1),(mx+nx*wd,my+ny*wd),(x+nx*wd*.5,y0+ny*wd*.5)]); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.round(pts*16).astype(np.int32)],255,cv2.LINE_AA,4); mm=(m/255.)[...,None]; tip=np.clip((np.mgrid[0:h,0:w][1]-x)/(x1-x+1e-3),0,1)[...,None]; c=g*(1-.25*tip)+np.array([.42,.40,.14])*.35*tip; d[...,:3]=d[...,:3]*(1-mm)+c*mm; d[...,3:4]=np.maximum(d[...,3:4],mm)
    m=np.zeros((h,w),np.uint8); cv2.line(m,(0,h//2),(int(w*.97),h//2),255,max(2,h//50),cv2.LINE_AA); mm=(m/255.)[...,None]; d[...,:3]=d[...,:3]*(1-mm)+np.array([.44,.42,.18])*mm; d[...,3:4]=np.maximum(d[...,3:4],mm); return d
def tuft(size):
    d=np.zeros((size,size,4),np.float32)
    for i in range(70):
        x0=size*(.5+rng.normal(0,.13)); b=rng.normal(0,.35); L=size*rng.uniform(.45,.95); p=[]
        for s in range(8): f=s/7; p.append((x0+b*L*f*f,size-1-L*f*(1-.12*abs(b)*f)))
        c=np.array([.16,.30,.07])*rng.uniform(.6,1.45)+np.array([.10,.05,0])*rng.random()
        for s in range(7): m=np.zeros((size,size),np.uint8); cv2.line(m,tuple(np.round(np.array(p[s])*16).astype(int)),tuple(np.round(np.array(p[s+1])*16).astype(int)),255,max(1,int(4*(1-s/7))),cv2.LINE_AA,4); mm=(m/255.)[...,None]; d[...,:3]=d[...,:3]*(1-mm)+c*(.55+.6*s/7)*mm; d[...,3:4]=np.maximum(d[...,3:4],mm)
    return d
ls1=leaves('LeafSet024');ls2=leaves('LeafSet022');ls3=leaves('LeafSet002')
def put(x,y,d): h,w=d.shape[:2]; A[y:y+h,x:x+w]=d
put(0,0,frond(512,256)); put(512,0,frond(512,256,.35)); put(0,256,cluster('a',512,ls1,560,.055,.095,(.62,.72,.55))); put(512,256,cluster('b',512,ls2,520,.06,.10,(.72,.82,.60)))
put(0,768,cluster('c',256,ls3 if ls3 else ls2,210,.09,.14,(.70,.80,.60))); put(256,768,tuft(256)); put(512,768,cluster('d',256,ls2,150,.09,.14,(.70,.80,.58),.42,((.93,.30,.55),75)))
# bark tiles
Y,X=np.mgrid[0:256,0:128].astype(np.float32); n=cv2.resize(rng.random((64,16)).astype(np.float32),(128,256),interpolation=cv2.INTER_CUBIC); n2=cv2.resize(rng.random((10,40)).astype(np.float32),(128,256),interpolation=cv2.INTER_CUBIC); ring=(np.sin(Y*2*math.pi/16+np.sin(X*2*math.pi/128)*.8)*.5+.5)**.6; b1=np.dstack([np.full_like(X,.44),np.full_like(X,.38),np.full_like(X,.31)])*(.45+.55*ring*(.6+.6*n))[...,None]; b2=np.dstack([np.full_like(X,.30),np.full_like(X,.235),np.full_like(X,.17)])*(.45+.75*n2*(.6+.6*n))[...,None]; A[768:1024,768:896,:3]=b1;A[768:1024,896:1024,:3]=b2;A[768:1024,768:1024,3]=1
# bleed colour under transparent texels
c=A[...,:3].copy(); a=A[...,3]; w=(a>.02).astype(np.float32); acc=c*w[...,None]; 
for r in(2,4,8,16,32): bl=cv2.GaussianBlur(acc,(0,0),r); bw=cv2.GaussianBlur(w,(0,0),r); fill=bl/np.maximum(bw,1e-4)[...,None]; mk=(w<.5)&(bw>1e-3); c[mk]=np.where(w[mk][:,None]>0,c[mk],fill[mk]); 
A[...,:3]=c; Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8),'RGBA').save(OUT+'follaje.png')
U=lambda x0,y0,x1,y1:(x0/N,y0/N,x1/N,y1/N); FA,FB,CA,CB,CC,TU,CD=U(4,2,508,254),U(516,2,1020,254),U(6,262,506,762),U(518,262,1018,762),U(3,771,253,1021),U(258,770,510,1022),U(515,771,765,1021); BP,BT=U(770,770,894,1022),U(898,770,1022,1022)
class Pl:
    def __init__(s): s.V=[];s.N=[];s.U=[];s.T=[];s.A=[];s.n=0
    def add(s,V,Nn,U,T,a): V=np.asarray(V,float); s.V.append(V);s.N.append(np.asarray(Nn,float));s.U.append(np.asarray(U,float));s.T.append(np.asarray(T,int)+s.n);s.A.append(np.broadcast_to(np.asarray(a,float),(len(V),)));s.n+=len(V)
    def trunk(s,pts,r,uv,n=8,rep=1.2,ao=.8):
        V=[];Uu=[];Nn=[]; L=0
        for i,(p,q) in enumerate(zip(pts,r)):
            if i: L+=np.linalg.norm(np.array(p)-np.array(pts[i-1]))
            for k in range(n+1): a=2*math.pi*k/n; V.append((p[0]+q*math.sin(a),p[1],p[2]+q*math.cos(a))); Nn.append((math.sin(a),0,math.cos(a))); f=(L/rep)%1.0 if False else abs((L/rep)%2-1); Uu.append((uv[0]+(uv[2]-uv[0])*abs(2*k/n-1),uv[1]+(uv[3]-uv[1])*f))
        s.add(V,Nn,Uu,grid(len(pts),n+1)[:, ::-1],ao)
    def out(s): return [np.concatenate(x) for x in(s.V,s.N,s.U,s.T,s.A)]
def palma(H,lean,nf,seg,ndead,seed,sides=8,tseg=6):
    r=np.random.default_rng(seed); p=Pl(); top=np.array([lean,H,lean*.3]); pts=[(lean*(k/tseg)**2,H*k/tseg,lean*.3*(k/tseg)**2) for k in range(tseg+1)]; rad=[.24 if k==0 else .165-.05*k/tseg for k in range(tseg+1)]; p.trunk(pts,rad,BP,sides,1.1)
    for i in range(nf+ndead):
        dead=i>=nf; a=2*math.pi*i*.381966+r.uniform(-.15,.15); el=(1.15-1.25*((i%nf)/nf)) if not dead else -.95; L=r.uniform(2.9,3.5) if not dead else 1.9; w=.62; uv=FB if (dead or r.random()<.3) else FA; dirh=np.array([math.sin(a),0,math.cos(a)]); side=np.array([math.cos(a),0,-math.sin(a)]); q=top+np.array([0,.05,0]); e=el; V=[];Uu=[];Nn=[];ao=[]
        for k in range(seg+1):
            f=k/seg; d=dirh*math.cos(e)+np.array([0,math.sin(e),0]); up=np.array([0,math.cos(e),0])-dirh*math.sin(e); ww=w*(.35+.75*math.sin(math.pi*min(1,.12+f*.80))); dr=.30+.25*f
            for sg in(-1,0,1): V.append(q+side*sg*ww-up*(abs(sg)*ww*dr)); Uu.append((uv[0]+(uv[2]-uv[0])*f,uv[1]+(uv[3]-uv[1])*(.5+.5*sg))); Nn.append(up*.8+side*sg*.35+np.array([0,.35,0])); ao.append(.62+.38*f if not dead else .5)
            q=q+d*L/seg; e-=(1.55 if not dead else .35)/seg*(1+.6*f)
        Nn=np.array(Nn); Nn/=np.linalg.norm(Nn,axis=1,keepdims=True); p.add(V,Nn,Uu,grid(seg+1,3),ao)
    return p.out()
def arbol(H,crown,nc,size,uv,seed,branches=5,sides=7,flat=.75,cz=.64):
    r=np.random.default_rng(seed); p=Pl(); C=np.array([0,H*cz,0]); R=crown; hb=H*(cz-.24); p.trunk([(0,0,0),(.03,hb*.5,.02),(.0,hb,0)],[.26*H/8,.17*H/8,.145*H/8],BT,sides,1.3)
    lob=[]
    for b in range(branches):
        a=2*math.pi*b/branches+r.uniform(-.3,.3); e=r.uniform(.55,1.1); L=R*r.uniform(.75,1.0); m=np.array([math.sin(a)*L*.45,hb+L*.42*e,math.cos(a)*L*.45]); t=np.array([math.sin(a)*L*.85,hb+L*.95*e,math.cos(a)*L*.85]); p.trunk([(0,hb*.96,0),tuple(m),tuple(t)],[.10*H/8,.065*H/8,.03*H/8],BT,4,1.3,.55); lob.append((t+np.array([0,R*.10,0]),R*r.uniform(.46,.62)))
    if not lob:
        for b in range(5): a=2*math.pi*b/5; lob.append((np.array([math.sin(a)*R*.62,hb+R*.62,math.cos(a)*R*.62]),R*.55))
    lob.append((np.array([0,hb+R*flat*1.25,0]),R*.62))
    for i in range(nc):
        LC,LR=lob[i%len(lob)]; z=1-2*(i+.5)/nc; a=i*2.39996+r.uniform(-.2,.2); s=math.sqrt(1-z*z); rr=r.uniform(.60,.98) if i%4 else r.uniform(.2,.5); d=np.array([s*math.cos(a),z,s*math.sin(a)]); c=LC+d*np.array([LR,LR*(.55+.4*flat),LR])*rr; 
        if c[1]<hb*.98: c[1]=hb+r.uniform(0,.5)
        n=d+r.normal(0,.35,3); n/=np.linalg.norm(n); u=np.cross(n,[0,1,0] if abs(n[1])<.9 else [1,0,0]); u/=np.linalg.norm(u); v=np.cross(n,u); th=r.uniform(0,6.28); u,v=u*math.cos(th)+v*math.sin(th),v*math.cos(th)-u*math.sin(th); z_=size*r.uniform(.8,1.2)/2; V=[c-u*z_-v*z_,c+u*z_-v*z_,c+u*z_+v*z_,c-u*z_+v*z_]; Nn=[]; ao=[]
        for q in V: k=(q-C)/np.array([R,R*flat,R]); g=k/np.linalg.norm(k)*.9+np.array([0,.35,0]); Nn.append(g/np.linalg.norm(g)); ao.append(np.clip(.30+.62*min(1.1,np.linalg.norm(k))+.12*k[1],.25,1))
        p.add(V,Nn,[(uv[0],uv[1]),(uv[2],uv[1]),(uv[2],uv[3]),(uv[0],uv[3])],[(0,1,2),(0,2,3)],ao)
    return p.out()
def mata(size,n,uv,seed,h=.6,up=True):
    r=np.random.default_rng(seed); p=Pl()
    for i in range(n):
        a=math.pi*i/n+r.uniform(-.2,.2); u=np.array([math.cos(a),0,math.sin(a)]); w=size*r.uniform(.8,1.1)/2; H=h*r.uniform(.85,1.15); c=np.array([r.uniform(-.12,.12)*size,0,r.uniform(-.12,.12)*size]); V=[c-u*w,c+u*w,c+u*w+[0,H,0],c-u*w+[0,H,0]]; p.add(V,[(0,1,0)]*4,[(uv[0],uv[3]),(uv[2],uv[3]),(uv[2],uv[1]),(uv[0],uv[1])],[(0,1,2),(0,2,3)],[.35,.35,1,1])
    return p.out()
def arbusto(R,n,uv,seed,size): 
    r=np.random.default_rng(seed); p=Pl(); C=np.array([0,R*.55,0])
    for i in range(n):
        z=1-1.35*(i+.5)/n; a=i*2.39996; s=math.sqrt(max(0,1-z*z)); d=np.array([s*math.cos(a),z,s*math.sin(a)]); c=C+d*np.array([R,R*.7,R])*r.uniform(.45,.8); nn=d+r.normal(0,.3,3); nn/=np.linalg.norm(nn); u=np.cross(nn,[0,1,0] if abs(nn[1])<.9 else [1,0,0]); u/=np.linalg.norm(u); v=np.cross(nn,u); z_=size/2; V=[c-u*z_-v*z_,c+u*z_-v*z_,c+u*z_+v*z_,c-u*z_+v*z_]; g=[(q-C)/np.linalg.norm(q-C)*.8+np.array([0,.5,0]) for q in V]; p.add(V,[q/np.linalg.norm(q) for q in g],[(uv[0],uv[1]),(uv[2],uv[1]),(uv[2],uv[3]),(uv[0],uv[3])],[(0,1,2),(0,2,3)],[np.clip(.35+.55*(q[1]/R),.3,1) for q in V])
    return p.out()
P={'palma1':[palma(8.6,1.0,16,6,3,1),palma(8.6,1.0,9,2,0,1,4,2)],'palma2':[palma(6.4,-.5,15,6,4,2),palma(6.4,-.5,9,2,0,2,4,2)],'palma3':[palma(11.0,1.6,17,6,2,3),palma(11.0,1.6,9,2,0,3,4,2)],
 'arbol1':[arbol(7.6,2.7,58,2.1,CA,4),arbol(7.6,2.7,15,3.6,CA,4,0,4)],'arbol2':[arbol(9.6,3.9,78,2.6,CB,5,6,7,.55,.70),arbol(9.6,3.9,18,4.8,CB,5,0,4,.55,.70)],'florido':[arbol(6.6,2.5,54,1.9,CD,6,5,7,.7,.66),arbol(6.6,2.5,14,3.3,CD,6,0,4,.7,.66)],
 'arbusto1':[arbusto(.75,13,CC,7,.95),arbusto(.75,5,CC,7,1.3)],'arbusto2':[arbusto(.6,11,CD,8,.8),arbusto(.6,4,CD,8,1.1)],'pasto':[mata(.75,3,TU,9,.42),mata(.75,2,TU,9,.42)]}
meta=[]
for n,l in P.items():
    b=[]
    for k,(V,Nn,Uv,T,a) in enumerate(l): V.astype(np.float32).tofile(f'{OUT}raw/{n}.{k}.p');Nn.astype(np.float32).tofile(f'{OUT}raw/{n}.{k}.n');Uv.astype(np.float32).tofile(f'{OUT}raw/{n}.{k}.u');T.astype(np.uint32).tofile(f'{OUT}raw/{n}.{k}.t');a.astype(np.float32).tofile(f'{OUT}raw/{n}.{k}.a'); b.append(len(T))
    V=l[0][0]; meta.append(dict(name=n,lods=len(l),h=float(V[:,1].max()))); print(n,b)
json.dump(meta,open(OUT+'raw/meta.json','w'))
im=Image.open(OUT+'follaje.png')
for d,s in(('alta',1024),('baja',512)): im.resize((s,s),Image.LANCZOS).save(f'../tex/{d}/follaje.webp',quality=88,method=5,exact=True)
