import sys, json, numpy as np, math, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bvh import *
from scipy.ndimage import gaussian_filter1d
BONES=['Hips','LowerBack','Spine','Spine1','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','LeftFingers','RightShoulder','RightArm','RightForeArm','RightHand','RightFingers','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase']
SRC={'Neck':'Neck1','LeftFingers':'LeftHand','RightFingers':'RightHand'}
B='./fuentes/mocap/bvh/'; FPS=30
def ry(a): return np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
def raw(clip,a=0,b=None):
    m=load(f'{B}{clip}.bvh'); ix=[m['names'].index(SRC.get(n,n)) for n in BONES]; G0=m['G'][0][ix]; P0=m['P'][0]
    G=m['G'][1:][:,ix]; P=m['P'][1:]; fps=1/m['ft']; F=len(P); f0=int(a*fps); f1=int(b*fps) if b else F-1
    n=int(round((f1-f0)/fps*FPS))+1; t=np.linspace(f0,f1,n); i=np.clip(np.floor(t).astype(int),0,F-2); w=t-i
    D=G@np.transpose(G0,(0,2,1))[None]; nm0=m['names']
    for sd,sg in(('Left',1.),('Right',-1.)):
        for bo,ch,ca in((sd+'Arm',sd+'ForeArm',[sg,0,0]),(sd+'ForeArm',sd+'Hand',[sg,0,0]),(sd+'UpLeg',sd+'Leg',[0,-1.,0]),(sd+'Leg',sd+'Foot',[0,-1.,0])):
            d0=P0[nm0.index(ch)]-P0[nm0.index(bo)]; C=rotalign(np.array(ca,float),d0); k=BONES.index(bo); D[:,k]=D[:,k]@C
            if ch.endswith('Hand'):
                for e in(sd+'Hand',sd+'Fingers'): D[:,BONES.index(e)]=D[:,BONES.index(e)]@C
    q=q_from(D); 
    for k in range(1,len(q)): q[k]=np.where((q[k]*q[k-1]).sum(-1,keepdims=True)<0,-q[k],q[k])
    Q=slerp(q[i],q[i+1],w[:,None,None]); PP=P[i]*(1-w)[:,None,None]+P[i+1]*w[:,None,None]
    nm=m['names']; leg=np.linalg.norm(P0[nm.index('LeftLeg')]-P0[nm.index('LeftUpLeg')])+np.linalg.norm(P0[nm.index('LeftFoot')]-P0[nm.index('LeftLeg')])
    feet=[nm.index(x) for x in('LeftFoot','LeftToeBase','RightFoot','RightToeBase')]; hip0=P0[0][1]-min(P0[f][1] for f in feet)
    return dict(Q=Q,P=PP/leg,names=nm,feet=feet,leg=leg,f0h=[(P0[f][1]-min(P0[g][1] for g in feet))/leg for f in feet])
def yawfix(r,ang):
    R=ry(ang); q=q_from(R); 
    M=m_from(r['Q']); r['Q']=q_from(R[None,None]@M); 
    for k in range(1,len(r['Q'])): r['Q'][k]=np.where((r['Q'][k]*r['Q'][k-1]).sum(-1,keepdims=True)<0,-r['Q'][k],r['Q'][k])
    r['P']=r['P']@R.T; return r
def heading_pose(r,k0=0,k1=None):
    M=m_from(r['Q'][k0:k1,0]); f=M[:,:,2].mean(0); return math.atan2(f[0],f[2])
