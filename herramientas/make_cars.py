import sys, copy; from cars_spec import *
S0=dict(ds=[(.10,.055),(.22,.030),(.34,.012),(.52,.002),(.64,0),(.78,.010),(.90,.030),(1.05,.050)],df=[(.10,.10),(.20,.055),(.32,.012),(.48,0),(.60,.022),(.70,.060),(.80,.12)],dr=[(.10,.10),(.22,.050),(.36,.010),(.50,0),(.62,.018),(.76,.045),(.92,.040),(1.06,.030)])
def lights_police(s,M,GL,IN,both,one,b2,q):
    y=s.roofy(-.25)+.012; V,T=rbox((0,y+.035,-.25),(1.14,.05,.26),.02); one(V,T,'plastic'); 
    for sg,k in((1,'red'),(-1,'blue')): V,T=rbox((sg*.32,y+.092,-.25),(.46,.075,.235),.03); one(V,T,k)
    V,T=rbox((0,y+.092,-.25),(.15,.07,.23),.025); one(V,T,'white')
    x0,yb,k=s.zb; so=lambda z: float(s.plan.s_of_z(z))
    for sd in(1,-1): s.patch(M,so(.78),so(-.92),.50,.74,s.lab['pol'],sd,.004,16,5)
    # push bar
    for x in(-.42,.42): V,T=rbox((x,.50,s.zf+.045),(.05,.44,.05),.015); one(V,T,'plastic')
    for yy in(.36,.62): V,T=tube((-.62,yy,s.zf+.06),(.62,yy,s.zf+.06),.024,8); one(V,T,'plastic')
def sign_taxi(s,M,GL,IN,both,one,b2,q):
    y=s.roofy(-.2)+.01; V,T=rbox((0,y+.085,-.2),(.50,.15,.15),.03); one(V,T,'amber'); V,T=rbox((0,y+.015,-.2),(.54,.03,.20),.01); one(V,T,'plastic')
    for sg in(1,-1): 
        z=-.2+sg*.077; a=.22; V=np.array([(-a,y+.03,z),(a,y+.03,z),(a,y+.145,z),(-a,y+.145,z)]); u0,v0,u1,v1=s.lab['taxi']; U=[(u0,v1),(u1,v1),(u1,v0),(u0,v0)] if sg>0 else [(u1,v1),(u0,v1),(u0,v0),(u1,v0)]; M.add(V,[(0,1,2),(0,2,3)] if sg>0 else [(0,2,1),(0,3,2)],U)
    so=lambda z: float(s.plan.s_of_z(z))
    for sd in(1,-1): s.patch(M,so(.55),so(-.75),.56,.70,s.lab['tel'],sd,.004,14,4)
def wing_sport(s,M,GL,IN,both,one,b2,q):
    z=s.zr+.20; y=float(s.capy(np.array(.0),np.array(z))); xx=np.linspace(-.80,.80,13); P=[]
    prof=[(-.13,.0),(-.09,.016),(.0,.024),(.10,.016),(.14,.004),(.09,-.004),(.0,-.004),(-.09,-.006),(-.13,.0)]
    for x in xx: 
        yy=y+.16-.03*(x/.8)**2
        for a,b in prof: P.append((x,yy+b+ (-a)*.10,z-a))
    T=grid(13,9); P=np.array(P); f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); c=P[T].mean(1)-P.mean(0); T=T if (f*c).sum()>0 else T[:,::-1]; one(P,T,'blackgloss')
    V,T=rbox((.80,y+.135,z),(.022,.13,.28),.008); b2(V,T,'blackgloss'); V,T=rbox((.50,y+.075,z+.01),(.028,.15,.12),.008); b2(V,T,'blackgloss')
    # splitter + diffuser + skirts
    So=np.linspace(0,s.plan.cA*1.5,14); a=s.plan.at(So); n=s.plan.nrm(So); d=s.off(So,np.full(14,.18),a[:,1]); A=a-n*(d-.045)[:,None]; B=a-n*(d+.10)[:,None]; V=np.concatenate([np.stack([A[:,0],0*So+.150,A[:,1]],1),np.stack([B[:,0],0*So+.158,B[:,1]],1),np.stack([A[:,0],0*So+.138,A[:,1]],1)]); T=np.concatenate([grid(2,14),grid(2,14)[:, ::-1]+0]); T=[]; 
    for i in range(13): T+=[(i,i+1,14+i+1),(i,14+i+1,14+i),(i,28+i+1,i+1),(i,28+i,28+i+1)]
    V=np.maximum(V,[[0,0,-9]]); T=np.array(T); f=np.cross(V[T[0][1]]-V[T[0][0]],V[T[0][2]]-V[T[0][0]]); T=T if f[1]>0 else T[:,::-1]; b2(V,T,'blackgloss')
    for x in(.0,.22,.44): V,T=rbox((x,.23,s.zr+.13),(.014,.15,.24),.004); b2(V,T,'plastic')
