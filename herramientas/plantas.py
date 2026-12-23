# Street-level strips (20 m x 5 m each, four per sheet), shop signs and adverts. All names are invented.
from facades import *
from PIL import ImageDraw, ImageFont, ImageFilter
B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; C='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'; SE='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def interior(f,m,x,y,w,h,kind):
    """lit shop interior seen through the glass"""
    c=np.zeros_like(f.c); g=np.clip((f.Y-y)/h,0,1); base={'pan':(.30,.20,.10),'far':(.22,.27,.28),'cafe':(.26,.15,.08),'ropa':(.24,.21,.20),'super':(.24,.25,.22),'oficina':(.12,.13,.14),'banco':(.13,.15,.17)}[kind]; c[:]=np.array(base)*(.35+.65*g[...,None]); 
    n=max(2,int(w/.55))
    r=np.random.default_rng(int(x*100+y*7)+len(kind))
    for k in range(3 if kind not in('oficina','banco') else 0):
        yy=y+.35+k*.55; mm=((f.Y>yy)&(f.Y<yy+.05)&(f.X>x+.1)&(f.X<x+w-.1)); c[mm]=np.array(base)*.5
        for i in range(n*3):
            xx=x+.12+i*(w-.24)/(n*3); hh=r.uniform(.15,.40); col=np.array([r.uniform(.05,.5),r.uniform(.05,.42),r.uniform(.04,.36)]); mm=((f.Y>yy+.05)&(f.Y<yy+.05+hh)&(f.X>xx)&(f.X<xx+(w-.24)/(n*3)*.82)); c[mm]=col*.55
    lamps=((np.abs(((f.X-x)/(w/max(2,round(w/1.4)))%1)-.5)<.10)&(np.abs(f.Y-(y+h-.32))<.035)); c[lamps]=np.array([.9,.85,.7]); c*=.55; c=cv2.GaussianBlur(c,(0,0),1.1); f.c=f.c*(1-m[...,None])+c*m[...,None]; f.r=f.r*(1-m)+.05*m; f.n=f.n*(1-m[...,None])
def vitrina(f,x,y,w,h,kind,fr=(.06,.06,.065),n=2,door=None,ft=.06):
    f.rect(x-.03,y-.03,w+.06,h+.06,(.04,.04,.04),z=-.12); f.rect(x,y,w,h,fr,r=.4,z=-.06); pw=(w-ft*(n+1))/n
    for i in range(n):
        X=x+ft+i*(pw+ft); d=door is not None and i==door; parts=[(y+ft,h-2*ft)] if not d else [(y+ft,2.15),(y+2.15+2*ft,h-2.15-3*ft)]
        for yy,hh in parts:
            if hh<=0.05: continue
            m=f.cov(lambda c:(c.rectangle(X,yy,pw,hh),c.fill())); interior(f,m,x,y,w,h,kind); f.h=f.h*(1-m)-.12*m
        if d: f.rect(X+pw-.12,y+.95,.035,.5,(.6,.6,.6),r=.25,z=-.03); f.line([(X+pw/2,y+ft),(X+pw/2,y+2.2)],.05,fr,r=.4,z=-.05)
def cortina(f,x,y,w,h,col=(.42,.43,.43),graf=0):
    f.rect(x-.06,y,w+.12,h+.06,(.10,.10,.10),z=-.10); m=f.rect(x,y,w,h,col,r=.55,z=-.08); s=np.sin((f.Y-y)*2*math.pi/.105); f.h+=m*s*.018; f.c*=(1-m*(.18-.18*s))[...,None]
    if graf:
        r=np.random.default_rng(graf); 
        for k in range(5): 
            col=[(.75,.10,.25),(.10,.45,.75),(.85,.65,.05),(.12,.55,.30),(.02,.02,.02),(.55,.15,.60)][r.integers(6)]; a=x+w*r.uniform(.1,.4); p=[(a,y+h*r.uniform(.3,.7))]; 
            for j in range(9): p.append((p[-1][0]+w*r.uniform(.02,.13),y+h*r.uniform(.22,.78)))
            def dr(c,p=p):
                c.set_line_width(.11); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(*p[0]); 
                for i in range(1,len(p)-1,2): c.curve_to(*p[i],*p[i],*p[i+1])
                c.stroke()
            mm=f.cov(dr)*m; f.c=f.c*(1-mm[...,None]*.85)+np.array(col)*mm[...,None]*.85