def loopcycle(clip,a=0,b=None,Tmin=.75,Tmax=1.5,blend=.25):
    r=raw(clip,a,b); P=r['P']; n=len(P); v=P[-1,0]-P[0,0]; r=yawfix(r,-math.atan2(v[0],v[2])); P=r['P']
    loc=P-P[:,:1]; loc=loc.reshape(n,-1); best=None
    vel=np.gradient(loc,axis=0)
    for T in range(int(Tmin*FPS),int(Tmax*FPS)+1):
        for s in range(0,n-T):
            d=((loc[s]-loc[s+T])**2).sum()+((vel[s]-vel[s+T])**2).sum()*6
            if best is None or d<best[0]: best=(d,s,T)
    d,s,T=best; Q=r['Q'][s:s+T+1].copy(); X=P[s:s+T+1,0].copy(); 
    # distribute the end mismatch over the cycle
    for k in range(T+1):
        w=k/T; 
        Q[k]=slerp(Q[k],slerp(r['Q'][s+k],r['Q'][s+k],0),0)
    endq=Q[T].copy(); startq=Q[0].copy(); corr=q_from(m_from(startq)@np.transpose(m_from(endq),(0,2,1))); iden=np.zeros_like(corr); iden[:,3]=1
    for k in range(T+1): Q[k]=q_from(m_from(slerp(iden,corr,k/T))@m_from(Q[k]))
    sp=(X[T]-X[0])/(T/FPS); 
    for k in range(T+1): X[k]=X[k]-X[0]-(X[T]-X[0])*k/T
    feetmin=min(P[s:s+T,f,1].min()-r['f0h'][i]*1.0 for i,f in enumerate(r['feet'])); y=P[s:s+T+1,0,1]-feetmin; y=y-(y[T]-y[0])*np.arange(T+1)/T; X[:,1]=y; X[:,0]-=X[:T,0].mean(); X[:,2]-=X[:T,2].mean()
    return dict(Q=Q[:T],P=X[:T],loop=True,speed=float(abs(sp[2])),T=T,err=float(d))
def segment(clip,a,b,loop=False,yaw='pose',ground='clip',root=True,xf=.35):
    r=raw(clip,a,b); 
    h=heading_pose(r) if yaw=='pose' else (heading_pose(r,0,3) if yaw=='start' else yaw); r=yawfix(r,-h); P=r['P']; n=len(P); X=P[:,0].copy(); fm=np.array([[P[k,f,1]-r['f0h'][i] for i,f in enumerate(r['feet'])] for k in range(n)]).min(1)
    if ground=='clip': X[:,1]-=fm.min()
    elif ground=='each': X[:,1]-=gaussian_filter1d(fm,1.0)
    else: X[:,1]-=ground
    X[:,0]-=X[0,0]; X[:,2]-=X[0,2]; Q=r['Q'].copy()
    if not root: X[:,0]=0;X[:,2]=0
    if loop:
        X[:,0]-=X[:,0].mean();X[:,2]-=X[:,2].mean(); k=int(xf*FPS*2); T=n-k; 
        for j in range(k): w=j/k; w=w*w*(3-2*w); Q[j]=slerp(Q[T+j],Q[j],w); X[j]=X[T+j]*(1-w)+X[j]*w
        Q=Q[:T];X=X[:T]
    return dict(Q=Q,P=X,loop=loop,speed=0.,T=len(Q))