def rails_suv(s,M,GL,IN,both,one,b2,q):
    x=.60; z0,z1=.20,-1.75
    pts=[(z,float(s.yt(z))+s.rr*.95+(.050 if 0<i<6 else .008)) for i,z in enumerate(np.linspace(z0,z1,7))]
    for i in range(6): V,T=tube((x,pts[i][1]-.012,pts[i][0]),(x,pts[i+1][1]-.012,pts[i+1][0]),.016,6); b2(V,T,'chrome')
def bed_pickup(s,M,GL,IN,both,one,b2,q):
    z0,z1,x=s.p['bed'][0]-.02,s.p['bed'][1]+.02,s.p['bed'][2]; y1=1.10; y0=.72; V=np.array([(-x,y0,z0),(x,y0,z0),(x,y0,z1),(-x,y0,z1)]); one(V,[(0,1,2),(0,2,3)],'bed'); 
    zz=np.linspace(z0,z1,8); V=np.array([(x,y,z) for z in zz for y in(y0,float(s.ye(-1.8))+.03)]); b2(V,grid(8,2),'bed'); V,T=rbox((x-.10,.82,s.zw[1]),(.24,.24,.86),.05); b2(V,T,'bed')
    for z in(z0,z1): V=np.array([(-x,y0,z),(x,y0,z),(x,y1,z),(-x,y1,z)]); one(V,[(0,1,2),(0,2,3)] if z==z1 else [(0,2,1),(0,3,2)],'bed')
    for zz in np.linspace(z0-.1,z1+.1,16): V,T=rbox((0,y0+.006,zz),(x*2,.012,.04),.004); one(V,T,'bed')
    # rail caps + roll bar
    P=[]; 
    for z in np.linspace(z0,z1,8): e=float(s.edgept(s.plan.s_of_z(np.array(z)),78.)[0]); P.append((e,float(s.ye(z))+.022,z))
    for i in range(7): a,b=P[i],P[i+1]; V=np.array([(x-.015,a[1],a[2]),(a[0]+.004,a[1]-.004,a[2]),(b[0]+.004,b[1]-.004,b[2]),(x-.015,b[1],b[2])]); T=[(0,1,2),(0,2,3)]; f=np.cross(V[1]-V[0],V[2]-V[0]); T=T if f[1]>0 else [(0,2,1),(0,3,2)]; b2(V,T,'plastic')
    for p0,p1 in(((.70,1.06,z0-.12),(.62,1.62,z0-.10)),((.62,1.62,z0-.10),(0,1.64,z0-.10)),((.62,1.60,z0-.10),(.72,1.08,z0-.85))): V,T=tube(p0,p1,.034,10); b2(V,T,'plastic')
def bus_extra(s,M,GL,IN,both,one,b2,q):
    for x in(1.42,): V,T=rbox((x,2.05,s.zf-.05),(.10,.42,.20),.03); b2(V,T,'plastic'); V,T=tube((1.15,2.55,s.zf-.25),(1.42,2.25,s.zf-.05),.02,6); b2(V,T,'plastic')
    V,T=rbox((0,3.12,-1.2),(1.7,.22,2.6),.06); one(V,T,'paint')
    z=s.zf-.02; u0,v0,u1,v1=s.lab['ruta']; P,n=s.ghP(np.array(0.),np.array(.93),.02); a=.95; V=np.array([(-a,P[1]-.13,P[2]+.012),(a,P[1]-.13,P[2]+.012),(a,P[1]+.13,P[2]+.012),(-a,P[1]+.13,P[2]+.012)]); M.add(V,[(0,1,2),(0,2,3)],[(u0,v1),(u1,v1),(u1,v0),(u0,v0)])
