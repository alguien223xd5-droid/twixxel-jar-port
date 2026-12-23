import sys, json; from carlib import *
OUT='./temporal/cars'; os.makedirs(OUT,exist_ok=True)
SW={}  # swatches: name -> (uv centre)
SWN=['paint','plastic','interior','seat','chrome','rubber','mirror','red','amber','under','white','rim','rimdark','disc','blackgloss','bed','blue','beige','brake','tyreside']
def rbox(c,s,r=.02,k=1,rot=None):
    """rounded box centre c, full size s"""
    h=np.array(s,float)/2; r=min(r,h.min()*.98); V=[];T=[]; n=0; g=np.r_[-1,np.linspace(-1,1,2*k+2)[1:-1]*0,1] if False else None
    # each face grid with corner rings
    pts=lambda H:np.r_[-H-0.0,np.array([-H+r,H-r]),H] 
    for ax in range(3):
        for sg in(-1,1):
            a,b=(ax+1)%3,(ax+2)%3; ua=[-h[a]]+[-h[a]+r*(1-math.cos(math.pi/4*i/k)/1) for i in range(k,0,-1)][:0]+[-h[a]+r,h[a]-r,h[a]]; ub=[-h[b],-h[b]+r,h[b]-r,h[b]]
            P=np.zeros((4,4,3)); 
            for i,x in enumerate(ua):
                for j,y in enumerate(ub): P[i,j,a]=x;P[i,j,b]=y;P[i,j,ax]=sg*h[ax]
            q=np.clip(P,-(h-r),h-r); d=P-q; l=np.linalg.norm(d,axis=-1,keepdims=True); P=q+d/np.maximum(l,1e-9)*r; t=grid(4,4,flip=sg<0); V.append(P.reshape(-1,3)); T.append(t+n); n+=16
    V=np.concatenate(V)
    if rot is not None: V=V@np.asarray(rot).T
    return V+np.array(c),np.concatenate(T)
def Rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def ell(c,s,n=10,m=7,p=2.6,rot=None):
    V=[]; 
    for i in range(m+1):
        a=-math.pi/2+math.pi*i/m
        for j in range(n+1):
            b=2*math.pi*j/n; f=lambda x:np.sign(x)*abs(x)**(2/p); V.append((s[0]/2*f(math.cos(a))*f(math.sin(b)),s[1]/2*f(math.sin(a)),s[2]/2*f(math.cos(a))*f(math.cos(b))))
    V=np.array(V); 
    if rot is not None: V=V@np.asarray(rot).T
    return V+np.array(c),grid(m+1,n+1,flip=False)[:, ::-1][:, [0,1,2]]
def tube(p0,p1,r,n=8,cap=True,r1=None):
    p0,p1=np.array(p0,float),np.array(p1,float); d=p1-p0; L=np.linalg.norm(d); d/=L; a=np.array([0,1.,0]) if abs(d[1])<.9 else np.array([1.,0,0]); u=np.cross(d,a);u/=np.linalg.norm(u);v=np.cross(d,u); V=[]; r1=r if r1 is None else r1
    for q,rr in((p0,r),(p1,r1)):
        for j in range(n+1): b=2*math.pi*j/n; V.append(q+(u*math.cos(b)+v*math.sin(b))*rr)
    T=grid(2,n+1).tolist(); 
    if cap:
        b0=len(V); V.append(p1); [T.append((n+1+j,b0,n+1+j+1)) for j in range(n)]; b1=len(V); V.append(p0); [T.append((j+1,b1,j)) for j in range(n)]
    V=np.array(V);T=np.array(T,int); c=V.mean(0); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); out=((V[T].mean(1)-c)*f).sum()
    return V,(T if out>0 else T[:,::-1])