def tira(wall,**k): f=Fac(1024,256,20.,5.); f.wall(wall,k.pop('tile',2.5),k.pop('tint',(1,1,1)),k.pop('bright',.9)); return f
def base_z(f,col=(.20,.20,.20),h=.45): f.rect(0,0,20,h,col,r=.7,z=.04); f.dirt=np.maximum(f.dirt,np.clip(1-f.Y/.9,0,1)*.55*(.5+.5*cv2.resize(rng.random((4,90)).astype(np.float32),(f.W,f.H))))
def t_tiendas():
    f=tira('PaintedPlaster017',tint=(.95,.92,.86)); base_z(f)
    for i,(k,fr) in enumerate((('pan',(.12,.055,.025)),('far',(.62,.63,.62)),('ropa',(.05,.05,.055)),('super',(.04,.16,.12)))):
        x=i*5; f.rect(x+.12,3.42,4.76,.95,(.09,.09,.10) if i%2 else (.30,.29,.27),r=.5,z=.07); vitrina(f,x+.35,.12,4.3,3.05,k,fr,3,(1,2,0,1)[i]); f.rect(x-.11,0,.22,5,(.52,.50,.46),r=.8,z=.05)
    f.rect(0,4.62,20,.24,(.55,.54,.51),r=.8,z=.16); return f
def t_cortinas():
    f=tira('concrete_wall_008',tint=(1,1,1),bright=1.1); base_z(f)
    for i in range(4):
        x=i*5; f.rect(x+.12,3.42,4.76,.95,(.24,.23,.21),r=.6,z=.05)
        if i in(0,3): cortina(f,x+.4,.05,4.2,3.1,[(.40,.42,.43),0,0,(.10,.22,.30)][i],[7,0,0,19][i])
        elif i==1: vitrina(f,x+.4,.12,2.6,3.0,'super',(.45,.46,.47),2,1); cortina(f,x+3.3,.05,1.4,3.05,(.30,.12,.09))
        else: vitrina(f,x+.35,.12,4.3,3.0,'far',(.07,.07,.08),4,2)
        f.rect(x-.10,0,.20,5,(.42,.41,.38),r=.85,z=.04)
    f.rect(0,4.62,20,.24,(.45,.44,.42),r=.8,z=.14); return f
def t_cafe():
    f=tira('brick_wall_10',tile=2.0,tint=(1.1,1,.95),bright=1.2); base_z(f,(.12,.12,.12),.35)
    for i in range(4):
        x=i*5; k=('cafe','cafe','pan','cafe')[i]; f.rect(x+.25,3.38,4.5,.90,(.04,.075,.06) if i<2 else (.14,.06,.03),r=.4,z=.07); vitrina(f,x+.45,.10,4.1,3.1,k,(.09,.045,.022),4,(1,3,0,2)[i],.075)
    f.rect(0,4.55,20,.3,(.50,.48,.44),r=.8,z=.18); return f
def t_super():
    f=tira('concrete_wall_008',bright=1.5); base_z(f,(.25,.25,.25),.3); f.rect(0,3.45,20,1.05,(.55,.56,.57),r=.35,z=.10)
    for i in range(4): vitrina(f,i*5+.12,.12,4.76,3.2,('super','super','ropa','super')[i],(.42,.43,.44),4,1 if i in(1,2) else None,.05)
    f.rect(0,4.7,20,.2,(.35,.35,.35),r=.7,z=.12); return f
def t_lobby():
    f=tira('concrete_wall_008',bright=.75,tint=(.95,.97,1.05)); f.r=np.clip(f.r-.35,.2,1); base_z(f,(.07,.07,.075),.5)
    for i in range(4):
        x=i*5; f.rect(x-.35,0,.70,5,(.13,.13,.14),r=.25,z=.18); vitrina(f,x+.45,.06,4.1,4.35,'oficina',(.30,.31,.32),4,1 if i%2 else None,.05)
    f.rect(0,4.55,20,.40,(.16,.165,.17),r=.3,z=.22); return f
def t_portal():
    f=tira('PaintedPlaster017',tint=(.92,.89,.84)); base_z(f,(.30,.29,.27),.7)
    for i in range(4):
        x=i*5
        if i in(0,2): f.rect(x+1.2,0,2.6,3.1,(.60,.59,.56),r=.7,z=.05); f.rect(x+1.45,.05,2.1,2.8,(.05,.05,.055),r=.4,z=-.18); vitrina(f,x+1.5,.05,2.0,2.75,'oficina',(.11,.05,.025) if i else (.2,.2,.21),2,1)
        elif i==1: cortina(f,x+.7,.02,3.6,2.75,(.28,.27,.25)); f.rect(x+.5,2.82,4.0,.2,(.5,.49,.46),r=.8,z=.08)
        else:
            for xx in(.6,2.9): f.window(x+xx,1.25,1.5,1.55,(.70,.70,.68),.05,.12,'persiana',1); f.lines([((x+xx+.1*q,1.2),(x+xx+.1*q,2.85)) for q in range(16)],.018,(.03,.03,.03),r=.5,z=.03)
        f.rect(x-.06,0,.12,5,(.45,.44,.41),r=.8,z=.03)
    f.rect(0,4.62,20,.24,(.55,.54,.51),r=.8,z=.14); return f