def van_extra(s,M,GL,IN,both,one,b2,q):
    so=lambda z: float(s.plan.s_of_z(z))
    if 'marca' in s.lab:
        t0,t1=1.44,1.90; n=16
        for sd in(1,-1):
            a=np.linspace(t0,t1,n);b=np.linspace(.18,.66,5);A,B=np.meshgrid(a,b,indexing='ij');P,N=s.ghP(A,B,.006); fu=(A-t0)/(t1-t0); fu=1-fu if sd<0 else fu; u0,v0,u1,v1=s.lab['marca']; U=np.stack([u0+(u1-u0)*fu,v1+(v0-v1)*(B-.18)/.48],-1); T=grid(n,5); P=mirror(P) if sd<0 else P; T=T[:,::-1] if sd<0 else T; M.add(P.reshape(-1,3),T,U.reshape(-1,2))
SED=dict(S0,L=4.74,W=1.86,R=.338,tw=.225,zwf=1.43,zwr=-1.39,edge=[(-2.4,.985),(-2.1,1.02),(-1.5,1.005),(-.8,.965),(.2,.935),(1.0,.925),(1.6,.875),(2.1,.79),(2.4,.715)],sill=[(-2.4,.27),(-1.9,.22),(-1.0,.185),(1.0,.185),(1.9,.205),(2.4,.215)],crease=(.70,-.022,.016),crease2=(.48,0,.014),
  gh=dict(zbf=1.18,zbr=-1.86,ztf=.24,ztr=-1.02,wb=[(-2,.70),(-1.4,.785),(0,.825),(1.0,.80),(1.3,.76)],wt=[(-1.2,.555),(-.6,.59),(0,.59),(.4,.56)],yt=[(-1.3,1.36),(-.9,1.392),(-.35,1.41),(.0,1.405),(.3,1.375)],bbf=.26,btf=.12,bbr=.18,btr=.10,rr=.05,rcrown=[(-1.2,.035),(-.3,.045),(.4,.035)]),
  crown=[(-2.4,.03),(-1.7,.045),(1.0,.075),(1.8,.075),(2.4,.05)],mirz=.80,handles=[(-.05,.80),(-.95,.815)],exhaust=[(.56,.27,.0)],rim=0,plate='CND 58B',platef=.44,plater=.67)
