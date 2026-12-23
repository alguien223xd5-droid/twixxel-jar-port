# Builds the game's people: body shape, fitted clothes, painted textures, bone weights.
import sys, os, json, math
sys.path.insert(0,'./fuentes/mh'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from mhlib import *; from ray import *
from PIL import Image
OUT='./temporal/people'; os.makedirs(OUT,exist_ok=True)
BV,BT,BF,BU,BG=base()
RIG=json.load(open(ROOT+'mpfb/src/mpfb/data/rigs/standard/rig.cmu_mb.json')); WJ=json.load(open(ROOT+'mpfb/src/mpfb/data/rigs/standard/weights.cmu_mb.json'))['weights']
DW=json.load(open(ROOT+'mpfb/src/mpfb/data/rigs/standard/weights.default.json'))['weights']
VG=json.load(open(ROOT+'mpfb/src/mpfb/data/mesh_metadata/basemesh_vertex_groups.json'))
def grp(n):
    o=[]
    for a in VG[n]: o+=list(range(a[0],a[1]+1)) if isinstance(a,(list,tuple)) else [a]
    return o
BONES=['Hips','LowerBack','Spine','Spine1','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','LeftFingers','RightShoulder','RightArm','RightForeArm','RightHand','RightFingers','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase']
PAR=[-1,0,1,2,3,4,3,6,7,8,9,3,11,12,13,14,0,16,17,18,0,20,21,22]
MAP={'LHipJoint':'Hips','RHipJoint':'Hips','Neck1':'Neck','LeftFingerBase':'LeftHand','LThumb':'LeftHand','LeftHandFinger1':'LeftFingers','RightFingerBase':'RightHand','RThumb':'RightHand','RightHandFinger1':'RightFingers'}
W0=np.zeros((len(BV),len(BONES)))
for b,l in WJ.items():
    k=BONES.index(MAP.get(b,b))
    for i,w in l: W0[int(i),k]+=w
s=W0.sum(1,keepdims=True); W0=np.where(s>0,W0/np.maximum(s,1e-9),0); W0[W0.sum(1)==0,5]=1
def cube(V,n): return V[grp(n)].mean(0)
def feat(n):
    d=np.zeros(len(BV))
    for l in open(ROOT+'feat/'+n+'.target'):
        a=l.split()
        if len(a)==4 and a[0]!='#': d[int(a[0])]=np.linalg.norm([float(x) for x in a[1:]])
    return d/max(d.max(),1e-9)
def rot(ax,a):
    ax=ax/np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def relax_hands(V):
    V=V.copy()
    for S,s in (('L','l'),('R','r')):
        wr=cube(V,f'joint-{s}-hand'); 
        J={(f,k):cube(V,f'joint-{s}-finger-{f}-{k}') for f in range(1,6) for k in range(1,5)}
        pn=np.cross(J[2,1]-wr,J[5,1]-wr); pn/=np.linalg.norm(pn)
        for f in range(1,6):
            ang=[(.12,.22,.18),(.30,.42,.28),(.36,.48,.32),(.40,.52,.34),(.46,.55,.36)][f-1]
            chain=[J[f,k] for k in range(1,5)]; d=chain[3]-chain[0]; ax=np.cross(d,pn); 
            # sign: curl toward palm (palm is the side the thumb folds to)
            palm=pn if np.dot(cube(V,f'joint-{s}-finger-1-4')-J[2,1],pn)>0 else -pn
            ax=np.cross(d,palm); 
            Rg=np.eye(3); pos=chain[0].copy(); X=np.zeros_like(V); wsum=np.zeros(len(V))
            for k in range(3):
                Rg=rot(ax,ang[k])@Rg if k==0 else Rg@rot(np.linalg.inv(Rg)@ax if False else ax,ang[k])
                key=f'finger{f}-{k+1}.{S}'; w=np.zeros(len(V))
                for i,x in DW[key]: w[int(i)]=x
                X+=((V-chain[k])@Rg.T+pos)*w[:,None]; wsum+=w
                pos=pos+Rg@(chain[k+1]-chain[k])
            V=V*(1-wsum[:,None])+X
    return V
def comps(nv,faces):
    p=list(range(nv))
    def fd(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    for f in faces:
        for q in f[1:]:
            a,b=fd(f[0]),fd(q)
            if a!=b: p[a]=b
    return np.array([fd(i) for i in range(nv)])
def triq(F): 
    o=[]
    for f in F:
        for k in range(1,len(f)-1): o.append((f[0],f[k],f[k+1]))
    return np.array(o,int).reshape(-1,3)
rng=np.random.default_rng(3)
# value noise 3d
def noise3(p,seed=0):
    p=np.asarray(p,float); i=np.floor(p).astype(np.int64); f=p-i; f=f*f*(3-2*f)
    def h(a,b,c): 
        n=(a*374761393+b*668265263+c*2147483647+seed*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
    r=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1):
                r=r+h(i[...,0]+dx,i[...,1]+dy,i[...,2]+dz)*(f[...,0] if dx else 1-f[...,0])*(f[...,1] if dy else 1-f[...,1])*(f[...,2] if dz else 1-f[...,2])
    return r
def fbm(p,o=4,seed=0):
    r=0;a=.5
    for k in range(o): r=r+a*noise3(p,seed+k); p=p*2.03+17.1; a*=.5
    return r/(1-.5**o)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def srgb(h): return np.array([int(h[i:i+2],16)/255. for i in(1,3,5)])
def lin(c): c=np.asarray(c,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def enc(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
# ---------------------------------------------------------------- packing
def islands(F,U,nuv):
    c=comps(nuv,U); d={}
    for i,u in enumerate(U): d.setdefault(c[u[0]],[]).append(i)
    return list(d.values())
def pack(rects,W=1.0):
    # rects: list of (w,h); returns scale,positions,rot   (shelf packing, binary search on scale)
    idx=sorted(range(len(rects)),key=lambda i:-max(rects[i])); 
    def tryp(sc):
        # skyline
        sky=[(0.0,0.0,1.0)]; pos=[None]*len(rects); pad=.004
        for i in idx:
            best=None
            for r in(0,1):
                w,h=rects[i] if not r else rects[i][::-1]; w=w*sc+pad;h=h*sc+pad
                for a in range(len(sky)):
                    x=sky[a][0]
                    if x+w>1: continue
                    y=0;b=a;cx=x
                    while b<len(sky) and sky[b][0]<x+w-1e-9: y=max(y,sky[b][1]); b+=1
                    if y+h>1: continue
                    k=(y+h,x)
                    if best is None or k<best[0]: best=(k,x,y,w,h,r)
            if best is None: return None
            _,x,y,w,h,r=best; pos[i]=(x+pad/2,y+pad/2,r)
            ns=[]
            for (sx,sy,sw) in sky:
                e=sx+sw
                if e<=x or sx>=x+w: ns.append((sx,sy,sw)); continue
                if sx<x: ns.append((sx,sy,x-sx))
                if e>x+w: ns.append((x+w,sy,e-x-w))
            ns.append((x,y+h,w)); ns.sort(); sky=ns
        return pos
    lo,hi=0,3.0;res=None
    for _ in range(26):
        m=(lo+hi)/2;p=tryp(m)
        if p: lo=m;res=(m,p)
        else: hi=m
    return res
# ---------------------------------------------------------------- character
def build(spec):
    name=spec['name']; g=spec['g']; print('==',name)
    V=human(g,spec.get('race',(.5,.25,.25)),spec.get('muscle',.5),spec.get('weight',.5),spec.get('height',.5),spec.get('prop',.75),old=spec.get('old',0))
    for t,k in spec.get('face',{}).items():
        for l in open(ROOT+'feat/'+t+'.target'):
            a=l.split()
            if len(a)==4 and a[0]!='#': V[int(a[0])]+=np.array([float(x) for x in a[1:]])*k
    V=relax_hands(V)
    joints={b:cube(V,(RIG[b if b in RIG else 'LeftHandFinger1' if b.startswith('Left') else 'RightHandFinger1'])['head']['cube_name']) for b in BONES}
    joints['HeadTop']=cube(V,RIG['Head']['tail']['cube_name'])
    for s in('Left','Right'): joints[s+'ToeEnd']=cube(V,RIG[s+'ToeBase']['tail']['cube_name'])
    eyeL,eyeR=cube(V,'joint-l-eye'),cube(V,'joint-r-eye')
    parts=[] # each: V,F,UV,FU,W,part,scale
    dele=set()
    def add_cloth(path,kind,scale):
        mh=load_mhclo(path); C=fit(mh,V); o=load_obj(os.path.join(os.path.dirname(path),mh['obj'])); R=mh['ref'];i=R[:,:3].astype(int);w=R[:,3:6]
        WW=(W0[i]*w[:,:,None]).sum(1); WW=np.maximum(WW,0); WW/=WW.sum(1,keepdims=True); dele.update(mh['delete'])
        cc=comps(len(C),o[2]); r=np.unique(cc); r=sorted(r,key=lambda k:-C[cc==k][:,1].mean() if (cc==k).sum()>20 else 99); lab={k:i for i,k in enumerate(r)}
        if kind=='cloth': print('  pieces',[(i,int((cc==k).sum()),round(float(C[cc==k][:,1].mean()),1)) for i,k in enumerate(r) if (cc==k).sum()>20])
        return dict(V=C,F=o[2],UV=o[1],FU=o[3],W=WW,kind=kind,scale=scale,C=np.array([lab[k] for k in cc]))
    B=ROOT+'assets/base/'
    if spec.get('suit'):
        c=add_cloth(B+f"clothes/{spec['suit']}/{spec['suit']}.mhclo",'cloth',spec.get('cs',1.0)); parts.append(c)
    sh=add_cloth(B+f"clothes/{spec['shoes']}/{spec['shoes']}.mhclo",'shoes',.75)
    if not spec.get('socks'):
        cc=comps(len(sh['V']),sh['F']); top={k:sh['V'][cc==k][:,1].max() for k in np.unique(cc)}; lim=joints['LeftFoot'][1]+.75
        k=[i for i,f in enumerate(sh['F']) if top[cc[f[0]]]<lim]; sh['F']=[sh['F'][i] for i in k]; sh['FU']=[sh['FU'][i] for i in k]
    parts.append(sh)
    if spec.get('hair'): h=add_cloth(B+f"hair/{spec['hair']}/{spec['hair']}.mhclo",'hair',.8); h['W'][:]=h['W']; parts.append(h)
    if spec.get('fedora'): parts.append(add_cloth(B+"clothes/fedora01/fedora.mhclo",'hat',.8))
    # body
    bf=[];bu=[]
    for F,U,G in zip(BF,BU,BG):
        if G=='body' and not any(q in dele for q in F): bf.append(F);bu.append(U)
    # inner layers sink below outer garments
    for p in parts:
        if p['kind']=='cloth':
            inner=[i for i,r in enumerate(spec['roles']) if r=='innertee']
            for ii in inner:
                T=triq(p['F']); ti=p['C'][T[:,0]]; oT=T[(ti!=ii)]; ob=BVH(p['V'],oT); nn=vnormals(p['V'],T[ti==ii]); sel=np.where(p['C']==ii)[0]; h=ob.cast(p['V'][sel]-nn[sel]*.35,nn[sel],.75); pu=np.clip(.35+.16-h,0,.5)*(h>0); p['V'][sel]-=nn[sel]*pu[:,None]
    # keep skin just below the cloth so it never pokes through
    ct=[p for p in parts if p['kind'] in('cloth','shoes')]; CV=np.concatenate([p['V'] for p in ct]); o=0; CT=[]
    for p in ct: CT.append(triq(p['F'])+o); o+=len(p['V'])
    CT=np.concatenate(CT); bT=triq([F for F,G in zip(BF,BG) if G=='body']); bn=vnormals(V,bT); cb=BVH(CV,CT); ub=np.unique(np.concatenate([np.array(f) for f in bf])); 
    h=cb.cast(V[ub]-bn[ub]*.30,bn[ub],.5); V2=V.copy(); inn=(h>0); push=np.clip(.30+.085-h,0,.36)*inn; V2[ub]=V[ub]-bn[ub]*push[:,None]
    parts.append(dict(V=V2,F=bf,UV=BT,FU=bu,W=W0,kind='skin',scale=1.0,body=True))
    # eyes
    for side in('l','r'):
        ef=[F for F,G in zip(BF,BG) if G==f'helper-{side}-eye']; eu=[U for U,G in zip(BU,BG) if G==f'helper-{side}-eye']
        parts.append(dict(V=V,F=ef,UV=BT,FU=eu,W=W0,kind='eye',scale=1.0,eye=eyeL if side=='l' else eyeR))
    if spec.get('cap'): parts.append(make_cap(V,joints,spec))
    if spec.get('helmet'): parts.append(make_cap(V,joints,spec,helmet=True))
    # merge to unique (v,uv) corner mesh
    AV=[];AT=[];AU=[];AW=[];AK=[];AC=[];AI=[];off=0;isl=[]
    KIND={'skin':0,'cloth':1,'shoes':2,'hair':3,'hat':4,'eye':5}
    for pi,p in enumerate(parts):
        T=triq(p['F']);U=triq(p['FU']); 
        key={};vi=[];ui=[];nt=np.zeros_like(T)
        for a in range(len(T)):
            for k in range(3):
                q=(T[a,k],U[a,k])
                if q not in key: key[q]=len(vi);vi.append(q[0]);ui.append(q[1])
                nt[a,k]=key[q]
        PV=p['V'][vi];PU=p['UV'][ui]
        AV.append(PV);AT.append(nt+off);AW.append(p['W'][vi]);AK.append(np.full(len(vi),KIND[p['kind']]));AC.append(p['C'][vi] if 'C' in p else np.zeros(len(vi),int));AI.append(np.array(vi) if (p['V'] is V or p.get('body')) else np.zeros(len(vi),int))
        # islands
        c=comps(len(vi),nt.tolist()); 
        nrm=None
        tr=nt
        for r in np.unique(c[tr[:,0]]) if len(tr) else []:
            ids=np.where(c==r)[0]; tt=tr[c[tr[:,0]]==r]
            a3=np.linalg.norm(np.cross(PV[tt[:,1]]-PV[tt[:,0]],PV[tt[:,2]]-PV[tt[:,0]]),axis=1).sum()/2
            u=PU[tt]; a2=abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1])).sum()/2
            dens=math.sqrt(a3/max(a2,1e-9))
            isl.append((off+ids,ids,PU[ids]*dens*p['scale'],p['kind'],PV[ids].mean(0),a3))
        off+=len(vi)
    AV=np.concatenate(AV);AT=np.concatenate(AT);AW=np.concatenate(AW);AK=np.concatenate(AK);AC=np.concatenate(AC);AI=np.concatenate(AI)
    # hidden face removal
    N=vnormals(AV,AT);cen=AV[AT].mean(1);fn=np.cross(AV[AT[:,1]]-AV[AT[:,0]],AV[AT[:,2]]-AV[AT[:,0]]);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
    bvh=BVH(AV,AT); e=bvh.escape(cen,fn,220,2e-3)
    vis=e>0.004; kk=AK[AT[:,0]]
    vis|=(kk==5); vis&=~((kk==1)&(e<0.012))
    # grow selection by one ring to stay safe
    vv=np.zeros(len(AV),bool); vv[AT[vis].ravel()]=True
    # weld map for ring growth
    q=np.round(AV*2000).astype(np.int64); _,wid=np.unique(q,axis=0,return_inverse=True); wid=wid.ravel(); wv=np.zeros(wid.max()+1,bool); wv[wid[vv]]=True; keep=wv[wid[AT]].all(1)|vis
    print(' tris',len(AT),'visible',int(vis.sum()),'kept',int(keep.sum()))
    AT=AT[keep]
    used=np.zeros(len(AV),bool);used[AT.ravel()]=True
    # face/hands get more texels
    rects=[];its=[]
    hy=joints['Head'][1]
    for gi,ids,uv,kind,c3,a3 in isl:
        m=used[gi]
        if not m.any(): continue
        u=uv[m]; k=1.0
        if kind=='skin':
            cy=AV[gi[m]][:,1].mean(); k=spec.get('headk',2.1) if cy>hy-.3 else (1.0 if abs(AV[gi[m]][:,0]).mean()>2.5 else .8)
        if kind=='eye': k=2.2
        u=u*k; mn=u.min(0);mx=u.max(0); rects.append(tuple(np.maximum(mx-mn,1e-4))); its.append((gi,ids,uv*k,mn,mx))
    mxr=max(max(r) for r in rects); rects=[(a/mxr*.6,b/mxr*.6) for a,b in rects]
    sc,pos=pack(rects); UVN=np.zeros((len(AV),2))
    for (gi,ids,uv,mn,mx),(x,y,r) in zip(its,pos):
        u=(uv-mn)/mxr*.6*sc
        if r: u=np.stack([u[:,1],u[:,0]],1)
        UVN[gi]=u+[x,y]
    # compact
    remap=np.cumsum(used)-1; AV=AV[used];N=N[used];AW=AW[used];AK=AK[used];AC=AC[used];AI=AI[used];UVN=UVN[used];AT=remap[AT]
    # smooth normals across uv seams
    q=np.round(AV*2000).astype(np.int64); _,wid=np.unique(np.concatenate([q,AK[:,None]],1),axis=0,return_inverse=True); wid=wid.ravel(); NN=np.zeros((wid.max()+1,3)); np.add.at(NN,wid,vnormals(AV,AT)); N=NN[wid]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
    ao=bvh.ao(AV,N,96,1e9,4e-3); aol=bvh.ao(AV,N,64,.6,4e-3)
    # ---- texture bake
    S=spec.get('tex',1024); tid,ba=raster(UVN[AT],S,S); ok=tid>=0; tt=AT[np.maximum(tid,0)]
    P=(AV[tt]*ba[...,None]).sum(2); Nn=(N[tt]*ba[...,None]).sum(2); Nn/=np.maximum(np.linalg.norm(Nn,axis=2,keepdims=True),1e-9); K=AK[tt[...,0]]
    A=(ao[tt]*ba).sum(2); Al=(aol[tt]*ba).sum(2)
    ctx=dict(V=V,j=joints,P=P,N=Nn,K=K,A=A,Al=Al,S=S,eyeL=eyeL,eyeR=eyeR,spec=spec,tt=tt,ba=ba,AV=AV,AK=AK,AC=AC,VI=AI,W=AW,parts=parts)
    col,rgh,hgt,tint=paint(ctx)
    aof=np.clip(.48+.52*A,0,1)*np.clip(.6+.4*Al,0,1)
    aof=np.where(K==5,np.clip(.55+.45*A,0,1),aof)
    col=col*aof[...,None]
    # dilate
    mask=ok.astype(np.uint8)
    def dil(im,it=10):
        im=im.astype(np.float32).copy(); m=mask.copy(); k=np.ones((3,3),np.float32)
        for _ in range(it):
            mf=m.astype(np.float32); b=cv2.filter2D(im*(mf[...,None] if im.ndim==3 else mf),-1,k,borderType=cv2.BORDER_REPLICATE); w=cv2.filter2D(mf,-1,k,borderType=cv2.BORDER_REPLICATE); new=(m==0)&(w>0)
            im[new]=(b[new]/(w[new][...,None] if im.ndim==3 else w[new])); m[new]=1
        return im
    img=(enc(dil(col))*255+.5).astype(np.uint8)
    Image.fromarray(img[::-1]).save(f'{OUT}/{name}_albedo.png')
    # normal map from height (texel space, scaled by real size of texel)
    texel=np.sqrt(np.abs(np.linalg.norm(np.cross(AV[AT[:,1]]-AV[AT[:,0]],AV[AT[:,2]]-AV[AT[:,0]]),axis=1).sum()/2)/max(ok.sum(),1))
    H=dil(hgt); gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3)/8/texel; gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3)/8/texel
    n=np.stack([-gx,-gy,np.ones_like(gx)],2); n/=np.linalg.norm(n,axis=2,keepdims=True); 
    nm=(n*.5+.5); R=dil(rgh); out=np.stack([nm[...,0],nm[...,1],np.clip(R,0,1)],2)
    Image.fromarray((out*255+.5).astype(np.uint8)[::-1]).save(f'{OUT}/{name}_nr.png')
    np.savez(f'{OUT}/{name}.npz',P=AV.astype(np.float32),N=N.astype(np.float32),UV=UVN.astype(np.float32),W=AW.astype(np.float32),T=AT.astype(np.int32),K=AK.astype(np.int32),tint=vertex_tint(ctx).astype(np.int32),J=np.array([joints[b] for b in BONES]),JX=np.array([joints['HeadTop'],joints['LeftToeEnd'],joints['RightToeEnd']]))
    print(' verts',len(AV),'tris',len(AT),'height',round((AV[:,1].max()-AV[:,1].min())/10,2))
