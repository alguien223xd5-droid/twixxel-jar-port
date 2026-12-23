import sys, json, math; from build_cars import *
from PIL import Image, ImageDraw, ImageFont
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def base_tex(c):
    p=c.p; t=Tex(); s=t.sf; bh,gh,th=c.bh,c.gh,c.th; t.px=c.zb[2]
    t.fillrect(0,0,TW,c.zmy,r=1.,g=1.,b=1.,paint=1.,rough=.30)
    t.fillrect(0,c.zmy,TW,TH,r=.03,g=.03,b=.03,paint=0,rough=.8)
    col=dict(paint=((1,1,1),1,.30,0),plastic=((.022,.022,.024),0,.62,0),interior=((.035,.034,.034),0,.85,0),seat=((.05,.048,.047),0,.9,0),chrome=((.62,.63,.65),0,.14,1),rubber=((.018,.018,.018),0,.9,0),mirror=((.75,.77,.8),0,.04,1),red=((.45,.012,.01),0,.18,0),amber=((.75,.22,.02),0,.2,0),under=((.012,.012,.012),0,.95,0),white=((.85,.85,.85),0,.25,0),rim=(p.get('rimcol',(.45,.46,.48)),0,.26,1),rimdark=((.05,.05,.055),0,.35,.8),disc=((.16,.16,.165),0,.42,1),blackgloss=((.012,.012,.014),0,.10,0),bed=((.03,.03,.03),0,.8,0),blue=((.02,.10,.75),0,.15,0),beige=((.36,.28,.20),0,.8,0),brake=(p.get('brakecol',(.10,.10,.11)),0,.5,.3),tyreside=((.02,.02,.02),0,.85,0))
    e={'red':1.0,'blue':1.0,'amber':.75,'white':1.0}
    for i,k in enumerate(SWN):
        a,b,r,m=col[k]; x=(i%32)*30; t.fillrect(x,TH-32,x+30,TH,r=a[0],g=a[1],b=a[2],paint=b,rough=r,metal=m,emis=e.get(k,0) if getattr(p.get('extra'),'__name__','') in ('lights_police','sign_taxi') else 0)
    # tyre strip: x 0..256 , 60px tall : sidewall | tread | sidewall
    x0,y0=c.miscx,c.zmy+4; h=max(20,TH-32-y0-6); c.tyreuv=((x0+1)/TW,(y0+1)/TH,(x0+255)/TW,(y0+h-1)/TH); t.fillrect(x0,y0,x0+256,y0+h,r=.020,g=.020,b=.021,rough=.88); yy=np.arange(h)/h; X=np.arange(256)
    H=np.zeros((h,256),np.float32); tr=(yy>.36)&(yy<.64); 
    for i in range(h):
        if tr[i]: v=(yy[i]-.5); g=((X/16.+abs(v)*18)%1<.22)|(abs(abs(v)-.045)<.010)|(abs(abs(v)-.105)<.008); H[i]=-g.astype(float)*.008
        else: v=yy[i] if yy[i]<.5 else 1-yy[i]; H[i]=.002*(abs(v-.10)<.012)+.002*(abs(v-.20)<.02)*((X//6)%3>0)+.003*(abs(v-.30)<.012)
    t.base['h'][y0:y0+h,x0:x0+256]=H; t.base['r'][y0:y0+h,x0:x0+256]*=np.where(H<-.004,.35,1); t.base['g'][y0:y0+h,x0:x0+256]*=np.where(H<-.004,.35,1); t.base['b'][y0:y0+h,x0:x0+256]*=np.where(H<-.004,.35,1)
    # flat rim picture for far wheels
    cx,cy,rr=c.miscx+300,y0+h//2,h//2-1; c.rimuv=(cx/TW,cy/TH,rr/TW); A,B=np.meshgrid(np.arange(TW),np.arange(y0,y0+h)); d=np.hypot(A-cx,B-cy)/rr; an=np.arctan2(A-cx,-(B-cy)); N=[5,10,5,6,8][p.get('rim',0)]; sp=(np.abs(((an*N/(2*math.pi))%1)-.5)>.5-.17)|(d<.25)|(d>.92); mk=(d<=1); rc=p.get('rimcol',(.45,.46,.48))
    for k,v in zip('rgb',rc): z=t.base[k][y0:y0+h]; z[mk]=np.where(sp,v,.02)[mk]
    t.base['rough'][y0:y0+h][mk]=.35; t.base['metal'][y0:y0+h][mk]=(sp*.9)[mk]
    # plates
    im=Image.new('RGB',(210,56),(238,196,40) if p.get('plate_y',True) else (240,240,240)); dr=ImageDraw.Draw(im); f=ImageFont.truetype(BOLD,34); f2=ImageFont.truetype(BOLD,9); tx=p.get('plate','BHB 27K'); w=dr.textlength(tx,font=f); dr.text(((210-w)/2,2),tx,font=f,fill=(16,16,18)); w=dr.textlength('BAHÍA BRAVA',font=f2); dr.text(((210-w)/2,43),'BAHÍA BRAVA',font=f2,fill=(16,16,18)); dr.rectangle([1,1,208,54],outline=(16,16,18),width=2)
    x,y=c.miscx+380,y0+max(0,(h-56)//2); a=np.asarray(im).astype(np.float32)/255.; a=a**2.2; a=a[:min(56,h)]
    for k in range(3): t.base['rgb'[k]][y:y+a.shape[0],x:x+210]=a[...,k]
    t.base['rough'][y:y+56,x:x+210]=.4; t.base['emis'][y:y+56,x:x+210]=0; c.plate=(x/TW,y/TH,(x+210)/TW,(y+a.shape[0])/TH); c.freex=c.miscx+620; c.my=y0; c.mh=h
    return t
def text_tex(t,c,s,w,h,fg,bg=None,font=BOLD,emis=0,rough=.35):
    """paint a text label into the spare atlas area, returns uv rect"""
    im=Image.new('RGB',(w,h),bg or (0,0,0)); d=ImageDraw.Draw(im); z=h; 
    while z>6:
        f=ImageFont.truetype(font,z); b=f.getbbox(s)
        if b[2]-b[0]<=w-6 and b[3]-b[1]<=h-4: break
        z-=1
    d.text(((w-(b[2]-b[0]))/2-b[0],(h-(b[3]-b[1]))/2-b[1]),s,font=f,fill=fg); a=(np.asarray(im).astype(np.float32)/255.)**2.2; x,y=c.freex,c.my; c.freex+=w+6
    for k in range(3): t.base['rgb'[k]][y:y+h,x:x+w]=a[...,k]
    t.base['paint'][y:y+h,x:x+w]=0;t.base['rough'][y:y+h,x:x+w]=rough;t.base['emis'][y:y+h,x:x+w]=emis; return (x/TW,y/TH,(x+w)/TW,(y+h)/TH)
def lamp_front(c,t,pts,lens,drl=None,r=.02):
    t.poly(pts,r+.004,rgb=(.01,.01,.012),paint=0,rough=.25); q=t.cov(lambda k:rpoly(k,pts,r)); t.put(q,rgb=(.045,.047,.052),paint=0,rough=.06,metal=.0)
    if drl: t.line(drl,.016,0,False,True,rgb=(.80,.82,.86),rough=.1,emis=.25)
    for(x,y,rr) in lens:
        t.circ(x,y,rr*1.18,rgb=(.30,.31,.33),metal=1,rough=.12,paint=0); t.circ(x,y,rr,rgb=(.10,.11,.12),metal=.4,rough=.05,paint=0); t.circ(x,y,rr*.80,rgb=(.62,.66,.72),metal=.0,rough=.04,emis=.25); t.circ(x-rr*.2,y+rr*.25,rr*.28,rgb=(.95,.97,1.),rough=.03)
def lamp_rear(c,t,pts,r=.02,bars=None,ind=None):
    t.poly(pts,r+.004,rgb=(.01,.01,.012),paint=0,rough=.3); t.poly(pts,r,rgb=(.34,.010,.010),paint=0,rough=.08,emis=.5)
    if bars:
        for b in bars: t.line(b,.014,0,False,True,rgb=(.75,.03,.025),rough=.1,emis=.5)
    if ind: t.poly(ind,r*.6,rgb=(.55,.17,.03),paint=0,rough=.1,emis=.75)
def grille(c,t,pts,r=.03,kind='slats',rim=True,col=(.015,.015,.017)):
    if rim: t.line([*pts],.020,0,True,False,rgb=(.55,.56,.58),metal=1,rough=.16,paint=0)
    t.poly(pts,r,rgb=col,paint=0,rough=.5); m=t.cov(lambda k:rpoly(k,pts,r)); x0,yb,k,_,_,_=t.zone; Y,X=np.mgrid[0:TH,0:TW]; XX=(X-x0)/k; YY=(yb-Y)/k
    if kind=='slats': g=(np.sin(YY*2*math.pi/.032)*.5+.5)
    elif kind=='mesh': g=((np.abs(np.sin(XX*math.pi/.030+YY*math.pi/.022))**.7)*(np.abs(np.sin(XX*math.pi/.030-YY*math.pi/.022))**.7))
    else: g=(np.sin(XX*2*math.pi/.034)*.5+.5)
    for n in 'rgb': t.base[n]=t.base[n]*(1-m)+m*(col[0]*.4+g*.05)
    t.base['h']+=m*(g-1)*.010
def body_common(c,t):
    p=c.p; S=c.S; pl=c.plan; so=lambda z: float(pl.s_of_z(z)); x0,yb,k=c.zb; t.setzone(x0,yb,k,k,0,c.y0)
    # lower cladding
    lo=p.get('clad'); 
    if lo: t.poly([(-.1,0),(S+.1,0),(S+.1,lo),(-.1,lo)],0,rgb=(.024,.024,.026),paint=0,rough=.62)
    if p.get('archclad'):
        for zw in c.zw: t.circ(so(zw),c.yw,c.Ra+.055,rgb=(.024,.024,.026),paint=0,rough=.62)
    return so,S
def doors(c,t,so,zs,ytop,ybot=.27,archs=True):
    """panel gaps for doors given list of z cut lines"""
    for i in range(len(zs)-1):
        a,b=zs[i],zs[i+1]; pts=[(so(a[0]),ytop(a[0])+.05),(so(a[1]),.60),(so(a[2]),ybot+.03),(so((a[2]+b[2])/2),ybot),(so(b[2]),ybot+.03),(so(b[1]),.60),(so(b[0]),ytop(b[0])+.05)]; t.gap(pts[:3],w=.0055); t.gap([pts[2],pts[3],pts[4]],w=.0055); t.gap(pts[4:],w=.0055)
def gh_common(c,t,side,ws=(.0,.915,.05,.95),rw=(2.16,3.02,.10,.92),black=True,frit=.012):
    """glasshouse: windscreen, side windows [(t0,t1,h0,h1,skew)], rear window"""
    x0,yb,k,kh=c.zg; t.fillrect(0,c.bh,TW,c.bh+c.gh,r=1.,g=1.,b=1.,paint=1.,rough=.3,metal=0,emis=0,glass=0,h=0); t.setzone(x0,yb,k,kh,0,0); g=lambda v,h=.5: float(c.gmid(v,h)); 
    def win(t0,t1,h0,h1,sk0=0,sk1=0,r=.03,rough=.03):
        a=[(g(t0,h0)+sk0,h0),(g(t1,h0)+sk1,h0),(g(t1,h1),h1),(g(t0,h1),h1)]; R=k/kh
        def d(q): q.save(); q.scale(1,R); rpoly(q,[(x,y/R) for x,y in a],r); q.restore()
        def d2(q): q.save(); q.scale(1,R); rpoly(q,[(x+(-.018 if i in(0,3) else .018),y/R+(-.018 if i<2 else .018)) for i,(x,y) in enumerate(a)],r+.012); q.restore()
        if black: m=t.cov(d2); t.put(m,rgb=(.012,.012,.014),paint=0,rough=.35)
        m=t.cov(d); t.put(m,rgb=(.012,.015,.017),paint=0,rough=.03); t.put((m>.5).astype(np.float32),glass=1.)
        # frit band
        def d3(q): q.save(); q.scale(1,R); q.set_line_width(frit*2); rp=[(x,y/R) for x,y in a]; path(q,rp,True); q.stroke(); q.restore()
        m3=t.cov(d3)*(m>.5); t.put((m3>.5).astype(np.float32),glass=0.); 
    if ws: win(-ws[1],ws[1],ws[2],ws[3])
    if rw: 
        win(rw[0],6-rw[0] if rw[1]>=3 else rw[1],rw[2],rw[3])
        for hh in np.linspace(rw[2]+.12,rw[3]-.12,7): t.line([(g(rw[0],hh)+.05,hh),(g(min(rw[1],3.0),hh)+(.1 if rw[1]>=3 else -.05),hh)],.003,0,rgb=(.05,.04,.03),k=.6)
    for w in side: win(*w)
def top_common(c,t,hood=True):
    p=c.p; x0,y0,k=c.zt; t.fillrect(0,c.bh+c.gh,TW,c.zmy,r=1.,g=1.,b=1.,paint=1.,rough=.3,metal=0,emis=0,glass=0,h=0); t.setzone(x0,y0,k,-k,0,0); return lambda x,z:(c.zf-z,abs(x))
def dirt(c,t,amt=.35):
    x0,yb,k=c.zb; Y,X=np.mgrid[0:c.bh,0:TW]; y=(yb-Y)/k+c.y0; n=cv2.resize(np.random.default_rng(5).random((14,60)).astype(np.float32),(TW,c.bh),interpolation=cv2.INTER_CUBIC); n2=cv2.resize(np.random.default_rng(6).random((120,700)).astype(np.float32),(TW,c.bh),interpolation=cv2.INTER_CUBIC); a=np.clip(1-(y-.12)/.40,0,1)**1.8*(.62+.5*n)*(.85+.3*n2)*amt*.8; a=np.clip(a,0,.8).astype(np.float32)
    for ch,v in zip('rgb',(.17,.145,.115)): z=t.base[ch][:c.bh]; z[:]=z*(1-a)+v*a
    z=t.base['paint'][:c.bh]; z[:]=z*(1-a); z=t.base['rough'][:c.bh]; z[:]=np.clip(z+a*.7,0,1)
# =================================================================== designs
def paint_sedan(c,t,livery=None):
    p=c.p; so,S=body_common(c,t); ye=lambda z: float(c.ye(z)); zf,zr=c.zf,c.zr
    # bumper / fascia
    t.gap([(0,.735),(.45,.74),(.72,.765)],w=.006); 
    lamp_front(c,t,[(.44,.615),(.62,.600),(1.02,.700),(1.12,.765),(.84,.755),(.47,.695)],[(.58,.655,.036),(.70,.676,.034)],drl=[(.47,.625),(.62,.612),(1.0,.71),(1.08,.752)])
    grille(c,t,[(-.40,.56),(.36,.56),(.40,.62),(.385,.70),(-.40,.70)],.03,'slats'); t.circ(0,.632,.052,rgb=(.6,.61,.63),metal=1,rough=.12,paint=0); t.poly([(-.03,.612),(0,.668),(.03,.612),(0,.628)],0,rgb=(.02,.02,.03),metal=0)
    t.poly([(-.6,.235),(.56,.235),(.66,.30),(.60,.385),(-.6,.385)],.03,rgb=(.02,.02,.022),paint=0,rough=.6); grille(c,t,[(-.55,.25),(.50,.25),(.58,.30),(.53,.37),(-.55,.37)],.02,'mesh',False); t.circ(.74,.315,.034,rgb=(.5,.52,.55),rough=.06,paint=0,emis=.25); t.line([(.62,.40),(.82,.42),(.90,.36)],.01,.8,rgb=(.0,.0,.0),k=.4,h=-.006)
    t.poly([(-.1,.0),(S+.1,.0),(S+.1,.215),(-.1,.215)],0,rgb=(.022,.022,.024),paint=0,rough=.6)
    # wing line + doors
    doors(c,t,so,[(.86,.88,.80),(-.20,-.19,-.15),(-1.18,-1.12,-.93)],ye); t.gap([(so(1.45),ye(1.45)-.03),(so(1.5),.62)],w=.004) if False else None
    t.gap([(so(-1.62),.86),(so(-1.62),.74),(so(-1.76),.74),(so(-1.76),.86)],True,.004,False) if p.get('fuel',True) else None
    t.line([(so(1.75),.70),(so(.9),.735),(so(-.6),.765),(so(-1.9),.80)],.012,2.2,rgb=(0,0,0),k=.10,h=.010)
    t.circ(so(1.0),.62,.0,rgb=(0,0,0)) if False else None; t.poly([(so(1.92),.66),(so(1.84),.66),(so(1.84),.685),(so(1.92),.685)],.006,rgb=(.7,.3,.03),paint=0,rough=.15,emis=.75)
    # rear
    r0=S-.98; lamp_rear(c,t,[(r0,.86),(S-.62,.80),(S-.30,.795),(S-.28,.905),(S-.62,.94),(r0+.06,.925)],.02,[[(r0+.05,.90),(S-.62,.905),(S-.31,.872)],[(r0+.05,.875),(S-.62,.845),(S-.31,.832)]],[(S-.60,.862),(S-.40,.850),(S-.40,.868),(S-.60,.880)])
    t.gap([(S-.76,ye(zr)+.02),(S-.70,.90),(S-.66,.76),(S,.75)],w=.006); t.gap([(S-1.02,.58),(S-.7,.56),(S,.56)],w=.005); t.poly([(S-.30,.60),(S+.1,.60),(S+.1,.74),(S-.27,.74)],.02,rgb=(.03,.03,.032),paint=0,rough=.5,k=.85); t.poly([(S-.58,.22),(S+.1,.22),(S+.1,.36),(S-.50,.36)],.03,rgb=(.022,.022,.024),paint=0,rough=.6); t.poly([(S-.84,.415),(S-.60,.405),(S-.60,.43),(S-.84,.44)],.008,rgb=(.5,.015,.012),paint=0,rough=.12); t.line([(S-.30,.775),(S+.1,.775)],.014,0,rgb=(.6,.61,.63),metal=1,rough=.15,paint=0)
    # greenhouse
    gh_common(c,t,[(1.06,1.46,.10,.93,.05,.0),(1.50,1.80,.10,.93,.0,.03),(1.825,1.895,.13,.86,.0,.05)]); g=lambda v,h=.5: float(c.gmid(v,h)); t.poly([(g(1.462,.02),.02),(g(1.498,.02),.02),(g(1.498,1.0),1.0),(g(1.462,1.0),1.0)],0,rgb=(.015,.015,.017),paint=0,rough=.25)
    t.line([(g(1.02,.045),.045),(g(1.93,.045),.045)],.012,0,rgb=(.55,.56,.58),metal=1,rough=.15,paint=0) if p.get('chromebelt',True) else None
    # hood / boot
    q=top_common(c,t); t.gap([q(.0,2.13),q(.40,2.10),q(.66,1.96)],w=.006); t.gap([q(.66,1.96),q(.735,1.5),q(.74,.95)],w=.006); t.line([q(.30,2.05),q(.42,1.5),q(.52,1.05)],.03,5,rgb=(0,0,0),k=.0,h=.012); t.gap([q(.70,-1.78),q(.68,-2.05),q(.62,-2.25)],w=.006); t.poly([q(0,.4),q(.0,-.60),q(.40,-.60),q(.40,.4)],.05,rgb=(.012,.012,.014),paint=0,rough=.08) if p.get('sunroof') else None
    for z in(1.16,): t.poly([q(0,1.30),q(0,.9),q(.70,.86),q(.69,.98),q(.5,1.14),q(.25,1.23)],.02,rgb=(.02,.02,.022),paint=0,rough=.6)
def paint_hatch(c,t):
    p=c.p; so,S=body_common(c,t); ye=lambda z: float(c.ye(z)); zr=c.zr
    t.gap([(0,.80),(.45,.80),(.70,.83)],w=.006); lamp_front(c,t,[(.38,.655),(.60,.640),(.98,.76),(1.10,.855),(.78,.835),(.42,.745)],[(.56,.700,.045),(.74,.745,.040)],drl=[(.42,.665),(.60,.655),(.96,.775),(1.04,.835)]); grille(c,t,[(-.32,.68),(.28,.68),(.31,.71),(.29,.745),(-.32,.745)],.012,'slats'); t.circ(0,.71,.05,rgb=(.6,.61,.63),metal=1,rough=.12,paint=0); t.poly([(-.03,.692),(0,.745),(.03,.692),(0,.706)],0,rgb=(.02,.02,.03),metal=0)
    t.poly([(-.62,.25),(.58,.25),(.68,.34),(.56,.50),(-.62,.50)],.06,rgb=(.02,.02,.022),paint=0,rough=.6); grille(c,t,[(-.55,.27),(.50,.27),(.58,.34),(.48,.47),(-.55,.47)],.05,'mesh',False); t.circ(.76,.35,.036,rgb=(.5,.52,.55),rough=.06,paint=0,emis=.25); t.poly([(-.1,.0),(S+.1,.0),(S+.1,.235),(-.1,.235)],0,rgb=(.022,.022,.024),paint=0,rough=.6)
    doors(c,t,so,[(.72,.66,.76),(-.32,-.30,-.24),(-1.02,-.98,-.80)],ye,.29); t.gap([(so(-1.36),.86),(so(-1.36),.74),(so(-1.50),.74),(so(-1.50),.86)],True,.004,False); t.line([(so(1.3),.70),(so(.6),.74),(so(-1.5),.80)],.012,2.2,rgb=(0,0,0),k=.10,h=.010); t.poly([(so(1.52),.70),(so(1.44),.70),(so(1.44),.725),(so(1.52),.725)],.006,rgb=(.7,.3,.03),paint=0,rough=.15,emis=.75)
    r0=S-.98; lamp_rear(c,t,[(r0+.06,.80),(S-.60,.77),(S-.50,.90),(S-.56,1.00),(r0+.02,1.03)],.03,[[(r0+.08,.99),(S-.60,.965)],[(r0+.09,.86),(S-.58,.83)]],[(r0+.12,.905),(S-.58,.89),(S-.58,.92),(r0+.12,.935)]); t.gap([(S-.66,ye(zr)+.02),(S-.60,.72),(S-.50,.62),(S,.61)],w=.006); t.poly([(S-.62,.24),(S+.1,.24),(S+.1,.40),(S-.52,.40)],.03,rgb=(.022,.022,.024),paint=0,rough=.6); t.poly([(S-.28,.70),(S+.1,.70),(S+.1,.83),(S-.26,.83)],.02,rgb=(.03,.03,.032),paint=0,rough=.5,k=.85); t.poly([(S-.84,.455),(S-.62,.445),(S-.62,.47),(S-.84,.48)],.008,rgb=(.5,.015,.012),paint=0,rough=.12); t.circ(S,.90,.045,rgb=(.6,.61,.63),metal=1,rough=.12,paint=0)
    gh_common(c,t,[(1.06,1.44,.10,.92,.05,.0),(1.48,1.79,.10,.92,.0,.02)],rw=(2.13,3,.16,.90)); g=lambda v,h=.5: float(c.gmid(v,h)); t.poly([(g(1.442,.02),.02),(g(1.478,.02),.02),(g(1.478),1.),(g(1.442),1.)],0,rgb=(.015,.015,.017),paint=0,rough=.25)
    q=top_common(c,t); t.gap([q(.0,1.80),q(.38,1.77),q(.60,1.62)],w=.006); t.gap([q(.60,1.62),q(.68,1.25),q(.69,.85)],w=.006); t.line([q(.26,1.72),q(.36,1.3),q(.46,.95)],.03,5,rgb=(0,0,0),k=0,h=.012); t.poly([q(0,1.24),q(0,.8),q(.66,.70),q(.65,.86),q(.5,1.02),q(.25,1.14)],.02,rgb=(.02,.02,.022),paint=0,rough=.6)
def paint_sport(c,t):
    p=c.p; so,S=body_common(c,t); ye=lambda z: float(c.ye(z)); zr=c.zr
    lamp_front(c,t,[(.55,.560),(.78,.560),(1.18,.660),(1.26,.705),(.96,.680),(.60,.605)],[(.78,.598,.026),(.90,.622,.024)],drl=[(.58,.570),(.78,.572),(1.16,.672),(1.22,.698)],r=.01)
    t.poly([(-.60,.205),(.52,.205),(.78,.30),(.70,.46),(.46,.50),(-.6,.50)],.05,rgb=(.02,.02,.022),paint=0,rough=.5); grille(c,t,[(-.55,.225),(.48,.225),(.70,.30),(.63,.43),(.42,.47),(-.55,.47)],.05,'mesh',False); t.line([(.44,.22),(.56,.34),(.44,.48)],.022,0,rgb=(.03,.03,.035),rough=.3); t.poly([(.86,.24),(1.06,.27),(1.10,.44),(.90,.42)],.03,rgb=(.015,.015,.017),paint=0,rough=.6); t.poly([(-.1,.0),(S+.1,.0),(S+.1,.185),(-.1,.185)],0,rgb=(.02,.02,.022),paint=0,rough=.45); t.circ(0,.565,.036,rgb=(.6,.61,.63),metal=1,rough=.12,paint=0)
    doors(c,t,so,[(.62,.66,.78),(-.62,-.70,-.58)],ye,.23); t.poly([(so(-.72),.44),(so(-.98),.46),(so(-1.00),.66),(so(-.84),.70)],.04,rgb=(.012,.012,.014),paint=0,rough=.6); t.line([(so(1.55),.60),(so(.6),.62),(so(-.8),.70),(so(-1.8),.78)],.014,2.5,rgb=(0,0,0),k=.12,h=.014); t.gap([(so(1.02),.55),(so(1.0),.40)],w=.012); t.poly([(so(.98),.42),(so(.90),.43),(so(.90),.55),(so(1.0),.57)],.01,rgb=(.012,.012,.014),paint=0,rough=.6)
    r0=S-1.05; lamp_rear(c,t,[(r0+.02,.80),(S+.1,.785),(S+.1,.835),(r0+.06,.865)],.015,[[(r0+.06,.832),(S+.1,.81)]],None); t.poly([(S-.86,.66),(S+.1,.66),(S+.1,.775),(S-.92,.785)],.02,rgb=(.014,.014,.016),paint=0,rough=.4); t.poly([(S-.82,.20),(S+.1,.20),(S+.1,.42),(S-.66,.42)],.04,rgb=(.02,.02,.022),paint=0,rough=.5); grille(c,t,[(S-.60,.24),(S+.1,.24),(S+.1,.36),(S-.56,.36)],.02,'vert',False); t.gap([(S-.98,.60),(S-.6,.56),(S,.555)],w=.005)
    gh_common(c,t,[(1.065,1.80,.12,.90,.05,.06)],ws=(0,.915,.04,.95),rw=(2.10,3,.08,.90)); 
    q=top_common(c,t); t.gap([q(.0,1.98),q(.45,1.92),q(.70,1.66)],w=.006); t.gap([q(.70,1.66),q(.78,1.2),q(.74,.72)],w=.006); t.poly([q(.22,1.42),q(.46,1.30),q(.44,1.18),q(.20,1.30)],.02,rgb=(.012,.012,.014),paint=0,rough=.6); t.line([q(.16,1.95),q(.30,1.2),q(.40,.8)],.035,5,rgb=(0,0,0),k=0,h=.016); t.poly([q(0,.98),q(0,.5),q(.68,.44),q(.66,.60),q(.45,.80)],.02,rgb=(.02,.02,.022),paint=0,rough=.6); t.poly([q(0,.30),q(0,-.70),q(.52,-.62),q(.56,.22)],.03,rgb=(.010,.010,.012),paint=0,rough=.06)
    if p.get('stripes'): 
        t.poly([q(.10,2.4),q(.30,2.4),q(.30,-2.4),q(.10,-2.4)],0,rgb=p['stripes'],paint=0,rough=.3)
def paint_suv(c,t):
    p=c.p; so,S=body_common(c,t); ye=lambda z: float(c.ye(z)); zr=c.zr
    t.gap([(0,.99),(.45,.99),(.75,1.01)],w=.006); lamp_front(c,t,[(.48,.80),(.70,.795),(1.02,.86),(1.06,.955),(.52,.935)],[(.62,.868,.042),(.78,.885,.040)],drl=[(.52,.81),(.70,.805),(1.0,.87),(1.03,.94)]); grille(c,t,[(-.46,.70),(.40,.70),(.44,.76),(.43,.95),(-.46,.95)],.03,'vert'); t.circ(0,.83,.062,rgb=(.6,.61,.63),metal=1,rough=.12,paint=0); t.poly([(-.036,.808),(0,.874),(.036,.808),(0,.825)],0,rgb=(.02,.02,.03),metal=0)
    t.poly([(-.1,.0),(S+.1,.0),(S+.1,.40),(-.1,.40)],0,rgb=(.026,.026,.028),paint=0,rough=.62); grille(c,t,[(-.62,.44),(.55,.44),(.60,.50),(.56,.60),(-.62,.60)],.02,'mesh',False); t.poly([(-.5,.30),(.44,.30),(.50,.38),(-.5,.38)],.02,rgb=(.35,.355,.37),metal=.9,rough=.35,paint=0); t.circ(.80,.51,.040,rgb=(.5,.52,.55),rough=.06,paint=0,emis=.25)
    doors(c,t,so,[(.80,.74,.84),(-.26,-.24,-.18),(-1.20,-1.14,-.98)],ye,.42); t.gap([(so(-1.60),1.02),(so(-1.60),.89),(so(-1.76),.89),(so(-1.76),1.02)],True,.004,False); t.line([(so(1.6),.90),(so(.7),.93),(so(-1.9),.97)],.014,2.2,rgb=(0,0,0),k=.10,h=.012); t.poly([(so(1.90),.80),(so(1.82),.80),(so(1.82),.825),(so(1.90),.825)],.006,rgb=(.7,.3,.03),paint=0,rough=.15,emis=.75)
    r0=S-1.02; lamp_rear(c,t,[(r0+.04,.95),(S-.60,.92),(S-.52,.96),(S-.52,1.08),(r0,1.10)],.02,[[(r0+.05,1.075),(S-.55,1.055)],[(r0+.07,.985),(S-.57,.965)]],[(r0+.10,1.01),(S-.56,1.0),(S-.56,1.03),(r0+.10,1.045)]); t.gap([(S-.60,ye(zr)+.02),(S-.56,.80),(S-.50,.68),(S,.67)],w=.006); t.poly([(S-.30,.80),(S+.1,.80),(S+.1,.95),(S-.28,.95)],.02,rgb=(.03,.03,.032),paint=0,rough=.5,k=.85); t.poly([(S-.86,.50),(S-.62,.49),(S-.62,.52),(S-.86,.53)],.008,rgb=(.5,.015,.012),paint=0,rough=.12)
    gh_common(c,t,[(1.055,1.40,.08,.93,.04,0),(1.435,1.685,.08,.93,0,0),(1.715,1.885,.08,.90,0,.0)],rw=(2.12,3,.18,.90)); g=lambda v,h=.5: float(c.gmid(v,h))
    for a,b in((1.402,1.433),(1.687,1.713)): t.poly([(g(a,.02),.02),(g(b,.02),.02),(g(b),1.),(g(a),1.)],0,rgb=(.015,.015,.017),paint=0,rough=.25)
    q=top_common(c,t); t.gap([q(.0,2.16),q(.48,2.13),q(.70,2.0)],w=.006); t.gap([q(.70,2.0),q(.77,1.5),q(.78,1.0)],w=.006); t.line([q(.34,2.08),q(.46,1.5),q(.56,1.1)],.035,5,rgb=(0,0,0),k=0,h=.016); t.poly([q(0,1.36),q(0,.95),q(.74,.86),q(.73,1.0),q(.5,1.16)],.02,rgb=(.02,.02,.022),paint=0,rough=.6)
def paint_pickup(c,t):
    p=c.p; so,S=body_common(c,t); ye=lambda z: float(c.ye(z)); zr=c.zr
    t.gap([(0,1.04),(.45,1.04),(.78,1.06)],w=.006); lamp_front(c,t,[(.54,.80),(.98,.82),(1.02,1.00),(.54,1.00)],[(.68,.90,.052),(.86,.91,.046)],drl=[(.575,.98),(.575,.825),(.95,.845)]); grille(c,t,[(-.52,.72),(.46,.72),(.50,.78),(.50,.98),(-.52,.98)],.03,'slats'); t.poly([(-.54,.835),(.51,.835),(.51,.875),(-.54,.875)],0,rgb=(.55,.56,.58),metal=1,rough=.18,paint=0); t.circ(0,.855,.075,rgb=(.02,.02,.022),rough=.3,paint=0); t.poly([(-.044,.828),(0,.908),(.044,.828),(0,.848)],0,rgb=(.7,.71,.73),metal=1,rough=.15)
    t.poly([(-.1,.52),(1.02,.52),(1.02,.68),(-.1,.68)],.02,rgb=(.5,.51,.53),metal=1,rough=.20,paint=0); t.poly([(-.1,0),(1.1,0),(1.1,.50),(-.1,.50)],0,rgb=(.024,.024,.026),paint=0,rough=.65); t.circ(.74,.42,.044,rgb=(.5,.52,.55),rough=.06,paint=0,emis=.25); t.poly([(1.0,.0),(S+.1,.0),(S+.1,.40),(1.0,.40)],0,rgb=(.024,.024,.026),paint=0,rough=.62)
    for zw in c.zw: t.line([(so(zw+(c.Ra+.03)*math.cos(a)),c.yw+(c.Ra+.03)*math.sin(a)) for a in np.linspace(.1,3.04,24)],.055,0,False,True,rgb=(.024,.024,.026),paint=0,rough=.62)
    doors(c,t,so,[(1.16,1.12,1.18),(.20,.20,.24),(-.62,-.62,-.58)],ye,.46); t.gap([(so(-.80),ye(-.8)+.05),(so(-.80),.42)],w=.012,curve_=False); t.gap([(so(-1.0),1.02),(so(-1.0),.88),(so(-1.17),.88),(so(-1.17),1.02)],True,.004,False); t.line([(so(1.9),.92),(so(.8),.95),(so(-2.5),.97)],.014,2.2,rgb=(0,0,0),k=.10,h=.012)
    r0=S-.98; lamp_rear(c,t,[(S-.90,.78),(S-.70,.77),(S-.70,1.10),(S-.90,1.10)],.02,[[(S-.86,1.06),(S-.74,1.055)],[(S-.86,.82),(S-.74,.815)]],[(S-.87,.90),(S-.73,.90),(S-.73,.96),(S-.87,.96)]); t.gap([(S-.66,ye(zr)+.03),(S-.66,.74),(S,.74)],w=.007,curve_=False); t.poly([(S-.95,.46),(S+.1,.46),(S+.1,.62),(S-.95,.62)],.02,rgb=(.5,.51,.53),metal=1,rough=.20,paint=0); t.poly([(S-.14,.96),(S+.1,.96),(S+.1,1.01),(S-.14,1.01)],.01,rgb=(.02,.02,.022),paint=0,rough=.5)
    gh_common(c,t,[(1.055,1.50,.08,.93,.04,0),(1.55,1.90,.08,.93,0,0)],rw=(2.12,3,.14,.90)); g=lambda v,h=.5: float(c.gmid(v,h)); t.poly([(g(1.502,.02),.02),(g(1.548,.02),.02),(g(1.548),1.),(g(1.502),1.)],0,rgb=(.015,.015,.017),paint=0,rough=.25)
    q=top_common(c,t); t.gap([q(.0,2.50),q(.50,2.47),q(.74,2.34)],w=.006); t.gap([q(.74,2.34),q(.80,1.9),q(.81,1.4)],w=.006); t.line([q(.36,2.42),q(.48,1.9),q(.58,1.45)],.04,5,rgb=(0,0,0),k=0,h=.018); t.poly([q(0,1.72),q(0,1.3),q(.76,1.2),q(.75,1.34),q(.5,1.52)],.02,rgb=(.02,.02,.022),paint=0,rough=.6)
def paint_van(c,t):
    p=c.p; so,S=body_common(c,t); ye=lambda z: float(c.ye(z)); zr=c.zr
    lamp_front(c,t,[(.52,.72),(.80,.73),(1.04,.86),(1.08,1.02),(.70,.94),(.54,.84)],[(.70,.80,.050),(.88,.88,.046)],drl=[(.55,.735),(.79,.745),(1.02,.87),(1.05,1.0)]); grille(c,t,[(-.45,.72),(.42,.72),(.46,.78),(.42,.86),(-.45,.86)],.03,'slats'); t.circ(0,.92,.06,rgb=(.6,.61,.63),metal=1,rough=.12,paint=0)
    t.poly([(-.1,0),(S+.1,0),(S+.1,.42),(-.1,.42)],0,rgb=(.026,.026,.028),paint=0,rough=.65); t.poly([(-.6,.42),(1.05,.42),(1.05,.62),(-.6,.62)],.03,rgb=(.026,.026,.028),paint=0,rough=.65); grille(c,t,[(-.55,.46),(.48,.46),(.52,.52),(.48,.58),(-.55,.58)],.02,'mesh',False); t.circ(.76,.52,.042,rgb=(.5,.52,.55),rough=.06,paint=0,emis=.25)
    doors(c,t,so,[(1.62,1.52,1.56),(.52,.52,.54)],ye,.44); t.gap([(so(.46),ye(0)+.03),(so(.46),.46),(so(-.72),.46),(so(-.72),ye(0)+.03)],w=.007,curve_=False); t.line([(so(.40),1.02),(so(-2.2),1.02)],.02,0,rgb=(.02,.02,.022),paint=0,rough=.6,h=-.01); t.line([(so(1.4),.78),(so(-2.3),.80)],.05,0,rgb=(.028,.028,.03),paint=0,rough=.62,h=.012)
    lamp_rear(c,t,[(S-.98,.78),(S-.84,.78),(S-.84,1.22),(S-.98,1.22)],.02,[[(S-.955,1.18),(S-.865,1.18)]],[(S-.965,.94),(S-.855,.94),(S-.855,1.02),(S-.965,1.02)]); t.gap([(S,ye(zr)+.04),(S,.50)],w=.012,curve_=False); t.gap([(S-.80,ye(zr)+.04),(S-.80,.50),(S,.50)],w=.007,curve_=False); t.poly([(S-1.0,.40),(S+.1,.40),(S+.1,.50),(S-1.0,.50)],.01,rgb=(.03,.03,.032),paint=0,rough=.6)
    gh_common(c,t,[(1.055,1.345,.02,.80,.05,0)],ws=(0,.92,.03,.84),rw=(2.20,2.92,.22,.72)); g=lambda v,h=.5: float(c.gmid(v,h)); 
    t.gap([(g(1.385,-.03),-.03),(g(1.385,.93),.93),(g(1.645,.93),.93),(g(1.645,-.03),-.03)],w=.007,curve_=False); t.gap([(g(3.0,-.03),-.03),(g(3.0),1.)],w=.012,curve_=False); a=[(g(2.94,.15),.15),(g(3.0)+.1,.15),(g(3.0)+.1,.8),(g(2.94,.8),.8)]; m=t.cov(lambda q:rpoly(q,a,0)); t.put((m>.5).astype(np.float32),rgb=(1,1,1),paint=1.,rough=.3,glass=0.)
    q=top_common(c,t); 
    for z in np.arange(-2.2,.9,.42): t.line([q(0,z),q(.72,z)],.05,1,rgb=(0,0,0),k=0,h=.012)
    t.poly([q(0,2.08),q(0,1.6),q(.60,1.6),q(.60,1.80),q(.4,1.98)],.02,rgb=(.02,.02,.022),paint=0,rough=.6)
def paint_bus(c,t):
    p=c.p; so,S=body_common(c,t); ye=lambda z: float(c.ye(z)); zr=c.zr; zf=c.zf
    lamp_front(c,t,[(.70,.62),(1.12,.64),(1.14,.84),(.70,.82)],[(.80,.73,.065),(.98,.74,.065)],drl=None); t.poly([(-.1,.30),(1.3,.30),(1.3,.52),(-.1,.52)],0,rgb=(.03,.03,.032),paint=0,rough=.6); grille(c,t,[(-.5,.58),(.52,.58),(.52,.84),(-.5,.84)],.03,'slats',False); t.poly([(-.1,.0),(S+.1,.0),(S+.1,.34),(-.1,.34)],0,rgb=(.026,.026,.028),paint=0,rough=.65)
    # two-tone livery
    t.poly([(-.1,.90),(S+.1,.90),(S+.1,1.04),(-.1,1.04)],0,rgb=(.85,.42,.05),paint=0,rough=.3); t.poly([(-.1,1.06),(S+.1,1.06),(S+.1,1.10),(-.1,1.10)],0,rgb=(.02,.16,.30),paint=0,rough=.3)
    for z in np.arange(zf-2.4,zr+1.0,-1.05): t.gap([(so(z),.36),(so(z),ye(0))],w=.006,curve_=False)
    lamp_rear(c,t,[(S-1.02,.70),(S-.74,.70),(S-.74,.98),(S-1.02,.98)],.03,[[(S-.98,.94),(S-.78,.94)]],[(S-1.0,.76),(S-.76,.76),(S-.76,.83),(S-1.0,.83)]); grille(c,t,[(S-.62,.48),(S+.1,.48),(S+.1,.86),(S-.62,.86)],.02,'slats',False); t.poly([(S-1.2,.30),(S+.1,.30),(S+.1,.42),(S-1.2,.42)],0,rgb=(.03,.03,.032),paint=0,rough=.6)
    n=7; e=np.linspace(1.10,1.93,n+1); gh_common(c,t,[(a+.008,b-.008,.10,.74,0,0) for a,b in zip(e[:-1],e[1:])],ws=(0,.90,-.02,.80),rw=(2.14,3,.24,.72)); g=lambda v,h=.5: float(c.gmid(v,h)); t.poly([(g(1.06,.055),.055),(g(1.96,.055),.055),(g(1.96,.10),.10),(g(1.06,.10),.10)],0,rgb=(.012,.012,.014),paint=0,rough=.2); t.poly([(-.1,.84),(g(.80,.84),.84),(g(.80,.985),.985),(-.1,.985)],.02,rgb=(.01,.01,.012),paint=0,rough=.15)
    q=top_common(c,t); 
    for z in np.arange(-4.2,4.2,.7): t.line([q(0,z),q(1.1,z)],.04,1,rgb=(0,0,0),k=0,h=.010)