class Car:
    def __init__(s,p): s.p=p; s.setup()
    def setup(s):
        p=s.p; s.zf=p['L']/2; s.zr=-p['L']/2; W=p['W']/2; s.W=W; wk=[(z,W*k) for z,k in p.get('wkeys',[(-9,.93),(s.zr,.955),(s.zr+.55,.985),(0,1.),(s.zf-.75,.985),(s.zf,.93),(9,.92)])]; s.plan=Plan(s.zf,s.zr,curve(wk),p.get('bowF',.20),p.get('bowR',.10),p.get('rF',.34),p.get('rR',.26),p.get('pw',2.2)); s.S=s.plan.L
        s.ye=curve(p['edge']); s.df=curve(p['df']);s.ds=curve(p['ds']);s.dr=curve(p['dr']); s.sill=curve(p['sill']); s.R=p['R']; s.Ra=p.get('Ra',p['R']+.05); s.zw=(p['zwf'],p['zwr']); s.yw=p['R']; s.er=curve(p.get('er',[(-9,.05),(9,.05)]))
        s.crown=curve(p.get('crown',[(-9,.05),(-1,.05),(1,.075),(9,.07)]))
        G=p['gh']; wb=curve(G['wb']);wt=curve(G['wt']); s.gb=Plan(G['zbf'],G['zbr'],wb,G.get('bbf',.24),G.get('bbr',.16),G.get('rb',.10),G.get('rbr',.12)); s.gt=Plan(G['ztf'],G['ztr'],wt,G.get('btf',.10),G.get('btr',.08),G.get('rt',.08),G.get('rtr',.09)); s.yt=curve(G['yt']); s.bul=G.get('bulge',.028); s.rcr=curve(G.get('rcrown',[(-9,.045),(9,.045)])); s.rr=G.get('rr',.055)
        TR=1.5; b0,t0=float(s.gb.t2s(TR)),float(s.gt.t2s(TR))
        def gU(t,h=.5):
            t=np.asarray(t,float); h=np.clip(np.asarray(h,float),0,1); f=lambda q:(s.gb.t2s(q)-b0)*(1-h)+(s.gt.t2s(q)-t0)*h
            q=np.where(t<0,-t,np.where(t>3,6-t,t)); v=f(q); c=np.where(t<0,f(np.zeros_like(t)),f(np.zeros_like(t)+3)); return np.where((t<0)|(t>3),2*c-v,v)-s.gu0
        s.gu0=0.; s.gu0=min(float(gU(0.,0.)),float(gU(0.,1.)))-.02; s.gmid=gU; s.GS=max(float(gU(3.,0.)),float(gU(3.,1.)))+.02
        # atlas zones
        bh,gh,th=p.get('zones',(372,232,316)); s.zb=(8,bh-6,min(2030/s.S,(bh-14)/(p.get('ymax',1.16)-.08))) ; s.y0=.08; s.zg=(8,bh+gh-16,2030/max(s.GS,s.S*.66),(gh-44)); s.zt=(8,bh+gh+4,min(2030/p['L'],th/(W+.03))); s.zmy=bh+gh+th
        s.bh,s.gh,s.th=bh,gh,th
        n=len(SWN); s.sw={k:(((i%32)*30+15)/TW,(TH-16)/TH) for i,k in enumerate(SWN)}
    def wts(s,S): n=s.plan.nrm(S); wf=sm(.45,.92,n[...,1]); wr=sm(.45,.92,-n[...,1]); return wf,wr,1-wf-wr
    def off(s,S,y,z): 
        wf,wr,ws=s.wts(S); d=wf*s.df(y)+wr*s.dr(y)+ws*s.ds(y); 
        # flared arches
        for zw in s.zw: r=np.hypot(z-zw,y-s.yw); d=d-ws*s.p.get('flare',.018)*np.exp(-((r-s.Ra-.005)/.055)**2)*(r>s.Ra-.02)
        c=s.p.get('crease'); 
        if c is not None: yc=c[0]+c[1]*z; d=d-ws*c[2]*(np.exp(-np.abs(y-yc)/.045))
        c=s.p.get('crease2')
        if c is not None: yc=c[0]+c[1]*z; d=d+ws*c[2]*(np.exp(-((y-yc)/.05)**2))
        return d
    def bodyP(s,S,y): c=s.plan.at(S); n=s.plan.nrm(S); d=s.off(S,y,c[...,1]); return np.stack([np.maximum(c[...,0]-n[...,0]*d,0),y,c[...,1]-n[...,1]*d],-1)
    def ylow(s,S):
        z=s.plan.at(S)[...,1]; y=s.sill(z); 
        for zw in s.zw:
            t=(z-zw)/s.Ra; a=np.where(np.abs(t)<1,s.yw+s.Ra*np.sqrt(np.clip(1-t*t,0,1)),0); y=np.maximum(y,np.where(np.abs(z-zw)<s.Ra*.99999,a,0))
        return y
    def topedge(s,S):
        z=s.plan.at(S)[...,1]; ye=s.ye(z); r=s.er(z); return ye,r
    def edgept(s,S,ph):
        ye,r=s.topedge(S); y1=ye-r; P=s.bodyP(S,y1); n=s.plan.nrm(S); q=np.radians(ph); d=r*(1-np.cos(q))*s.p.get('ek',1.5); P=P.copy(); P[...,0]=np.maximum(P[...,0]-n[...,0]*d,0); P[...,2]-=n[...,1]*d; P[...,1]=y1+r*np.sin(q); return P
    def capy(s,x,z):
        # height of hood/boot surface at x,z
        S=s.plan.s_of_z(np.clip(z,s.zr+.12,s.zf-.24)); E=s.edgept(S,78.); xe=np.maximum(E[...,0],.05); t=np.clip(1-np.abs(x)/xe,0,1); return E[...,1]+s.crown(z)*s.cf(xe)*(1-(1-t)**2)
    def cf(s,xe): return sm(0,.80,np.asarray(xe)/s.W)
    def columns(s,q=1.0):
        p=s.plan; zf=s.zw[0]; zr=s.zw[1]; Ra=s.Ra; so=p.s_of_z; a=so(zf+Ra); b=so(zf-Ra); c=so(zr+Ra); d=so(zr-Ra); e=1e-4; n=lambda L,h:max(2,int(round(L/h*q)))
        c1=np.r_[np.linspace(0,p.cA*.55,n(p.cA*.55,.10)),np.linspace(p.cA*.55,p.cA*1.25,n(p.cA*.7,.065))[1:],np.linspace(p.cA*1.25,a-e,n(a-p.cA*1.25,.12)+1)[1:]] if a>p.cA*1.3 else np.linspace(0,a-e,n(a,.075))
        ph=np.linspace(0,math.pi,n(math.pi*Ra,.085)); ar=lambda zw: so(zw+Ra*np.cos(ph)*.9999)
        c2=np.linspace(b+e,c-e,n(c-b,.15)); m0=max(p.cC-.18*(p.L-p.cC),d+.02); c3=np.r_[np.linspace(d+e,m0,n(m0-d,.12)+1),np.linspace(m0,p.cC+.6*(p.L-p.cC)*.5,n(.4,.065))[1:],np.linspace(p.cC+.6*(p.L-p.cC)*.5,p.L,n(.6,.10))[1:]]
        G=s.gb; ca=G.q[np.searchsorted(G.s,G.cA),1]; cb=G.q[np.searchsorted(G.s,G.cC),1]; ex=[so(z) for z in np.r_[np.linspace(G.q[0,1],ca,max(3,int(7*q))),np.linspace(cb,G.q[-1,1],max(3,int(6*q)))] if zr-Ra>z or zf+Ra<z or (zr+Ra<z<zf-Ra)]; al=np.unique(np.round(np.r_[c1,ar(zf),c2,ar(zr),c3,[e for e in ex if 0<e<p.L]],5)); k=np.r_[True,np.diff(al)>.006]|np.isin(al,np.round(np.r_[a-e,b+e,c-e,d+e,ar(zf)[[0,-1]],ar(zr)[[0,-1]]],5)); return al[k]
    # ---- atlas uv
    def uvb(s,S,y): x0,yb,k=s.zb; return np.stack([(x0+np.asarray(S)*k)/TW,(yb-(np.asarray(y)-s.y0)*k)/TH],-1)
    def uvg(s,t,h): x0,yb,k,kh=s.zg; return np.stack([(x0+s.gmid(t,h)*k)/TW,(yb-np.asarray(h)*kh)/TH],-1)
    def uvt(s,x,z): x0,y0,k=s.zt; return np.stack([(x0+(s.zf-np.asarray(z))*k)/TW,(y0+np.abs(x)*k)/TH],-1)
    def ghP(s,t,h,lift=0):
        t=np.asarray(t,float);h=np.asarray(h,float); sb=s.gb.t2s(t);st=s.gt.t2s(t); a=s.gb.at(sb);b=s.gt.at(st); yb=s.capy(a[...,0],a[...,1])-.012; 
        if 'yb' in s.p['gh']: yb=curve(s.p['gh']['yb'])(a[...,1])
        yt=s.yt(b[...,1]); hh=np.clip(h,0,1)[...,None]; xz=a*(1-hh)+b*hh; n=s.gb.nrm(sb)*(1-hh)+s.gt.nrm(st)*hh; bu=(s.bul*4*np.clip(h,0,1)*(1-np.clip(h,0,1)))[...,None]; xz=xz+n*(bu+lift); xz[...,0]=np.maximum(xz[...,0],0); y=yb*(1-hh[...,0])+yt*hh[...,0]
        return np.stack([xz[...,0],y,xz[...,1]],-1),n
    def tcol(s,q=1.0):
        n=lambda k:max(2,int(round(k*q))); return np.unique(np.round(np.r_[np.linspace(0,.80,n(7)),np.linspace(.80,1.12,n(6)),np.linspace(1.12,1.86,n(8)),np.linspace(1.86,2.16,n(6)),np.linspace(2.16,3,n(6))],5))
    def build(s,q=1.0):
        p=s.p; M=Mesh(); GL=Mesh(); IN=Mesh(); sw=s.sw
        both=lambda m,V,T,UV,**k:(m.add(V,T,UV,**k),m.add(mirror(V),np.asarray(T)[:,::-1],UV,**k))
        S=s.columns(q); nr=max(6,int(round(11*q))); f=np.linspace(0,1,nr); f=f**.95; yl=s.ylow(S); ye,r=s.topedge(S); y=yl[:,None]+(ye-r-yl)[:,None]*f[None]; P=s.bodyP(np.repeat(S[:,None],nr,1),y); arc=[26,52,78] if q>.8 else [45,78]; A=np.stack([s.edgept(S,a) for a in arc],1); P=np.concatenate([P,A],1); 
        Y=np.concatenate([y,np.stack([ye-r+(a/78.)*r*.9 for a in arc],1)],1); UV=s.uvb(np.repeat(S[:,None],P.shape[1],1),Y); nc=P.shape[1]
        T=grid(len(S),nc); both(M,P.reshape(-1,3),T,UV.reshape(-1,2)); s.bodygrid=(S,P)
        # caps (hood, boot): stop just inside the glass base
        E=P[:,-1]; nt=max(3,int(round(6*q))); g=s.gb; xg=np.interp(-E[:,2],-g.q[:,1],g.q[:,0],left=0,right=0); xe=np.maximum(E[:,0],1e-6); xi=np.clip(xg-.035,0,xe*.98); te=1-xi/xe; t=np.linspace(0,1,nt)[None]*te[:,None]; x=E[:,0:1]*(1-t); z=np.repeat(E[:,2:3],nt,1); yc=E[:,1:2]+s.crown(E[:,2:3])*s.cf(E[:,0:1])*(1-(1-t)**2); C=np.stack([x,yc,z],-1); T=grid(len(S),nt); cen=C.reshape(-1,3)[T].mean(1); keep=np.ones(len(T),bool)
        if 'bed' in p: b=p['bed']; keep&=~((cen[:,2]<b[0]+.02)&(cen[:,2]>b[1])&(cen[:,0]<b[2]))
        T=T[keep]; both(M,C.reshape(-1,3),T,s.uvt(C[...,0],C[...,2]).reshape(-1,2))
        # greenhouse
        t=s.tcol(q); hs=np.r_[0,.12,.3,.5,.7,.88,1.] if q>.8 else np.r_[0,.35,.7,1.]; tt,hh=np.meshgrid(t,hs,indexing='ij'); P,nn=s.ghP(tt,hh); arc=[26,52,80] if q>.8 else [45,80]
        top=[];
        for a in arc: a_=math.radians(a); X=P[:,-1].copy(); d=s.rr*(1-math.cos(a_))*1.5; X[:,0]=np.maximum(X[:,0]-nn[:,-1,0]*d,0); X[:,2]-=nn[:,-1,1]*d; X[:,1]+=s.rr*math.sin(a_); top.append(X)
        A=np.stack(top,1); PG=np.concatenate([P,A],1); H=np.concatenate([hh,np.repeat(np.array([[1+.035*(i+1) for i in range(len(arc))]]),len(t),0)],1); TT=np.repeat(t[:,None],PG.shape[1],1); UV=s.uvg(TT,H); T=grid(len(t),PG.shape[1]); both(M,PG.reshape(-1,3),T,UV.reshape(-1,2),g=1); s.ghgrid=(t,PG)
        T2=grid(len(t),len(hs)); gP=P; both(GL,gP.reshape(-1,3),T2,s.uvg(tt,hh).reshape(-1,2))
        E=PG[:,-1]; nt=max(3,int(round(6*q))); u=np.linspace(0,1,nt); x=E[:,0:1]*(1-u[None]); z=np.repeat(E[:,2:3],nt,1); xm=E[:,0].max(); cr=s.rcr(E[:,2:3])*sm(0,.92,E[:,0:1]/xm); yc=E[:,1:2]+cr*(1-(1-u[None])**2); C=np.stack([x,yc,z],-1); both(M,C.reshape(-1,3),grid(len(t),nt),s.uvt(C[...,0],C[...,2]).reshape(-1,2)); s.roofy=lambda z:np.interp(z,E[::-1,2],(E[:,1]+cr[:,0])[::-1])
        # arch liners + sill return
        for zw in s.zw:
            ph=np.linspace(-.35,math.pi+.35,max(8,int(16*q))); yy=np.maximum(s.yw+s.Ra*np.sin(ph),.14); zz=zw+s.Ra*np.cos(ph)*np.where((ph<0)|(ph>math.pi),1,1); zz=np.where(ph<0,zw+s.Ra,np.where(ph>math.pi,zw-s.Ra,zz)); So=s.plan.s_of_z(zz); Po=s.bodyP(So,yy); L=[]
            for dx,dr in((0,0),(.022,.0),(.03,-.035),(.34,-.035)):
                Q=Po.copy(); Q[:,0]-=dx; 
                if dr: Q[:,1]=np.where((ph>0)&(ph<math.pi),s.yw+(s.Ra-dr)*np.sin(ph),yy); Q[:,2]=np.where((ph>0)&(ph<math.pi),zw+(s.Ra-dr)*np.cos(ph),zz)
                L.append(Q)
            L=np.stack(L,1); g=grid(len(ph),4); q0=L.reshape(-1,3); fn=np.cross(q0[g[:,1]]-q0[g[:,0]],q0[g[:,2]]-q0[g[:,0]]); cc=q0[g].mean(1)-np.array([0,s.yw,zw]); cc[:,0]=0; g=g if (fn*cc).sum()<0 else g[:,::-1]; uv=np.broadcast_to(np.array(sw['plastic']),(len(ph)*4,2)); both(M,q0,g,uv)
            # inner wall
            Q=L[:,3]; c=np.array([[Q[:,0].mean(),s.yw,zw]]); V=np.concatenate([Q,c]); n=len(Q); T=np.array([(i+1,i,n) for i in range(n-1)]); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])[:,0].sum(); T=T if fn>0 else T[:,::-1]; both(M,V,T,sw['under'])
        # underbody
        zz=np.linspace(s.zf-.10,s.zr+.08,14); So=s.plan.s_of_z(np.clip(zz,s.zr+.2,s.zf-.3)); xx=np.interp(-zz,-s.plan.q[:,1],s.plan.q[:,0])-.05; 
        for zw in s.zw: xx=np.where(np.abs(zz-zw)<s.Ra+.12,np.minimum(xx,s.W-.36),xx)
        yy=s.sill(zz)+.02; V=np.concatenate([np.stack([xx,yy,zz],1),np.stack([0*xx,yy,zz],1)]); n=len(zz); T=[]; [T.extend([(i,i+1,n+i+1),(i,n+i+1,n+i)]) for i in range(n-1)]; T=np.array(T); T=T if np.cross(V[T[0][1]]-V[T[0][0]],V[T[0][2]]-V[T[0][0]])[1]<0 else T[:,::-1]; both(M,V,T,sw['under'])
        # sill return
        V=P0=s.bodyP(S,yl); Q=V.copy(); n=s.plan.nrm(S); Q[:,0]=np.maximum(Q[:,0]-n[:,0]*.09,0); Q[:,2]-=n[:,1]*.09; Q[:,1]=np.maximum(Q[:,1]-.0,0)+.012; ok=(yl<=s.sill(s.plan.at(S)[:,1])+.004); G=np.stack([Q,V],1).reshape(-1,3); T=grid(len(S),2); fn=np.cross(G[T[:,1]]-G[T[:,0]],G[T[:,2]]-G[T[:,0]])[:,1].sum(); T=T if fn<0 else T[:,::-1]; T=T[ok[T//2].all(1)]; both(M,G,T,sw['plastic'])
        s.details(M,GL,IN,both,q); return M,GL,IN
    def patch(s,M,S0,S1,y0,y1,uv,side=1,lift=.004,n=10,m=4,rev=False,g=0):
        a=np.linspace(S0,S1,n);b=np.linspace(y0,y1,m);A,B=np.meshgrid(a,b,indexing='ij'); P=s.bodyP(A,B); N=s.plan.nrm(A); P[...,0]+=N[...,0]*lift;P[...,2]+=N[...,1]*lift; u0,v0,u1,v1=uv; fu=(A-S0)/(S1-S0); fu=1-fu if side<0 else fu; U=np.stack([u0+(u1-u0)*fu,v1+(v0-v1)*(B-y0)/(y1-y0)],-1); T=grid(n,m)
        if side<0: P=mirror(P);T=T[:,::-1]
        M.add(P.reshape(-1,3),T,U.reshape(-1,2),g=g)
    def details(s,M,GL,IN,both,q):
        p=s.p; sw=s.sw; b2=lambda V,T,u,m=M:both(m,V,T,sw[u]); one=lambda V,T,u,m=M:m.add(V,T,sw[u])
        mz=p.get('mirz',None)
        if mz is not None:
            my=float(s.ye(mz))+p.get('miry',.075); mx=float(s.bodyP(s.plan.s_of_z(mz),my-.1)[0]); w=p.get('mirw',.20); V,T=ell((mx+w*.46,my,mz),(w,p.get('mirh',.135),.115),12,8,3.2); b2(V,T,'paint'); V,T=rbox((mx+w*.46,my,mz-.050),(w*.80,p.get('mirh',.135)*.74,.02),.006); b2(V,T,'mirror'); V,T=rbox((mx+.0,my-.045,mz+.01),(.12,.03,.05),.012); b2(V,T,'plastic')
        for hz,hy in p.get('handles',[]):
            P=s.bodyP(s.plan.s_of_z(hz),hy); V,T=rbox((P[0]+.006,hy,hz),(.026,.020,.17),.008); b2(V,T,p.get('hcol','paint'))
        for ex in p.get('exhaust',[]): V,T=tube((ex[0],ex[1],s.zr+.16),(ex[0],ex[1],s.zr+ex[2]),.036,12); b2(V,T,'chrome')
        # wipers
        if p.get('wipers',True):
            for x0,x1 in((-.10,.52),(-.66,-.02)):
                a,b=s.gb,s.gt; pt=[]
                for x,h in((x0,.05),(x1,.12)):
                    sb=np.interp(abs(x),s.gb.q[:200,0],s.gb.s[:200]); t=float(np.interp(sb,[0,s.gb.cA],[0,1])); P,n=s.ghP(np.array(t),np.array(h),.016); P=P.copy(); P[0]*=np.sign(x) if x else 1; pt.append(P)
                V,T=tube(pt[0],pt[1],.010,5); one(V,T,'plastic')
        # number plates
        pl=s.plate; 
        for zz,yy,sg in((s.zf,p.get('platef',.42),1),(s.zr,p.get('plater',.62),-1)):
            if yy is None: continue
            So=0. if sg>0 else s.plan.L; d=float((s.df if sg>0 else s.dr)(yy)); z=zz-sg*d+sg*.012; V,T=rbox((0,yy,z),(.44 if not p.get('plw') else p['plw'],.13,.012),.004); one(V,T,'plastic'); w=.21;h=.055; V=np.array([(-w,yy-h,z+sg*.0075),(w,yy-h,z+sg*.0075),(w,yy+h,z+sg*.0075),(-w,yy+h,z+sg*.0075)]); u0,v0,u1,v1=pl; U=np.array([(u0,v1),(u1,v1),(u1,v0),(u0,v0)]) if sg>0 else np.array([(u1,v1),(u0,v1),(u0,v0),(u1,v0)]); M.add(V,[(0,1,2),(0,2,3)] if sg>0 else [(0,2,1),(0,3,2)],U)
        s.interior(IN,both)
        if 'extra' in p: p['extra'](s,M,GL,IN,both,one,b2,q)
    def interior(s,IN,both):
        p=s.p;sw=s.sw;G=p['gh']; i=p.get('int',{}); yb=float(s.ye(0.)); fl=i.get('floor',.30); zc=G['zbf']-.30; W=s.W-.12; b2=lambda V,T,u:both(IN,V,T,sw[u]); one=lambda V,T,u:IN.add(V,T,sw[u]); zs=i.get('zseat',zc-.98); sh=i.get('sh',.0); xs=.37
        # dash
        prof=np.array([(yb-.02,zc+.34),(yb+.005,zc+.10),(yb-.01,zc-.12),(yb-.09,zc-.20),(yb-.26,zc-.16),(yb-.45,zc-.05)]); xx=np.array([-W,-W*.5,0,W*.5,W]); V=np.array([(x,a,b+.05*(1-(x/W)**2)) for x in xx for a,b in prof]); T=grid(5,6); one(V,T[:,::-1] if np.cross(V[T[0][1]]-V[T[0][0]],V[T[0][2]]-V[T[0][0]])[1]<0 else T,'interior')
        # steering wheel (driver on +x)
        c=np.array([xs,yb-.10,zc-.30]); n=20; R=.185; rt=.016; V=[]; tl=Rx(math.radians(-24+90)); 
        for a in range(n+1):
            for b in range(6): A=2*math.pi*a/n;B=2*math.pi*b/5; V.append(((R+rt*math.cos(B))*math.cos(A),rt*math.sin(B),(R+rt*math.cos(B))*math.sin(A)))
        V=np.array(V)@tl.T+c; one(V,grid(n+1,6)[:,::-1],'plastic'); V,T=rbox((0,0,0),(.33,.03,.05),.01,rot=tl); one(V+c,T,'plastic'); V,T=rbox((0,0,.07),(.05,.03,.14),.01,rot=tl); one(V+c,T,'plastic'); V,T=tube(c,c+np.array([0,-.10,.26]),.025,6); one(V,T,'plastic')
        # seats
        def seat(x,z,w=.50,col='seat'):
            V,T=rbox((x,fl+.20+sh,z+.04),(w,.20,.52),.06,rot=None); one(V,T,col); r=Rx(math.radians(-16)); V,T=rbox((0,.32,0),(w*.96,.62,.15),.06,rot=r); one(V+np.array([x,fl+.24+sh,z-.22]),T,col); V,T=rbox((0,.72,0),(.25,.17,.10),.045,rot=r); one(V+np.array([x,fl+.24+sh,z-.22]),T,col)
        seat(xs,zs);seat(-xs,zs)
        for rz in i.get('rows',[zs-.92]): seat(.0,rz,1.24)
        # floor, side panels
        z0=zc+.3;z1=i.get('zend',G['zbr']+.18); V=np.array([(-W,fl,z0),(W,fl,z0),(W,fl,z1),(-W,fl,z1)]); one(V,[(0,1,2),(0,2,3)],'interior'); zz=np.linspace(z0,z1,6); V=np.array([(W+.02,y,z) for z in zz for y in(fl,yb-.03)]); b2(V,grid(6,2),'interior'); V=np.array([(-W,fl,z1),(W,fl,z1),(W,yb-.02,z1),(-W,yb-.02,z1)]); one(V,[(0,1,2),(0,2,3)],'interior')
        if i.get('shelf',True): V=np.array([(-W,yb+.0,z1),(W,yb+.0,z1),(W,yb+.03,G['zbr']+.02),(-W,yb+.03,G['zbr']+.02)]); one(V,[(0,1,2),(0,2,3)],'interior')
def wheel(s,style=0,q=1.0):
    """wheel around x axis, outer face toward +x"""
    M=Mesh();sw=s.sw;R=s.R;w=s.p.get('tw',.225);rr=R-s.p.get('side',.105); n=max(12,int(34*q)); 
    prof=[(rr-.004,w*.40),(rr+.012,w*.47),(rr+(R-rr)*.45,w*.505),(R-.022,w*.47),(R-.006,w*.41),(R,w*.30),(R,0),(R,-w*.30),(R-.006,-w*.41),(R-.022,-w*.47),(rr+(R-rr)*.45,-w*.505),(rr-.004,-w*.42)] if q>.6 else [(rr,w*.44),(rr+(R-rr)*.5,w*.5),(R-.01,w*.42),(R,0),(R-.01,-w*.42),(rr,-w*.44)]
    V=[];U=[]; x0,y0,x1,y1=s.tyreuv; m=len(prof); L=np.r_[0,np.cumsum([math.hypot(prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1]) for i in range(m-1)])];L/=L[-1]
    for a in range(n+1):
        A=2*math.pi*a/n
        for (r,x),l in zip(prof,L): V.append((x,r*math.cos(A),r*math.sin(A))); U.append((x0+(x1-x0)*(a/n*4%1 if a%(max(n//4,1)) else (0 if a==0 else (a/n*4)%1)),y0+(y1-y0)*l))
    # use repeated u without wrap artefacts: mirror every quarter
    U=np.array(U).reshape(n+1,m,2); k=np.arange(n+1)/n*8; tri=np.abs((k%2)-1); U[...,0]=x0+(x1-x0)*tri[:,None]; M.add(np.array(V),grid(n+1,m),U.reshape(-1,2))
    if q<=.6:
        # flat painted disc
        fu=s.rimuv; V=[(w*.36,0,0)];U=[(fu[0],fu[1])]
        for a in range(n+1): A=2*math.pi*a/n; V.append((w*.42,rr*math.cos(A),rr*math.sin(A))); U.append((fu[0]+fu[2]*math.sin(A),fu[1]-fu[2]*TW/TH*math.cos(A)))
        M.add(np.array(V),[(0,i+1,i+2) for i in range(n)],U); return M
    # barrel
    bp=[(rr+.002,w*.44),(rr-.012,w*.43),(rr-.022,w*.36),(rr-.035,w*.10),(rr-.03,-w*.40)]; V=np.array([(x,r*math.cos(2*math.pi*a/n),r*math.sin(2*math.pi*a/n)) for a in range(n+1) for r,x in bp]); T=grid(n+1,5); M.add(V,T[:,::-1],sw['rim'])
    # disc + caliper + back
    dn=22; V=[(w*.02,0,0)]+[(w*.02,(rr*.70)*math.cos(2*math.pi*a/dn),(rr*.70)*math.sin(2*math.pi*a/dn)) for a in range(dn+1)]; M.add(np.array(V),[(0,i+1,i+2) for i in range(dn)],sw['disc'])
    V=[(-w*.10,0,0)]+[(-w*.10,(rr-.03)*math.cos(2*math.pi*a/dn),(rr-.03)*math.sin(2*math.pi*a/dn)) for a in range(dn+1)]; M.add(np.array(V),[(0,i+1,i+2) for i in range(dn)],sw['under'])
    V,T=rbox((w*.05,0,rr*.55),(.05,rr*.62,.075),.015); M.add(V,T,sw['brake'])
    # spokes
    N,split,wid0,wid1,cone=[(5,1,.052,.070,.030),(10,0,.030,.022,.018),(5,0,.085,.055,.022),(6,1,.050,.052,.026),(8,0,.05,.075,.0)][style]; hub=.055+.0*N; face=w*.36
    def spoke(A,w0,w1,ro=rr-.012):
        rs=np.array([hub*.55,hub+.02,(hub+ro)*.5,ro]); V=[]
        for i,r in enumerate(rs):
            f=i/3; ww=(w0*(1-f)+w1*f)/2; xf=face-cone*math.sin(f*math.pi*.5+.0)*0-cone*(1-f)**1.5+.006; d=.028
            for (o,x) in((-ww,xf-d),(-ww*.86,xf-.004),(-ww*.45,xf),(ww*.45,xf),(ww*.86,xf-.004),(ww,xf-d)): V.append((x,r*math.cos(A)-o*math.sin(A),r*math.sin(A)+o*math.cos(A)))
        V=np.array(V); T=grid(4,6); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T=T if f[:,0].sum()>0 else T[:,::-1]; M.add(V,T,sw['rim'])
    for i in range(N):
        A=2*math.pi*i/N
        if split: spoke(A-.13,wid0*.6,wid1*.42);spoke(A+.13,wid0*.6,wid1*.42)
        else: spoke(A,wid0,wid1)
    V,T=tube((face-.045,0,0),(face-cone*.6+.012,0,0),hub,16,r1=hub*.88); M.add(V,T,sw['rim'],weld=False); V,T=tube((face-cone*.6,0,0),(face-cone*.6+.018,0,0),.026,12); M.add(V,T,sw['plastic'],weld=False)
    return M