def t_banco():
    f=tira('slab_tiles',tile=2.5,bright=1.25,tint=(1.05,1,.93)); base_z(f,(.16,.155,.15),.6)
    for i in range(4): x=i*5; f.rect(x+.55,.55,3.9,3.6,(.50,.48,.45),r=.6,z=.06); vitrina(f,x+.75,.12 if i==1 else .7,3.5,4.0 if i==1 else 3.3,'banco',(.10,.085,.05),3,1 if i==1 else None,.07)
    f.rect(0,4.55,20,.4,(.52,.50,.46),r=.7,z=.24); return f
def t_hotel():
    f=tira('white_stucco',bright=1.0); base_z(f,(.28,.26,.24),.4)
    for i in range(4): x=i*5; vitrina(f,x+.5,.06,4.0,3.7,'cafe' if i%2 else 'oficina',(.40,.36,.28),3,1 if i in(1,2) else None,.05); f.rect(x-.30,0,.60,5,(.85,.84,.81),r=.6,z=.28)
    f.rect(0,4.2,20,.75,(.84,.83,.80),r=.6,z=.32); return f
def t_colonial():
    f=tira('PaintedPlaster017',tint=(1,1,1),bright=.95); f.rect(0,0,20,.85,(.34,.22,.15),r=.8,z=.03); w=(.10,.052,.028)
    for i in range(5):
        x=i*4+.0
        if i%2==0: f.arch(x+1.05,0,1.9,3.55,(.86,.85,.82),r=.8,z=.06); f.arch(x+1.22,0,1.56,3.35,w,r=.6,z=-.10); f.line([(x+2.0,0),(x+2.0,3.2)],.03,(.02,.01,.006),r=.7,z=-.13); [f.rect(x+1.32+a*.76,.25+b*1.05,.58,.85,(.075,.038,.02),r=.55,z=-.13) for a in(0,1) for b in(0,1,2) if b<2 or True]
        else: f.rect(x+.95,.75,2.1,2.75,(.86,.85,.82),r=.8,z=.06); f.window(x+1.15,.95,1.7,2.35,w,.07,.10,'cortina' if i==1 else None,1,.72,False); f.lines([((x+1.2+.12*q,.92),(x+1.2+.12*q,3.35)) for q in range(14)],.024,(.02,.02,.02),r=.5,z=.16); f.rect(x+1.05,.80,1.9,.10,(.8,.79,.76),r=.8,z=.2); f.rect(x+1.05,3.33,1.9,.08,(.05,.03,.02),r=.7,z=.18)
    f.rect(0,4.70,20,.2,(.86,.85,.82),r=.8,z=.12); f.dirt=np.maximum(f.dirt,np.clip(1-f.Y/1.0,0,1)*.4); return f
def t_colotienda():
    f=tira('PaintedPlaster017',bright=.95); f.rect(0,0,20,.6,(.34,.22,.15),r=.8,z=.03)
    for i in range(4): x=i*5; f.arch(x+.45,0,4.1,4.15,(.86,.85,.82),r=.8,z=.06); m=f.arch(x+.70,.05,3.6,3.9,(.09,.045,.025),r=.6,z=-.12); vitrina(f,x+.95,.08,3.1,2.55,('pan','ropa','cafe','super')[i],(.10,.05,.026),3,1,.07)
    f.rect(0,4.70,20,.2,(.86,.85,.82),r=.8,z=.12); return f
def t_bodega():
    f=tira('concrete_wall_005',tile=4.,bright=1.4); base_z(f,(.30,.29,.26),.3)
    for i in range(4):
        x=i*5
        if i!=2: cortina(f,x+.5,.02,4.0,4.2,[(.38,.40,.41),(.05,.18,.30),0,(.45,.16,.07)][i]); f.lines([((x+.5+.5*k,.02),(x+.75+.5*k,.32)) for k in range(8)],.13,(.75,.55,.04),r=.6,k=.7)
        else: f.rect(x+.9,0,1.1,2.25,(.10,.14,.16),r=.5,z=-.06); f.window(x+2.7,1.4,1.6,1.1,(.3,.3,.3),.05,.08,'luz',1); f.rect(x+1.1,2.6,.7,.14,(.6,.6,.58),r=.4,z=.2)
        f.rect(x-.14,0,.28,5,(.36,.36,.35),r=.8,z=.10)
    return f