CL={
 'walk':lambda:loopcycle('07_01'),
 'walkF':lambda:loopcycle('35_01'),
 'walkC':lambda:loopcycle('91_23',4.4,9.0,.8,1.4),
 'walkS':lambda:loopcycle('82_08',9.0,14.0,.9,1.6),
 'jog':lambda:loopcycle('16_35',0,None,.5,1.0),
 'run':lambda:loopcycle('09_06',0,None,.4,.9),
 'idle':lambda:segment('82_08',1.2,7.4,True,xf=.5),
 'idle2':lambda:segment('40_11',7.5,15.5,True,xf=.6),
 'idle3':lambda:segment('111_28',.3,3.6,True,xf=.5),
 'jump':lambda:segment('16_05',.62,2.1,False,yaw='start',ground='each',root=False),
 'fall':lambda:segment('90_18',.45,1.9,False,yaw='start',ground='clip'),
 'getup':lambda:segment('140_09',.7,4.95,False,yaw=None,ground='clip') ,
 'punch1':lambda:segment('143_23',2.35,3.1,False,root=False),
 'punch2':lambda:segment('143_23',.12,.85,False,root=False),
 'guard':lambda:segment('143_23',3.05,3.45,True,root=False,xf=.12),
 'talk':lambda:segment('19_08',1.0,10.6,True,xf=.6),
 'listen':lambda:segment('18_08',2.4,9.3,True,xf=.6),
 'wave':lambda:segment('141_16',.32,1.55,True,xf=.2,root=False),
 'phone':lambda:segment('80_25',3.1,6.7,True,xf=.4,root=False),
 'sit':lambda:segment('143_18',1.75,2.35,True,xf=.12,root=False),
 'dance1':lambda:segment('61_01',2.4,13.0,True,xf=.5),
 'dance2':lambda:segment('60_08',3.6,14.0,True,xf=.5),
 'aim':lambda:segment('79_96',2.2,3.35,True,xf=.2,root=False),
}
def build():
    out={}
    for n,f in CL.items():
        if n=='getup':
            r=raw('140_09',.7,4.95); h=heading_pose(r,-8,None); r=yawfix(r,-h); P=r['P'];X=P[:,0].copy(); fm=np.array([[P[k,f_,1]-r['f0h'][i] for i,f_ in enumerate(r['feet'])] for k in range(len(P))]); X[:,1]-=fm[-10:].min(); X[:,0]-=X[-1,0];X[:,2]-=X[-1,2]; c=dict(Q=r['Q'],P=X,loop=False,speed=0.,T=len(X))
        else: c=f()
        out[n]=c; print(f"{n:8s} frames {c['T']:4d} dur {c['T']/FPS:5.2f}s speed {c['speed']:.2f} leg/s hipY {c['P'][:,1].min():.2f}-{c['P'][:,1].max():.2f} err {c.get('err',0):.4f}")
    return out
def rotalign(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def align(J,JX):
    j=dict(zip(BONES,J)); A=[np.eye(3)]*24; A=list(A); ix=BONES.index
    for s,d in(('Left',1.),('Right',-1.)):
        A[ix(s+'Arm')]=rotalign(j[s+'ForeArm']-j[s+'Arm'],np.array([d,0,0])); 
        fa=rotalign(A[ix(s+'Arm')]@(j[s+'Hand']-j[s+'ForeArm']),np.array([d,0,0]))@A[ix(s+'Arm')]; A[ix(s+'ForeArm')]=fa; A[ix(s+'Hand')]=fa; A[ix(s+'Fingers')]=fa
        A[ix(s+'UpLeg')]=rotalign(j[s+'Leg']-j[s+'UpLeg'],np.array([0,-1.,0])); A[ix(s+'Leg')]=rotalign(j[s+'Foot']-j[s+'Leg'],np.array([0,-1.,0]))
        f=j[s+'ToeBase']-j[s+'Foot']; y=-math.atan2(f[0],f[2]); A[ix(s+'Foot')]=ry(y); A[ix(s+'ToeBase')]=ry(y)
    return np.array(A)
PAR=[-1,0,1,2,3,4,3,6,7,8,9,3,11,12,13,14,0,16,17,18,0,20,21,22]
def pose(J,A,q,root,leg):
    G=m_from(q)@A; P=np.zeros((24,3)); P[0]=root*leg
    for b in range(1,24): P[b]=P[PAR[b]]+G[PAR[b]]@(J[b]-J[PAR[b]])
    return G,P
def skin(d,q,root):
    J=d['J']; A=align(J,d['JX']); leg=np.linalg.norm(J[17]-J[16])+np.linalg.norm(J[18]-J[17]); G,P=pose(J,A,q,root,leg)
    V=d['P']; W=d['W']; o=np.zeros_like(V,float); 
    for b in range(24): o+=((V-J[b])@G[b].T+P[b])*W[:,b:b+1]
    return o
if __name__=='__main__':
    C=build(); np.savez('./temporal/anims.npz',**{n+'_Q':c['Q'] for n,c in C.items()},**{n+'_P':c['P'] for n,c in C.items()}); json.dump({n:dict(T=c['T'],loop=c['loop'],speed=c['speed']) for n,c in C.items()},open('./temporal/anims.json','w'))
