import numpy as np, math
def load(p):
    L=open(p).read().split('\n'); names=[];par=[];off=[];ch=[];st=[];i=0;ends={}
    while True:
        s=L[i].split(); i+=1
        if not s: continue
        if s[0] in('ROOT','JOINT'): names.append(s[1]);par.append(st[-1] if st else -1);off.append(None);ch.append(None);cur=len(names)-1
        elif s[0]=='End': cur='end'
        elif s[0]=='{': st.append(cur)
        elif s[0]=='}': st.pop()
        elif s[0]=='OFFSET':
            v=np.array(list(map(float,s[1:4])))
            if st[-1]=='end': ends[st[-2]]=v
            else: off[st[-1]]=v
        elif s[0]=='CHANNELS': ch[st[-1]]=s[2:]
        elif s[0]=='MOTION': break
    n=int(L[i].split()[1]); ft=float(L[i+1].split()[2]); D=np.array([list(map(float,l.split())) for l in L[i+2:i+2+n] if l.strip()])
    F=len(D); R=np.zeros((F,len(names),3,3)); T=np.zeros((F,3)); c=0
    def rx(a): z=np.zeros_like(a);o=z+1;return np.stack([o,z,z,z,np.cos(a),-np.sin(a),z,np.sin(a),np.cos(a)],-1).reshape(-1,3,3)
    def ry(a): z=np.zeros_like(a);o=z+1;return np.stack([np.cos(a),z,np.sin(a),z,o,z,-np.sin(a),z,np.cos(a)],-1).reshape(-1,3,3)
    def rz(a): z=np.zeros_like(a);o=z+1;return np.stack([np.cos(a),-np.sin(a),z,np.sin(a),np.cos(a),z,z,z,o],-1).reshape(-1,3,3)
    f={'Xrotation':rx,'Yrotation':ry,'Zrotation':rz}
    for j in range(len(names)):
        M=np.broadcast_to(np.eye(3),(F,3,3)).copy()
        for k in ch[j]:
            if 'position' in k: T[:,'XYZ'.index(k[0])]=D[:,c]
            else: M=M@f[k](np.radians(D[:,c]))
            c+=1
        R[:,j]=M
    G=np.zeros_like(R);P=np.zeros((F,len(names),3))
    for j in range(len(names)):
        if par[j]<0: G[:,j]=R[:,j];P[:,j]=T+off[j]
        else: G[:,j]=G[:,par[j]]@R[:,j];P[:,j]=P[:,par[j]]+np.einsum('fij,j->fi',G[:,par[j]],off[j])
    return dict(names=names,par=par,off=off,G=G,P=P,ft=ft,F=F)
def q_from(m):
    m=np.asarray(m); t=m[...,0,0]+m[...,1,1]+m[...,2,2]; q=np.zeros(m.shape[:-2]+(4,))
    a=np.stack([1+m[...,0,0]-m[...,1,1]-m[...,2,2],1-m[...,0,0]+m[...,1,1]-m[...,2,2],1-m[...,0,0]-m[...,1,1]+m[...,2,2],1+t],-1); k=a.argmax(-1); s=np.sqrt(np.maximum(np.take_along_axis(a,k[...,None],-1)[...,0],1e-12))*2
    x=[np.stack([s/4,(m[...,0,1]+m[...,1,0])/s,(m[...,0,2]+m[...,2,0])/s,(m[...,2,1]-m[...,1,2])/s],-1),np.stack([(m[...,0,1]+m[...,1,0])/s,s/4,(m[...,1,2]+m[...,2,1])/s,(m[...,0,2]-m[...,2,0])/s],-1),np.stack([(m[...,0,2]+m[...,2,0])/s,(m[...,1,2]+m[...,2,1])/s,s/4,(m[...,1,0]-m[...,0,1])/s],-1),np.stack([(m[...,2,1]-m[...,1,2])/s,(m[...,0,2]-m[...,2,0])/s,(m[...,1,0]-m[...,0,1])/s,s/4],-1)]
    for i in range(4): q=np.where((k==i)[...,None],x[i],q)
    return q/np.linalg.norm(q,axis=-1,keepdims=True)
def m_from(q):
    x,y,z,w=[q[...,i] for i in range(4)]
    return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(q.shape[:-1]+(3,3))
def slerp(a,b,t):
    d=(a*b).sum(-1,keepdims=True); b=np.where(d<0,-b,b); d=np.clip(np.abs(d),0,1); th=np.arccos(np.minimum(d,.999999)); s=np.sin(th); r=(np.sin((1-t)*th)*a+np.sin(t*th)*b)/s; r=np.where(d>.9995,a*(1-t)+b*t,r); return r/np.linalg.norm(r,axis=-1,keepdims=True)