def v(b,**k): d=copy.deepcopy(b); d.update(k); return d
CARS={
 'sedan':(SED,paint_sedan,{}),
 'taxi':(v(SED,rim=4,rimcol=(.20,.20,.21),extra=sign_taxi,plate='TXB 304',chromebelt=False),paint_sedan,dict(taxi=('TAXI',150,44,(20,18,10),(250,205,70),.75),tel=('TAXI  BRAVA · 555 0142',300,34,(18,18,18),(245,190,40),0))),
 'policia':(v(SED,rim=4,rimcol=(.05,.05,.055),extra=lights_police,plate='PBB 011',platef=None,chromebelt=False,hcol='plastic'),paint_sedan,dict(pol=('POLICÍA',330,46,(245,248,250),(12,62,82),0))),
 'compacto':(v(S0,L=4.02,W=1.76,R=.312,tw=.20,zwf=1.24,zwr=-1.27,edge=[(-2.1,1.04),(-1.6,1.03),(-1.0,1.0),(.1,.965),(.8,.95),(1.3,.905),(1.75,.83),(2.05,.755)],sill=[(-2.1,.29),(-1.6,.24),(-.8,.20),(.8,.20),(1.6,.225),(2.05,.235)],crease=(.74,-.03,.010),crease2=(.52,0,.010),df=[(.10,.10),(.22,.05),(.34,.010),(.50,0),(.62,.018),(.74,.055),(.86,.12)],dr=[(.10,.10),(.24,.045),(.38,.008),(.52,0),(.64,.03),(.80,.055),(.95,.07),(1.08,.085)],bowF=.20,rF=.36,
  gh=dict(zbf=1.10,zbr=-1.90,ztf=.24,ztr=-1.52,wb=[(-2,.66),(-1.4,.745),(0,.785),(.9,.765),(1.2,.73)],wt=[(-1.7,.52),(-.8,.575),(0,.58),(.4,.55)],yt=[(-1.8,1.42),(-1.2,1.462),(-.4,1.485),(.0,1.475),(.3,1.44)],bbf=.24,btf=.11,bbr=.12,btr=.08,rr=.05,rcrown=[(-1.6,.03),(-.3,.042),(.4,.03)]),crown=[(-2,.03),(.8,.07),(1.5,.07),(2.05,.045)],mirz=.70,handles=[(-.20,.83),(-.98,.85)],exhaust=[],rim=1,plate='BRS 27K',platef=.55,plater=.77,int=dict(zend=-1.62,rows=[-.98])),paint_hatch,{}),
 'deportivo':(v(S0,L=4.46,W=1.95,R=.345,Ra=.385,tw=.265,side=.085,zwf=1.36,zwr=-1.28,flare=.034,edge=[(-2.3,.865),(-1.8,.905),(-1.3,.895),(-.7,.845),(.1,.800),(.8,.795),(1.36,.800),(1.8,.705),(2.05,.615),(2.3,.54)],sill=[(-2.3,.24),(-1.8,.18),(-.8,.140),(.9,.140),(1.8,.145),(2.3,.150)],crease=(.60,-.05,.016),crease2=(.40,0,.022),ds=[(.10,.07),(.20,.022),(.32,.006),(.48,.012),(.58,.0),(.68,.008),(.80,.035),(.95,.07)],df=[(.08,.10),(.15,.03),(.24,.0),(.36,.010),(.46,.045),(.56,.12),(.70,.24)],dr=[(.10,.12),(.22,.05),(.40,.010),(.55,.0),(.70,.022),(.82,.03),(.95,.06)],bowF=.30,rF=.42,bowR=.14,pw=2.0,er=[(-9,.05),(-1.3,.07),(0,.05),(1.3,.07),(2.3,.04)],wkeys=[(-9,.94),(-2.2,.955),(-1.3,1.0),(-.3,.965),(.6,.955),(1.36,.985),(2.2,.92),(9,.9)],
  gh=dict(zbf=.86,zbr=-1.62,ztf=-.02,ztr=-.70,wb=[(-1.8,.55),(-1.2,.70),(-.4,.79),(.4,.80),(.9,.74)],wt=[(-1.0,.48),(-.4,.555),(.1,.54)],yt=[(-1.1,1.12),(-.6,1.165),(-.2,1.18),(.1,1.165)],bbf=.30,btf=.12,bbr=.22,btr=.10,rr=.045,rcrown=[(-1,.03),(0,.035)]),crown=[(-2.3,.02),(-1.5,.035),(.6,.055),(1.4,.045),(2.2,.035)],mirz=.50,miry=.10,mirw=.19,mirh=.11,handles=[(-.36,.70)],hcol='plastic',exhaust=[(.26,.33,-.03),(.38,.33,-.03)],rim=3,rimcol=(.055,.055,.06),brakecol=(.50,.02,.015),plate='RLP 90X',platef=None,plater=.60,plw=.46,extra=wing_sport,zones=(330,200,390),ymax=1.02,int=dict(floor=.20,zseat=-.36,rows=[],zend=-.85)),paint_sport,{}),
 'camioneta':(v(S0,L=4.72,W=1.95,R=.375,Ra=.435,tw=.245,zwf=1.40,zwr=-1.42,flare=.030,edge=[(-2.4,1.10),(-1.6,1.115),(-.6,1.085),(.4,1.065),(1.1,1.055),(1.7,1.035),(2.1,1.00),(2.4,.965)],sill=[(-2.4,.40),(-1.9,.34),(-1.0,.29),(1.0,.29),(1.9,.32),(2.4,.34)],crease=(.93,-.015,.012),crease2=(.66,0,.012),ds=[(.15,.06),(.30,.03),(.42,.012),(.60,.004),(.78,0),(.92,.006),(1.05,.028),(1.2,.05)],df=[(.15,.12),(.30,.05),(.42,.01),(.56,0),(.72,.012),(.88,.030),(1.0,.055),(1.1,.09)],dr=[(.15,.12),(.32,.05),(.45,.008),(.58,0),(.70,.03),(.88,.04),(1.05,.05),(1.2,.065)],bowF=.17,rF=.26,rR=.24,
  gh=dict(zbf=1.12,zbr=-2.24,ztf=.32,ztr=-1.86,wb=[(-2.3,.74),(-1.6,.81),(0,.865),(1.0,.84),(1.2,.80)],wt=[(-2.0,.60),(-1.0,.655),(0,.66),(.5,.63)],yt=[(-2.1,1.63),(-1.4,1.675),(-.5,1.70),(.1,1.69),(.4,1.655)],bbf=.22,btf=.10,bbr=.12,btr=.08,rr=.055,rcrown=[(-2,.03),(-.5,.045),(.4,.035)]),crown=[(-2.4,.03),(.9,.065),(1.6,.065),(2.3,.045)],mirz=.72,mirw=.23,mirh=.17,handles=[(-.12,.96),(-1.04,.98)],exhaust=[],rim=3,plate='TGR 713',platef=.52,plater=.875,extra=rails_suv,zones=(410,232,290),ymax=1.30,int=dict(floor=.46,sh=.02,zend=-2.0,rows=[-.98,-1.70])),paint_suv,{}),
 'platon':(v(S0,L=5.42,W=2.0,R=.395,Ra=.46,tw=.265,zwf=1.72,zwr=-1.62,flare=.036,edge=[(-2.75,1.135),(-1.0,1.135),(-.4,1.12),(.8,1.105),(1.6,1.10),(2.3,1.075),(2.75,1.03)],sill=[(-2.75,.50),(-2.2,.42),(-1.2,.36),(1.2,.36),(2.2,.40),(2.75,.42)],crease=(.95,-.004,.013),crease2=(.70,0,.014),ds=[(.2,.05),(.36,.03),(.5,.01),(.68,.004),(.86,0),(1.0,.008),(1.12,.028),(1.25,.05)],df=[(.2,.14),(.36,.06),(.50,.012),(.62,0),(.80,.022),(.98,.03),(1.10,.06),(1.2,.1)],dr=[(.2,.12),(.42,.02),(.55,0),(.66,.05),(.80,.055),(1.0,.055),(1.15,.06)],bowF=.14,rF=.22,bowR=.02,rR=.10,
  gh=dict(zbf=1.46,zbr=-.72,ztf=.70,ztr=-.56,wb=[(-.8,.80),(0,.87),(1.2,.86),(1.5,.82)],wt=[(-.7,.62),(0,.67),(.8,.65)],yt=[(-.8,1.735),(-.2,1.765),(.4,1.765),(.8,1.725)],bbf=.22,btf=.10,bbr=.03,btr=.03,rr=.055,rbr=.10,rtr=.08,rcrown=[(-.7,.035),(.8,.035)]),crown=[(-2.8,.0),(-.8,.0),(1.0,.06),(1.8,.06),(2.6,.04)],mirz=1.05,mirw=.25,mirh=.19,handles=[(.30,1.0),(-.50,1.0)],exhaust=[(.70,.42,-.02)],rim=0,rimcol=(.30,.30,.31),plate='MLA 455',platef=.60,plater=.54,bed=(-.86,-2.60,.78),extra=bed_pickup,zones=(400,210,320),ymax=1.32,int=dict(floor=.52,zend=-.62,rows=[-.38],shelf=False,zseat=.42)),paint_pickup,{}),
 'furgon':(v(S0,L=5.12,W=1.98,R=.350,Ra=.41,tw=.225,zwf=1.60,zwr=-1.52,flare=.020,edge=[(-2.6,1.20),(-1.0,1.20),(.6,1.18),(1.3,1.12),(1.9,1.05),(2.3,.985),(2.6,.93)],sill=[(-2.6,.38),(-2.0,.32),(-1.0,.27),(1.0,.27),(2.0,.29),(2.6,.31)],crease=None,crease2=(.62,0,.010),ds=[(.15,.05),(.28,.02),(.42,.006),(.62,0),(.85,.002),(1.0,.010),(1.15,.022),(1.3,.04)],df=[(.15,.12),(.28,.04),(.42,.004),(.55,0),(.70,.03),(.85,.075),(1.0,.14)],dr=[(.15,.08),(.32,.02),(.45,0),(.55,.03),(.9,.032),(1.2,.036)],bowF=.24,rF=.30,bowR=.03,rR=.12,
  gh=dict(zbf=1.98,zbr=-2.50,ztf=.98,ztr=-2.44,wb=[(-2.6,.88),(0,.925),(1.4,.90),(2.0,.84)],wt=[(-2.5,.80),(0,.84),(1.2,.80)],yt=[(-2.6,1.98),(-1.0,2.02),(.2,2.02),(.8,1.985),(1.1,1.93)],bbf=.32,btf=.16,bbr=.03,btr=.03,rr=.08,rbr=.12,rtr=.12,bulge=.035,rcrown=[(-2.5,.03),(1,.04)]),crown=[(-2.6,.0),(1.0,.03),(1.8,.05),(2.5,.045)],mirz=1.42,mirw=.24,mirh=.24,miry=.12,handles=[(.68,1.0),(.30,1.0)],hcol='plastic',exhaust=[],rim=4,rimcol=(.25,.25,.26),plate='ARR 126',platef=.55,plater=.66,extra=van_extra,zones=(400,300,220),ymax=1.36,int=dict(floor=.50,zend=.42,rows=[],shelf=False,zseat=.86,sh=.04)),paint_van,dict(marca=('PANADERÍA LA ESPIGA',420,60,(150,60,20),None,0))),
 'bus':(v(S0,L=9.6,W=2.52,R=.47,Ra=.55,tw=.28,side=.17,zwf=2.75,zwr=-2.45,flare=.012,edge=[(-4.9,1.36),(0,1.36),(4.9,1.36)],sill=[(-4.9,.42),(-3.5,.36),(0,.33),(3.5,.34),(4.9,.36)],crease=None,ds=[(.15,.03),(.35,.012),(.6,0),(1.0,0),(1.3,.004),(1.5,.01)],df=[(.15,.08),(.34,.02),(.5,0),(.7,.0),(1.0,.015),(1.3,.03),(1.5,.05)],dr=[(.15,.06),(.4,.01),(.6,0),(1.4,.02)],bowF=.16,rF=.36,bowR=.05,rR=.22,wkeys=[(-9,.99),(-4.8,.99),(0,1.),(4.8,.985),(9,.98)],
  gh=dict(zbf=4.76,zbr=-4.76,ztf=4.50,ztr=-4.66,wb=[(-5,1.22),(0,1.245),(5,1.22)],wt=[(-5,1.16),(0,1.18),(5,1.15)],yt=[(-5,2.93),(0,2.95),(4,2.95),(5,2.90)],bbf=.17,btf=.15,bbr=.05,btr=.05,rr=.09,rb=.34,rt=.32,rbr=.22,rtr=.22,bulge=.02,rcrown=[(-5,.05),(5,.05)]),crown=[(-5,.0),(5,.0)],mirz=None,handles=[],exhaust=[(.9,.40,-.02)],rim=4,rimcol=(.55,.55,.56),plate='BUS 208',platef=.42,plater=.45,extra=bus_extra,zones=(330,420,150),ymax=1.48,wipers=True,int=dict(floor=.75,sh=.12,zend=-4.5,rows=[2.2,1.2,.2,-.8,-1.8,-2.8,-3.7],shelf=False,zseat=3.6)),paint_bus,dict(ruta=('24 CENTRO · PLAYA',360,48,(255,170,40),(12,10,8),.25))),
}
def make(name):
    p,paint,labs=CARS[name]; c=Car(p); c.miscx=640; t=base_tex(c); c.lab={}
    for k,(s,w,h,fg,bg,e) in labs.items(): 
        h=min(h,c.mh-2)
        if bg is None: # label on body paint: cut to white with ink
            r=text_tex(t,c,s,w,h,fg,(238,236,230),emis=0)
        else: r=text_tex(t,c,s,w,h,fg,bg,emis=e)
        c.lab[k]=r
    paint(c,t); dirt(c,t,p.get('dirt',.35)); A,B,C=finish(t); 
    for n,im in zip('abc',(A,B,C)): Image.fromarray(im).save(f'{OUT}/{name}_{n}.png')
    M,GL,IN=c.build(1.0); W=wheel(c,p.get('rim',0),1.0); W1=wheel(c,p.get('rim',0),.45)
    return c,M,GL,IN,W,W1
