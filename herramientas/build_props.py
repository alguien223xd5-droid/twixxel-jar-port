# Street furniture: decimated public-domain scans + original procedural pieces, all on one 2048 atlas.
import sys, json, os, math, numpy as np, cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from build_cars import rbox, tube, ell, grid, Rx, Ry, Rz
from ray import BVH, vnormals
M='./fuentes/src/models/'; OUT='./temporal/props/'; os.makedirs(OUT,exist_ok=True); N=2048; CE=256
AC=np.zeros((N,N,3),np.float32); AN=np.zeros((N,N,3),np.float32); AN[...]=(.5,.5,.7); cell=[0]
def newcell(n=1):
    i=cell[0]; cell[0]+=1; return (i%8)*CE,(i//8)*CE
CT={'BYTE':1}
def acc(d,b,i):
    a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; t={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0)
    if st and st!=np.dtype(t).itemsize*k: r=np.stack([np.frombuffer(b,t,k,o+j*st) for j in range(a['count'])])
    else: r=np.frombuffer(b,t,a['count']*k,o).reshape(-1,k)
    return r.astype(np.float64) if t==np.float32 else r
def quat(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
texcell={}
def texset(folder,key,rep=None):
    """copy diff/nor/arm of a material into a cell"""
    k=folder+'|'+key
    if k in texcell: return texcell[k]
    x,y=newcell(); T=M+folder+'/1k/textures/'; f=os.listdir(T); g=lambda s:[q for q in f if q.startswith(key) and s in q]; rd=lambda q:np.asarray(Image.open(T+q).convert('RGB').resize((CE,CE),Image.LANCZOS)).astype(np.float32)/255
    d=rd(g('_diff_')[0]); n=rd(g('_nor_gl_')[0]); a=g('_arm_'); a=rd(a[0]) if a else np.dstack([np.ones((CE,CE)),rd(g('_rough_')[0])[...,0],np.zeros((CE,CE))]); c=(d**2.2)*(.4+.6*a[...,:1]); AC[y:y+CE,x:x+CE]=c**(1/2.2); AN[y:y+CE,x:x+CE]=np.dstack([n[...,0],n[...,1],a[...,1]]); texcell[k]=(x,y); return x,y
def model(folder,nodes=None,keymap=None,xf=None):
    p=M+folder+'/1k/'; g=[q for q in os.listdir(p) if q.endswith('.gltf')][0]; d=json.load(open(p+g)); b=open(p+d['buffers'][0]['uri'],'rb').read(); V=[];Nn=[];U=[];T=[];o=0
    for n in d['nodes']:
        if 'mesh' not in n or (nodes and not nodes(n.get('name',''))): continue
        R=quat(n['rotation']) if 'rotation' in n else np.eye(3); S=np.array(n.get('scale',[1,1,1])); tr=np.array(n.get('translation',[0,0,0]))
        for pr in d['meshes'][n['mesh']]['primitives']:
            mt=d['materials'][pr['material']]; ti=mt.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index'); 
            if ti is None: continue
            uri=os.path.basename(d['images'][d['textures'][ti]['source']]['uri']); key=uri.split('_diff_')[0]; 
            if '_diff_' not in uri: continue
            x,y=texset(folder,key); v=acc(d,b,pr['attributes']['POSITION'])*S@R.T+tr; nn=acc(d,b,pr['attributes']['NORMAL'])@R.T; u=acc(d,b,pr['attributes']['TEXCOORD_0']); u=u-np.floor(u.min(0)+1e-6); u=np.clip(u,0,1); uv=np.stack([(x+1.5+u[:,0]*(CE-3))/N,(y+1.5+u[:,1]*(CE-3))/N],1); t=acc(d,b,pr['indices']).reshape(-1,3).astype(int); V.append(v);Nn.append(nn);U.append(uv);T.append(t+o);o+=len(v)
    V=np.concatenate(V);Nn=np.concatenate(Nn);U=np.concatenate(U);T=np.concatenate(T)
    if xf is not None: V=V@xf[0].T+xf[1]; Nn=Nn@xf[0].T/np.linalg.norm(Nn@xf[0].T,axis=1,keepdims=True)
    return V,Nn,U,T
# ---------- swatches (one cell of 8x8 plain colours) + glow cell
SW={}; sx,sy=newcell(); gx,gy=newcell()
def swatch(n,c,r,i,glow=False):
    X,Y=(gx,gy) if glow else (sx,sy); a,b=X+(i%8)*32,Y+(i//8)*32; AC[b:b+32,a:a+32]=np.array(c)**(1/2.2); AN[b:b+32,a:a+32]=(.5,.5,r); SW[n]=((a+16)/N,(b+16)/N)
for i,(n,c,r) in enumerate([('acero',(.32,.33,.34),.35),('negro',(.016,.016,.017),.5),('verde',(.02,.075,.05),.5),('blanco',(.75,.75,.73),.5),('rojo',(.48,.02,.018),.4),('amarillo',(.72,.42,.02),.45),('azul',(.02,.11,.32),.45),('gris',(.16,.165,.17),.7),('hormigon',(.33,.32,.30),.9),('madera',(.17,.09,.045),.75),('crema',(.68,.60,.46),.7),('naranja',(.72,.20,.02),.5),('turquesa',(.03,.32,.33),.5),('vidrio',(.03,.045,.05),.05),('oscuro',(.05,.05,.052),.8),('tejaoscura',(.20,.065,.03),.85),('lona1',(.62,.06,.05),.9),('lona2',(.80,.79,.76),.9),('lona3',(.03,.20,.42),.9),('lona4',(.75,.50,.06),.9),('lona5',(.03,.26,.16),.9),('agua',(.02,.09,.10),.04),('cobre',(.12,.30,.24),.6),('oro',(.70,.42,.08),.3),('tanque',(.02,.05,.16),.55),('tanque2',(.03,.03,.032),.6),('piedra',(.42,.39,.33),.85),('caucho',(.02,.02,.02),.9),('ladrillo',(.26,.09,.05),.9),('rosa',(.62,.16,.22),.6)]): swatch(n,c,r,i)
for i,(n,c) in enumerate([('luz',(1.,.80,.52)),('luzfria',(.80,.92,1.)),('semrojo',(1.,.06,.03)),('semambar',(1.,.45,.03)),('semverde',(.05,1.,.35)),('peaton',(.9,.95,1.)),('faro',(1.,.93,.75)),('balizar',(1.,.05,.03)),('neonrosa',(1.,.12,.5)),('neonazul',(.1,.45,1.))]): swatch(n,c,.3,i,True)
class P:
    def __init__(s): s.V=[];s.N=[];s.U=[];s.T=[];s.n=0
    def add(s,V,T,sw,flat=True):
        V=np.asarray(V,float);T=np.asarray(T,int)
        if flat: q=V[T].reshape(-1,3); T=np.arange(len(q)).reshape(-1,3); f=np.cross(q[1::3]-q[0::3],q[2::3]-q[0::3]); f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-12); V=q;Nn=np.repeat(f,3,0)
        else: Nn=vnormals(V,T)
        s.V.append(V);s.N.append(Nn);s.U.append(np.broadcast_to(np.array(SW[sw]),(len(V),2)));s.T.append(T+s.n);s.n+=len(V)
    def box(s,c,d,sw,rot=None): 
        V=np.array([(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])*np.array(d); V=V if rot is None else V@np.asarray(rot).T; T=[(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]; s.add(V+np.array(c),T,sw)
    def tube(s,a,b,r,sw,n=8,r1=None,cap=True): V,T=tube(a,b,r,n,cap,r1); s.add(V,T,sw,False)
    def ell(s,c,d,sw,n=10,m=6,p=2): V,T=ell(c,d,n,m,p); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T=T if ((V[T].mean(1)-np.array(c))*f).sum()>0 else T[:,::-1]; s.add(V,T,sw,False)
    def lathe(s,prof,sw,n=16,c=(0,0,0),flat=False):
        V=np.array([(r*math.sin(2*math.pi*k/n)+c[0],y+c[1],r*math.cos(2*math.pi*k/n)+c[2]) for k in range(n+1) for r,y in prof]); T=grid(n+1,len(prof)); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); cc=V[T].mean(1)-np.array(c); cc[:,1]=0; T=T if (f*cc).sum()>0 else T[:,::-1]; s.add(V,T,sw,flat)
    def out(s): return np.concatenate(s.V),np.concatenate(s.N),np.concatenate(s.U),np.concatenate(s.T)
R=[]  # name, mesh, lod tris, collider radius, height, mass(0=fixed)
def reg(name,mesh,tris,**k): V,Nn,U,T=mesh; R.append(dict(name=name,V=V,N=Nn,U=U,T=T,tris=tris,**k))
def join(*ms):
    o=0;V=[];Nn=[];U=[];T=[]
    for v,n,u,t in ms: V.append(v);Nn.append(n);U.append(u);T.append(t+o);o+=len(v)
    return np.concatenate(V),np.concatenate(Nn),np.concatenate(U),np.concatenate(T)
def base0(m): V=m[0].copy(); V[:,1]-=V[:,1].min(); V[:,0]-=(V[:,0].max()+V[:,0].min())/2; V[:,2]-=(V[:,2].max()+V[:,2].min())/2; return (V,)+tuple(m[1:])
def scale(m,s): return (m[0]*s,)+tuple(m[1:])
I=np.eye(3)
reg('hidrante',base0(model('fire_hydrant',lambda n:n in('fire_hydrant','fire_hydrant_cap_01','fire_hydrant_cap_02','fire_hydrant_cap_03'))),[700,160],r=.22,h=.9,m=60)
reg('caja1',base0(model('utility_box_01')),[320,80],r=.4,h=1.3,m=90); reg('caja2',base0(model('utility_box_02')),[320,80],r=.55,h=1.3,m=120)
reg('basura',base0(model('metal_trash_can',lambda n:n.startswith('metal_trash_can') and 'rust' not in n and 'lid' not in n)),[500,120],r=.3,h=.8,m=12)
reg('bolsa',base0(model('trashbag')),[260,60],r=.35,h=.6,m=5); reg('barrera',base0(model('concrete_road_barrier')),[240,60],r=.7,h=.9,m=900); reg('barrera2',base0(model('concrete_road_barrier_02')),[240,60],r=.7,h=.9,m=900)
reg('farolclasico',base0(model('street_lamp_01')),[1000,220],r=.16,h=3.4,m=110); reg('jardinera',base0(model('planter_box_01')),[200,40],r=.5,h=.5,m=60)
reg('carton',base0(model('cardboard_box_01')),[160,40],r=.3,h=.4,m=2); reg('barril',base0(model('barrel_03')),[260,70],r=.32,h=.9,m=25); reg('cajamadera',base0(model('wooden_crate_02')),[200,50],r=.5,h=.6,m=20)
reg('mesa',base0(model('outdoor_table_chair_set_01')),[1300,260],r=.7,h=.8,m=14); reg('silla',base0(model('plastic_monobloc_chair_01')),[420,100],r=.3,h=.8,m=3)
reg('carrocubierto',base0(model('covered_car')),[1200,260],r=0,h=1.4,m=0); reg('llanta',base0(model('old_tyre')),[260,70],r=.3,h=.2,m=9); reg('boya',base0(model('ocean_buoy')),[900,200],r=1.2,h=4,m=0)
reg('roca1',base0(model('namaqualand_boulder_02')),[700,150],r=0,h=1,m=0); reg('roca2',base0(model('rock_07')),[420,100],r=0,h=1,m=0); reg('roca3',base0(model('boulder_01')),[600,130],r=0,h=1,m=0)
reg('picnic',base0(model('wooden_picnic_table')),[500,110],r=.9,h=.8,m=45); reg('tapa',base0(model('water_manhole_cover',lambda n:n=='water_manhole_cover')),[60,20],r=0,h=.05,m=0); reg('aire',base0(model('exterior_aircon_unit',lambda n:n=='exterior_aircon_unit')),[260,40],r=0,h=.6,m=0)
# bench from modular seating
def banca():
    s=P(); 
    for x in(-.75,.75): s.box((x,.22,0),(.06,.44,.42),'negro'); s.box((x,.62,-.22),(.05,.50,.05),'negro',Rx(-.18)); s.box((x,.62,.03),(.05,.04,.44),'negro')
    for k in range(5): s.box((0,.455,-.17+k*.095),(1.8,.035,.08),'madera')
    for k in range(3): s.box((0,.60+k*.115,-.235-k*.021),(1.8,.085,.03),'madera',Rx(-.18))
    return s.out()
reg('banca',banca(),[260,80],r=.8,h=.9,m=40)
# ---- original pieces
def lampara(h=8.6,arm=2.1,doble=False):
    s=P(); s.lathe([(.20,0),(.20,.12),(.13,.18),(.115,.9),(.10,.95)],'gris',10); s.lathe([(.10,.9),(.055,h)],'acero',8)
    for sg in((1,-1) if doble else (1,)): s.tube((0,h-.25,0),(sg*arm*.55,h+.28,0),.045,'acero',6); s.tube((sg*arm*.55,h+.28,0),(sg*arm,h+.36,0),.04,'acero',6); s.box((sg*(arm+.22),h+.35,0),(.72,.09,.26),'gris'); s.box((sg*(arm+.24),h+.298,0),(.56,.02,.20),'luz')
    return s.out()
reg('farola',lampara(),[260,90],r=.16,h=8.6,m=160); reg('farola2',lampara(9.2,2.4,True),[340,110],r=.17,h=9.2,m=190)
def semaforo():
    s=P(); s.lathe([(.18,0),(.18,.10),(.11,.16),(.095,3.0),(.075,6.1)],'negro',10); s.tube((0,5.85,0),(4.4,6.15,0),.055,'negro',8,.04)
    def cab(x,y,z,rot=0):
        c,sn=math.cos(rot),math.sin(rot); q=lambda a,b,d:(x+a*c+d*sn,b,z-a*sn+d*c); s.box((x,y,z),(.34,.98,.22),'amarillo',Ry(rot)); s.box(q(0,y,-.02),(.50,1.14,.02),'negro',Ry(rot))
        for k,n in enumerate(('semrojo','semambar','semverde')): s.box(q(0,y+.30-k*.30,.112),(.20,.20,.02),n,Ry(rot)); s.box(q(0,y+.42-k*.30,.18),(.24,.02,.16),'negro',Ry(rot))
    cab(4.2,5.75,.0); cab(2.2,5.62,.0); cab(.0,3.3,.20); s.box((-.0,2.5,.16),(.26,.30,.14),'negro'); s.box((0,2.5,.235),(.18,.20,.01),'peaton'); return s.out()
reg('semaforo',semaforo(),[420,200],r=.17,h=6,m=200)
def parada():
    s=P(); 
    for x in(-1.9,1.9): s.box((x,1.25,-.6),(.09,2.5,.09),'acero')
    s.box((0,2.52,-.05),(4.3,.10,1.7),'gris'); s.box((0,1.30,-.62),(3.7,1.9,.03),'vidrio'); s.box((1.88,1.3,-.05),(.06,1.9,1.1),'azul'); s.box((1.845,1.35,-.05),(.012,1.5,.9),'luzfria'); s.box((-.3,.46,-.40),(2.6,.06,.36),'madera'); [s.box((x,.23,-.40),(.06,.46,.30),'gris') for x in(-1.4,.8)]; s.box((-1.9,2.9,.55),(.05,1.0,.05),'acero'); s.box((-1.9,3.2,.55),(.04,.45,.45),'azul'); return s.out()
reg('parada',parada(),[180,80],r=0,h=2.5,m=0)
def bolardo(): s=P(); s.lathe([(.11,0),(.11,.70),(.13,.72),(.13,.80),(.09,.88),(.0,.90)],'negro',10); s.lathe([(.112,.55),(.112,.63)],'blanco',10); return s.out()
reg('bolardo',bolardo(),[160,50],r=.13,h=.9,m=70)
def cono(): s=P(); s.box((0,.02,0),(.38,.04,.38),'negro'); s.lathe([(.15,.04),(.095,.27)],'naranja',10); s.lathe([(.095,.27),(.07,.42)],'blanco',10); s.lathe([(.07,.42),(.025,.68),(.0,.69)],'naranja',10); return s.out()
reg('cono',cono(),[90,40],r=.18,h=.7,m=2)
def sombrilla(k): 
    s=P(); s.tube((0,0,0),(0,2.35,0),.025,'blanco',6); n=8
    for i in range(n):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; r=1.35; V=[(0,2.45,0),(r*math.sin(a),1.98,r*math.cos(a)),(r*math.sin(b),1.98,r*math.cos(b))]; s.add(V,[(0,1,2),(0,2,1)],k if i%2 else 'lona2')
    s.box((-.95,.24,.2),(.62,.05,1.85),'lona2'); s.box((-.95,.52,-.55),(.62,.05,.75),'lona2',Rx(.75)); [s.box((-.95+x,.11,z),(.04,.22,.04),'madera') for x in(-.26,.26) for z in(-.6,.95)]; return s.out()
for i,k in enumerate(('lona1','lona3','lona4')): reg(f'sombrilla{i}',sombrilla(k),[90,50],r=.1,h=2.3,m=8)
def carrito():
    s=P(); s.box((0,.85,0),(1.7,.75,.85),'acero'); s.box((0,1.25,0),(1.8,.05,.95),'blanco'); [s.tube((x,1.25,z),(x,2.25,z),.02,'acero',5) for x in(-.8,.8) for z in(-.4,.4)]
    for i in range(8): x=-1.05+i*.30; s.add([(x,2.55,0),(x+.30,2.55,0),(x+.30,2.2,.75),(x,2.2,.75)],[(0,2,1),(0,3,2),(0,1,2),(0,2,3)],'lona1' if i%2 else 'lona2'); s.add([(x,2.55,0),(x+.30,2.55,0),(x+.30,2.2,-.75),(x,2.2,-.75)],[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],'lona1' if i%2 else 'lona2')
    [s.lathe([(.0,-.03),(.30,-.03),(.30,.03),(.0,.03)],'caucho',12) for _ in(0,)]; V,T=tube((-.45,.30,.45),(-.45,.30,.50),.30,14); s.add(V,T,'caucho',False); V,T=tube((-.45,.30,-.50),(-.45,.30,-.45),.30,14); s.add(V,T,'caucho',False); s.box((.6,.24,0),(.05,.48,.5),'acero'); s.box((0,.85,.432),(1.3,.45,.01),'amarillo'); s.box((.35,1.4,0),(.5,.25,.4),'acero'); s.box((-.4,1.36,.1),(.6,.16,.4),'vidrio'); return s.out()
reg('carrito',carrito(),[330,110],r=1.0,h=2.4,m=120)
def quiosco():
    s=P(); s.box((0,1.3,0),(2.6,2.6,1.9),'verde'); s.box((0,2.68,0),(3.2,.16,2.5),'negro'); s.box((0,1.55,.96),(2.1,1.3,.02),'crema'); 
    r=np.random.default_rng(4); cs=['rojo','azul','amarillo','blanco','naranja','turquesa','rosa','negro']
    for a in range(9):
        for b in range(4): s.box((-.96+a*.24,1.05+b*.32,.985),(.19,.27,.02),cs[r.integers(8)])
    s.box((0,.88,1.15),(2.3,.06,.45),'madera'); s.box((0,2.45,1.35),(2.7,.04,.9),'lona1',Rx(.25)); s.box((0,2.32,1.0),(1.6,.04,.06),'luz'); return s.out()
reg('quiosco',quiosco(),[520,120],r=0,h=2.7,m=0)
def valla():
    s=P(); s.lathe([(.32,0),(.28,8.0)],'acero',10); s.box((0,10.2,-.18),(10.4,5.4,.25),'gris'); s.box((0,7.35,.55),(10.4,.08,1.1),'acero'); [s.box((x,7.25,1.0),(.5,.12,.2),'luz') for x in(-3.6,-1.2,1.2,3.6)]; s.box((0,8.4,-.35),(1.4,1.2,.3),'acero'); return s.out()
reg('valla',valla(),[140,60],r=.35,h=8,m=0)
def tanque(k,c): s=P(); s.lathe([(.0,0),(.95,0),(.98,.15),(.98,1.25),(.80,1.55),(.30,1.68),(.28,1.80),(.0,1.82)],c,14); s.box((0,-.05,0),(2.2,.12,2.2),'hormigon'); [s.box((x,-.35,z),(.18,.6,.18),'hormigon') for x in(-.9,.9) for z in(-.9,.9)]; return s.out()
reg('tanque1',tanque(1,'tanque'),[200,60],r=0,h=1.8,m=0); reg('tanque2',tanque(2,'tanque2'),[200,60],r=0,h=1.8,m=0)
def clima(): s=P(); s.box((0,.65,0),(2.6,1.2,1.6),'gris'); s.box((0,1.27,0),(2.7,.06,1.7),'acero'); [s.lathe([(.55,0),(.55,.12),(.48,.12),(.48,.02),(.0,.02)],'oscuro',14,(x,1.3,0)) for x in(-.65,.65)]; [s.box((-1.0+k*.22,.65,.805),(.12,.9,.02),'oscuro') for k in range(10)]; s.box((0,.03,0),(2.9,.08,1.9),'hormigon'); return s.out()
reg('clima',clima(),[260,70],r=0,h=1.3,m=0)
def antena(): 
    s=P(); H=12; 
    for a in range(3): t=2*math.pi*a/3; s.tube((.55*math.cos(t),0,.55*math.sin(t)),(.12*math.cos(t),H,.12*math.sin(t)),.035,'rojo',5)
    for k in range(9): y=k*H/9; r=.55-(.43)*y/H; [s.tube((r*math.cos(2*math.pi*a/3),y,r*math.sin(2*math.pi*a/3)),((r-.05)*math.cos(2*math.pi*(a+1)/3),y+H/9,(r-.05)*math.sin(2*math.pi*(a+1)/3)),.016,'blanco',3,cap=False) for a in range(3)]
    s.ell((0,H+.18,0),(.28,.32,.28),'balizar',8,5); [s.box((.35*math.cos(a),H*.8,.35*math.sin(a)),(.12,1.3,.28),'blanco',Ry(-a)) for a in(0,2.1,4.2)]; return s.out()
reg('antena',antena(),[420,120],r=0,h=12,m=0)
def parabolica(): s=P(); s.tube((0,0,0),(0,.8,0),.04,'acero',6); V=[];n=12; V=[(0,0,0)]+[(.55*math.cos(2*math.pi*i/n),.55*math.sin(2*math.pi*i/n),.16) for i in range(n)]; V=np.array(V)@Rx(-.6).T+[0,.95,0]; T=[(0,1+i,1+(i+1)%n) for i in range(n)]; s.add(V,T+[t[::-1] for t in T],'blanco'); s.tube((0,.95,0),(0,1.2,.42),.012,'acero',4); return s.out()
reg('parabolica',parabolica(),[60,30],r=0,h=1.4,m=0)
def senal(k): 
    s=P(); s.tube((0,0,0),(0,2.6,0),.03,'acero',6); n=8 if k==0 else 20; r=.36; f=lambda z,sw,rr: s.add([(0,2.45,z)]+[(rr*math.cos(2*math.pi*(i+.5)/n),2.45+rr*math.sin(2*math.pi*(i+.5)/n),z) for i in range(n)],[(0,1+i,1+(i+1)%n) for i in range(n)] if z>0 else [(0,1+(i+1)%n,1+i) for i in range(n)],sw)
    f(.036,'blanco',r); f(.040,'rojo' if k==0 else 'azul',r*.90); f(-.036,'acero',r); 
    if k==0: s.box((0,2.45,.046),(.40,.10,.004),'blanco')
    else: s.box((0,2.45,.046),(.10,.40,.004),'blanco')
    return s.out()
reg('pare',senal(0),[90,40],r=.06,h=2.6,m=18); reg('senal',senal(1),[110,40],r=.06,h=2.6,m=18)
def fuente():
    s=P(); s.lathe([(4.2,0),(4.2,.62),(4.35,.66),(4.35,.78),(3.95,.78),(3.95,.42),(0,.42)],'piedra',28); s.lathe([(3.94,.60),(.0,.60)],'agua',28); s.lathe([(.75,.3),(.62,.9),(.34,1.3),(.30,1.9),(.50,2.1),(1.75,2.35),(1.85,2.50),(1.70,2.50),(.35,2.32),(.28,3.1),(.42,3.3),(.95,3.45),(1.0,3.55),(.25,3.5),(.16,4.1),(.22,4.3),(.0,4.55)],'piedra',18); return s.out()
reg('fuente',fuente(),[900,240],r=4.3,h=4.5,m=0)
def postecable(): s=P(); s.lathe([(.15,0),(.10,8.8)],'hormigon',8); s.box((0,8.2,0),(1.9,.10,.10),'acero'); [s.lathe([(.03,8.25),(.05,8.32),(.03,8.40)],'blanco',6,(x,0,0)) for x in(-.85,-.4,.4,.85)]; s.lathe([(.26,6.6),(.30,6.7),(.30,7.4),(.26,7.5),(0,7.5)],'gris',10,(.42,0,0)); return s.out()
reg('poste',postecable(),[230,60],r=.15,h=8.8,m=220)
def contenedor(): s=P(); s.box((0,.72,0),(1.9,1.15,1.05),'verde'); s.box((0,1.36,-.05),(1.95,.10,1.15),'negro',Rx(.08)); [s.box((x,.72,.54),(.06,1.1,.05),'verde') for x in(-.7,-.25,.25,.7)]; [s.lathe([(.0,-.03),(.09,-.03),(.09,.03),(0,.03)],'caucho',8,(x,.09,z)) for x in(-.8,.8) for z in(-.4,.4)]; return s.out()
reg('contenedor',contenedor(),[160,60],r=.9,h=1.4,m=180)
if __name__=='__main__':
    raw=OUT+'raw/'; os.makedirs(raw,exist_ok=True); meta=[]
    for q in R:
        V,Nn,U,T=q['V'],q['N'],q['U'],q['T']; n=q['name']; gr=np.array([(-30,0,-30),(30,0,-30),(30,0,30),(-30,0,30)],float); b=BVH(np.concatenate([V,gr]),np.concatenate([T,np.array([(0,2,1),(0,3,2)])+len(V)])); a=b.ao(V+np.array([0,.004,0]),Nn,48,2.0,6e-3) if len(V)<200000 else np.ones(len(V)); V.astype(np.float32).tofile(raw+n+'.p');Nn.astype(np.float32).tofile(raw+n+'.n');U.astype(np.float32).tofile(raw+n+'.u');T.astype(np.uint32).tofile(raw+n+'.t');np.clip(a,.1,1).astype(np.float32).tofile(raw+n+'.a'); meta.append(dict(name=n,tris=q['tris'],r=q['r'],h=q['h'],m=q['m'],box=[*np.round(V.min(0),3).tolist(),*np.round(V.max(0),3).tolist()]))
    json.dump(dict(items=meta,sw=SW,glow=[gx/N,gy/N]),open(raw+'meta.json','w')); Image.fromarray((np.clip(AC,0,1)*255+.5).astype(np.uint8)).save(OUT+'objetos_c.png'); Image.fromarray((np.clip(AN,0,1)*255+.5).astype(np.uint8)).save(OUT+'objetos_n.png'); print(len(R),'props, cells',cell[0])
