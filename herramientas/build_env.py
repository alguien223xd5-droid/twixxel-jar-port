import sys; from facades import *; import json
D='../tex/'
def save(name,c,n,size=(1024,512),qc=80,qn=84,nsize=None):
    C=Image.fromarray(c) if isinstance(c,np.ndarray) else c; N=Image.fromarray(n) if isinstance(n,np.ndarray) else n; s=0
    for d,z,zn in(('alta',size[0],size[0]),('baja',size[1],size[1]//(1 if size[1]<=256 else 2))):
        a=D+d+'/'+name; C.resize((z,z),Image.LANCZOS).save(a+'_c.webp',quality=qc,method=5); N.resize((zn,zn),Image.LANCZOS).save(a+'_n.webp',quality=qn,method=5); s+=os.path.getsize(a+'_c.webp')+os.path.getsize(a+'_n.webp') if d=='alta' else 0
    return s
def suelo():
    L=[('Asphalt025B',.060,.55),('Asphalt024C',.072,.6),('PavingStones038',.27,.6),('PavingStones110',.20,.7),('PavingStones101',.24,.8),('PavingStones114',.17,.9),('concrete_floor_02',.27,.45),('Grass001',.060,.95),('forrest_ground_01',.085,.8),('aerial_beach_01',.40,.55),('rock_face_03',.17,.6),('bitumen',.095,.4),('RoofingTiles014A',.20,.95),('brown_planks_03',.15,.8),('CorrugatedSteel007A',.50,.0),('PavingStones048',.095,.6),('PaintedPlaster017',.62,.4),('concrete_wall_005',.27,.5)]
    t=0
    for i,(n,lum,sat) in enumerate(L):
        c,nn,r,a=mat(n); c=cv2.resize(c,(1024,1024),interpolation=cv2.INTER_AREA) if c.shape[0]!=1024 else c; c=c*(.5+.5*a[...,None]); g=c.mean(2,keepdims=True); c=g+(c-g)*sat; 
        # remove large blotches so tiling is not obvious
        T=np.tile(c,(3,3,1)); q=1024; low=cv2.GaussianBlur(cv2.resize(T,(384,384),interpolation=cv2.INTER_AREA),(0,0),16); low=cv2.resize(low,(q*3,q*3))[q:2*q,q:2*q]; m=c.mean((0,1)); c=c*(m/np.maximum(low,1e-4))**.7; c=c*(lum/c.mean()); 
        if n.startswith('Corrug'): r=np.clip(r,.35,1)
        N=np.stack([nn[...,0]*.5+.5,nn[...,1]*.5+.5,np.clip(r,.16,1)],2); s=save(f'suelo_{i}',enc(c),(np.clip(N,0,1)*255+.5).astype(np.uint8)); t+=s; print(i,n,s//1024,'KB')
    print('suelo MB',t/1e6)
def fachada():
    L=[('Facade001',1.0),('Facade005',1.0),('Facade006',1.0),('Facade018A',1.15),('Facade019A',1.2),('Facade020A',1.15),('Facade021A',1.2),('Facade022A',1.2),('Facade023A',1.3),('Facade024A',1.25)]; t=0; k=0
    for n,b in L:
        c,nn,r,a=mat(n); met=load(n,['_Metalness.jpg']); g=r<.15; c=c*(.55+.45*a[...,None])*b; c=np.where(g[...,None],np.minimum(c*.45,.10),c); r=np.where(g,.045,np.clip(r,.22,1)); N=np.stack([nn[...,0]*.5+.5,nn[...,1]*.5+.5,r],2); t+=save(f'fachada_{k}',enc(c),(np.clip(N,0,1)*255+.5).astype(np.uint8),qc=82); k+=1
    for n in('f_apto_balcon','f_apto_ladrillo','f_colonial','f_moderno','f_hotel','f_medio','f_bodega','f_casa','p_tiendas','p_edificios','p_barrio'):
        t+=save(f'fachada_{k}',Image.open(OUT+n+'_c.png'),Image.open(OUT+n+'_n.png'),qc=84,qn=86); print(k,n); k+=1
    print('fachada MB',t/1e6,k)
def otros():
    im=Image.open(OUT+'letreros.png'); im.save(D+'alta/letreros.webp',quality=86,method=5); im.resize((1024,1024),Image.LANCZOS).save(D+'baja/letreros.webp',quality=86,method=5)
if __name__=='__main__':
    os.makedirs(D+'alta',exist_ok=True); os.makedirs(D+'baja',exist_ok=True); w=sys.argv[1:] or ['suelo','fachada','otros']; [globals()[x]() for x in w]