def ao(name,c,M,GL,IN,W,W1):
    V,N,U,T,G=M.out(); VI,NI,UI,TI,_=IN.out(); wv=[];wt=[];o=0; Vw,Nw,Uw,Tw,_=W1.out()
    for zw in c.zw:
        for sg in(1,-1): q=Vw.copy(); q[:,0]=q[:,0]+c.W-p_track(c); q=q if sg>0 else q*[-1,1,1]; q=q+[0,c.R,zw]; wv.append(q); wt.append(Tw+o); o+=len(q)
    gr=np.array([(-30,0,-30),(30,0,-30),(30,0,30),(-30,0,30)],float); AV=np.concatenate([V]+wv+[gr]); n=len(V); AT=np.concatenate([T]+[a+n for a in wt]+[np.array([(0,2,1),(0,3,2)])+n+o]); b=BVH(AV,AT); a=b.ao(V,N,96,1.6,4e-3); b2=BVH(np.concatenate([V,VI]),np.concatenate([T,TI+n])); ai=b2.ao(VI,NI,96,1e9,4e-3); bw=BVH(np.concatenate([W.out()[0]]),W.out()[3]); aw=bw.ao(W.out()[0],W.out()[1],64,.5,3e-3); aw1=bw.ao(Vw,Nw,64,.5,6e-3); return np.clip(a,0,1),np.clip(ai*1.3,.06,1),aw,aw1