def t_muro():
    f=tira('concrete_wall_005',tile=4.,bright=1.2); base_z(f,(.25,.24,.22),.3); m=np.ones_like(f.h); 
    for g in(3,8,12): 
        t=Fac(1024,256,20.,5.); t.c=f.c.copy(); 
    cortina(f,2.0,.02,2.6,2.7,(.33,.34,.34),5); f.rect(7.2,.0,1.05,2.2,(.16,.20,.21),r=.55,z=-.07); f.rect(10.2,2.9,1.3,.8,(.05,.05,.05),r=.7,z=-.06); f.lines([((10.2,2.95+k*.1),(11.5,2.95+k*.1)) for k in range(8)],.03,(.4,.4,.38),z=.02); f.lines([((13.4,0),(13.4,5)),((13.6,0),(13.6,5))],.09,(.35,.36,.36),r=.4,z=.12); cortina(f,15.6,.02,2.6,2.7,(.20,.24,.27),14); f.dirt=np.maximum(f.dirt,np.clip(1-f.Y/1.6,0,1)*.6); return f
def hoja(name,fs):
    a=[x() for x in fs]; [x.finish('_t',.9,.06) or None for x in a[:0]]; cs=[];ns=[]
    for x in a: x.finish('_t',.9,.06); cs.append(np.asarray(Image.open(OUT+'_t_c.png'))); ns.append(np.asarray(Image.open(OUT+'_t_n.png')))
    c=np.concatenate(cs[::-1]); n=np.concatenate(ns[::-1]); Image.fromarray(c).save(OUT+name+'_c.png'); Image.fromarray(n).save(OUT+name+'_n.png'); return c
# ------------------------------------------------------------------ signs
S=[('PANADERÍA LA ESPIGA','#7a2e12','#fff1cf',SE),('FARMACIA SOL','#0f7a4d','#ffffff',B),('CAFÉ BRAVO','#1f2b22','#f0c36a',SE),('MODA BAHÍA','#141416','#f5f2ee',C),('SÚPER MAREA','#c81f2d','#ffffff',B),('FERRETERÍA EL TORNILLO','#0f4c86','#ffd23f',C),('BARBERÍA DON NICO','#1c1c20','#e8e4da',SE),('LIBRERÍA ALBA','#3b2a5a','#f3e9ff',SE),
 ('AREPAS DOÑA ROSA','#e2a11d','#2a1405',B),('CELULARES 24H','#10131a','#46d0ff',B),('ÓPTICA CLARA','#ffffff','#1464a5',C),('LAVANDERÍA ESPUMA','#1b87b8','#ffffff',C),('HELADOS GLACIAR','#ff6f91','#fffaf0',B),('PIZZA NONNA','#a81e1e','#fff3d6',SE),('GIMNASIO TITÁN','#0e0e10','#ff7a1a',B),('BANCO COSTERO','#0c2f4f','#d9b25a',SE),
 ('HOTEL MIRAMAR','#f4efe4','#8a5a1c',SE),('RADIO MAREA 97.3','#2a0f3f','#ff5fa8',B),('PESCADERÍA EL PUERTO','#0c5a6b','#e9fbff',C),('JOYERÍA AURORA','#1a1410','#e9c777',SE),('TALLER DON CHUCHO','#252a2e','#ff9d2e',B),('MERCADO CENTRAL','#2f6b2a','#fff7dd',B),('DISCO NEÓN','#0a0512','#ff39c8',B),('JUGOS TROPICAL','#f08a1c','#fffbe8',B),
 ('TATUAJES TINTA','#101010','#ffffff',SE),('ROPA USADA CHÉVERE','#d9d2c4','#a02c5a',C),('MUEBLES ROBLE','#5b3a1e','#f7ead3',SE),('AUTOPARTES MULA','#8e1b16','#f4f4f4',B),('CLÍNICA SANTA LUZ','#ffffff','#0f7f8d',B),('TEATRO BAHÍA','#4a0f14','#f7d489',SE),('VETERINARIA HUELLAS','#3f7f5c','#ffffff',C),('SEGUROS FARO','#e9eef2','#123a5e',B)]