def make_cap(V,j,spec,helmet=False):
    # baseball cap / helmet modelled on the skull
    c=(j['Head']+j['HeadTop'])/2; hd=V[grp('body')]; top=hd[:,1].max(); sk=hd[(hd[:,1]>j['HeadTop'][1]-1.0)]
    eye=(cube(V,'joint-l-eye')+cube(V,'joint-r-eye'))/2; y0=eye[1]+(.42 if not helmet else .30); rx=(sk[:,0].max()-sk[:,0].min())/2*(1.0 if not helmet else 1.12)
    band=hd[(abs(hd[:,1]-y0)<.12)]; rx=(band[:,0].max()-band[:,0].min())/2+ (.045 if not helmet else .16); zf=band[:,2].max();zb=band[:,2].min(); rz=(zf-zb)/2+(.05 if not helmet else .18); cz=(zf+zb)/2; hh=top-y0+(.07 if not helmet else .22)
    n=28;m=9;P=[];U=[]
    for a in range(m+1):
        t=a/m*math.pi/2; r=math.cos(t)**(.62 if not helmet else .8); y=y0+hh*math.sin(t)**(1.0)
        for b in range(n+1):
            q=2*math.pi*b/n; P.append((rx*r*math.sin(q),y,cz+rz*r*math.cos(q))); U.append((b/n,.35+.65*a/m))
    F=[];w=n+1
    for a in range(m):
        for b in range(n): F.append([a*w+b,a*w+b+1,(a+1)*w+b+1,(a+1)*w+b])
    # visor
    base=len(P); vn=14
    L=.62 if not helmet else .34
    for k,(ex,dy) in enumerate(((0,0),(.5,-.03),(1,-.10),(1,-.13),(.5,-.065),(0,-.05))):
        for b in range(vn+1):
            q=(-1+2*b/vn)*1.08; x=rx*math.sin(q);z=cz+rz*math.cos(q); e=ex*L*math.cos(q*.92)**.8; P.append((x*(1-.05*ex),y0+.03+dy-abs(q)**2*.05*ex,z+e)); U.append((.02+.45*b/vn,.30*k/5))
    vw=vn+1
    for k in range(5):
        for b in range(vn): F.append([base+(k+1)*vw+b,base+(k+1)*vw+b+1,base+k*vw+b+1,base+k*vw+b])
    F=[f[::-1] if i<n*m*0 else f for i,f in enumerate(F)]
    W=np.zeros((len(P),len(BONES))); W[:,5]=1
    return dict(V=np.array(P),F=F,UV=np.array(U),FU=F,W=W,kind='hat',scale=.8)
def lowhigh(ctx): return ctx['parts'][0]
def vertex_tint(ctx):
    # 0 none,1 top garment,2 bottom garment,3 hair,4 skin,5 shoes,6 hat
    AK=ctx['AK'];AV=ctx['AV'];o=np.zeros(len(AK)); o[AK==0]=4;o[AK==3]=3;o[AK==2]=5;o[AK==4]=6
    r=ctx['spec']['roles']; BOT={'jeans','chino','suitpants','policepants','shorts','skirt','leggings'}
    for i,n in enumerate(r): o[(AK==1)&(ctx['AC']==i)]=2 if n in BOT else (0 if n in('collar','innertee','button') else 1)
    return o
from paint import paint
if __name__=='__main__':
    from specs import SPECS
    only=sys.argv[1:] 
    for s in SPECS:
        if not only or s['name'] in only: build(s)
