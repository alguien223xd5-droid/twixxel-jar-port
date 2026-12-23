# npz -> raw arrays for the LOD exporter; also packs animations
import sys, os, json, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'./fuentes/mh')
from specs import SPECS; from build_anims import align, BONES
R='./temporal/people/raw'; os.makedirs(R,exist_ok=True); meta=[]
for s in SPECS:
    d=np.load(f"./temporal/people/{s['name']}.npz"); n=s['name']; W=d['W'].copy(); ix=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,ix,1); w/=w.sum(1,keepdims=True)
    P=d['P']*.1; miny=P[:,1].min(); J=d['J']*.1; 
    P=P.astype(np.float32); P.tofile(f'{R}/{n}.p'); d['N'].astype(np.float32).tofile(f'{R}/{n}.n'); d['UV'].astype(np.float32).tofile(f'{R}/{n}.uv'); d['T'].astype(np.uint32).tofile(f'{R}/{n}.i'); ix.astype(np.uint8).tofile(f'{R}/{n}.si'); w.astype(np.float32).tofile(f'{R}/{n}.sw'); d['tint'].astype(np.uint8).tofile(f'{R}/{n}.t')
    A=align(d['J'],d['JX']); leg=float(np.linalg.norm(J[17]-J[16])+np.linalg.norm(J[18]-J[17]))
    meta.append(dict(name=n,g=s['g'],J=np.round(J,5).ravel().tolist(),A=np.round(A,5).ravel().tolist(),leg=leg,floor=float(miny),top=float(P[:,1].max()),nv=len(P)))
json.dump(meta,open(f'{R}/meta.json','w'))
an=np.load('./temporal/anims.npz'); info=json.load(open('./temporal/anims.json')); off=0; q=[]; r=[]; out={}
for n,i in info.items():
    Q=an[n+'_Q']; q.append(np.round(Q*32767).astype(np.int16).reshape(len(Q),-1)); r.append(np.round(an[n+'_P']*8192).astype(np.int16)); out[n]=dict(o=off,n=len(Q),loop=i['loop'],v=round(i['speed'],3)); off+=len(Q)
q=np.concatenate(q); r=np.concatenate(r); q.tofile(f'{R}/anim.q'); r.tofile(f'{R}/anim.r'); json.dump(dict(fps=30,bones=BONES,clips=out,frames=off),open(f'{R}/anim.json','w')); print('frames',off,'bytes',q.nbytes+r.nbytes)