def signs():
    im=Image.new('RGB',(2048,2048),(20,20,22)); 
    for i,(t,bg,fg,fn) in enumerate(S):
        w,h=512,128; a=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(a); r=np.random.default_rng(i); st=i%4
        if st==1: d.rectangle([8,8,w-9,h-9],outline=fg,width=4)
        if st==2: d.rectangle([0,h-16,w,h],fill=fg)
        if st==3: d.ellipse([14,24,94,104],fill=fg); d.ellipse([30,40,78,88],fill=bg)
        x0=106 if st==3 else 22; z=84
        while z>18:
            f=ImageFont.truetype(fn,z); b=f.getbbox(t)
            if b[2]-b[0]<w-x0-22 and b[3]-b[1]<h-34: break
            z-=2
        d.text((x0+(w-x0-22-(b[2]-b[0]))/2-b[0],(h-(b[3]-b[1]))/2-b[1]-(6 if st==2 else 0)),t,font=f,fill=fg); im.paste(a,((i%4)*512,(i//4)*128))
    # adverts 1024x512
    def grad(c0,c1,w=1024,h=512): t=np.linspace(0,1,h)[:,None,None]; a=np.array([int(c0[i:i+2],16) for i in(1,3,5)]);b=np.array([int(c1[i:i+2],16) for i in(1,3,5)]); return Image.fromarray((a*(1-t)+b*t).repeat(w,1).astype(np.uint8))
    def txt(d,xy,s,z,fn,fill,anchor='la'): d.text(xy,s,font=ImageFont.truetype(fn,z),fill=fill,anchor=anchor)
    A=[]
    a=grad('#ff8a3c','#6a1b5d'); d=ImageDraw.Draw(a); d.ellipse([600,60,960,420],fill='#ffd873'); 
    for k in range(6): d.rectangle([560,250+k*28,1000,250+k*28+10+k],fill=(150-k*8,50,95))
    txt(d,(50,90),'RADIO',90,B,'#fff4e0'); txt(d,(50,185),'MAREA',130,B,'#ffffff'); txt(d,(54,335),'97.3 · la ciudad suena así',36,C,'#ffe2c4'); A.append(a)
    a=grad('#0f2027','#2c5364'); d=ImageDraw.Draw(a); 
    if os.path.exists('/tmp/anuncio_carro.png'): c=Image.open('/tmp/anuncio_carro.png').convert('RGBA'); a.paste(c,(390,90),c)
    txt(d,(46,60),'RELÁMPAGO',92,B,'#ffffff'); txt(d,(50,170),'Nació para la avenida.',38,SE,'#ffcf6b'); txt(d,(50,440),'CONCESIONARIO BRAVO MOTOR',28,C,'#cfe3ea'); A.append(a)
    a=grad('#f6c945','#f29b1d'); d=ImageDraw.Draw(a); d.ellipse([640,70,980,410],fill='#7a3b10'); d.ellipse([675,105,945,375],fill='#3b1a08'); 
    for k in range(3): d.arc([740+k*50,0,790+k*50,90],90,270,fill='#fff6df',width=8)
    txt(d,(46,80),'CAFÉ',110,SE,'#3b1a08'); txt(d,(46,200),'BRAVO',150,SE,'#3b1a08'); txt(d,(50,400),'Tostado en la bahía',42,C,'#5b2c0d'); A.append(a)
    a=grad('#0a3d62','#38ada9'); d=ImageDraw.Draw(a); d.polygon([(760,60),(830,60),(850,400),(740,400)],fill='#f7f7f2'); [d.rectangle([752-k,140+k*90,838+k,180+k*90],fill='#d64541') for k in range(3)]; d.polygon([(745,60),(845,60),(795,15)],fill='#d64541'); d.polygon([(830,80),(1024,20),(1024,170),(830,100)],fill='#f9e79f'); txt(d,(46,110),'SEGUROS FARO',78,B,'#ffffff'); txt(d,(50,220),'Siempre hay una luz.',46,SE,'#d1f2eb'); A.append(a)
    for i,a in enumerate(A): im.paste(a,((i%2)*1024,1024+(i//2)*512))
    im.save(OUT+'letreros.png'); return im
if __name__=='__main__':
    c1=hoja('p_tiendas',[t_tiendas,t_cortinas,t_cafe,t_super]); c2=hoja('p_edificios',[t_lobby,t_portal,t_banco,t_hotel]); c3=hoja('p_barrio',[t_colonial,t_colotienda,t_bodega,t_muro]); s=signs()
    Image.fromarray(np.concatenate([c1,c2,c3],1)).resize((1800,600)).save('/tmp/pl.jpg'); s.resize((1100,1100)).save('/tmp/sg.jpg')