def p_track(c): return c.p.get('tin',.115)
if __name__=='__main__':
    names=sys.argv[1:] or list(CARS); R=OUT+'/raw'; os.makedirs(R,exist_ok=True)
    for nm in names:
        c,M,GL,IN,W,W1=make(nm); a,ai,aw,aw1=ao(nm,c,M,GL,IN,W,W1); mt={}
        for k,m,x in(('b',M,a),('g',GL,None),('i',IN,ai),('w',W,aw),('v',W1,aw1)):
            V,N,U,T,G=m.out(); V.astype(np.float32).tofile(f'{R}/{nm}.{k}.p');N.astype(np.float32).tofile(f'{R}/{nm}.{k}.n');U.astype(np.float32).tofile(f'{R}/{nm}.{k}.u');T.astype(np.uint32).tofile(f'{R}/{nm}.{k}.t');(np.ones(len(V)) if x is None else x).astype(np.float32).tofile(f'{R}/{nm}.{k}.a'); mt[k]=(len(V),len(T))
        p=c.p; ys=float(c.ye(0.)); json.dump(dict(name=nm,L=p['L'],W=p['W'],H=float(M.out()[0][:,1].max()),R=p['R'],zf=p['zwf'],zr=p['zwr'],track=c.W-p_track(c),seat=[.37,p.get('int',{}).get('floor',.30)+.30+p.get('int',{}).get('sh',0),p.get('int',{}).get('zseat',p['gh']['zbf']-.30-.98)],wheelc=[.37,ys-.10,p['gh']['zbf']-.60],counts=mt),open(f'{R}/{nm}.json','w')); print(nm,mt,'S',round(c.S,2),'GS',round(c.GS,2),'px/m',round(c.zb[2]))
