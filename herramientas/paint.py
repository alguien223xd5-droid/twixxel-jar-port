import numpy as np, math, sys
sys.path.insert(0,'./fuentes/mh')
from mhlib import *
from scipy.spatial import cKDTree
def paint(c):
    import build_people as B
    fbm,noise3,sm,lin,srgb,grp=B.fbm,B.noise3,B.sm,B.lin,B.srgb,B.grp
    P,N,K,S,spec,V,j=c['P'],c['N'],c['K'],c['S'],c['spec'],c['V'],c['j']
    H=lambda h: lin(srgb(h))
    x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x)
    col=np.ones((S,S,3))*.5; rgh=np.full((S,S),.8); hgt=np.zeros((S,S))
    mix=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]
    ridge=lambda v:1-np.abs(2*v-1)
    # ------------------------------------------------ joints in rest pose
    J=lambda n:j[n]
    def limb(a,b):
        d=b-a;L=np.linalg.norm(d);d=d/L; return ((P-a)@d)/L, d
    # ------------------------------------------------ cloth folds
    warp=np.stack([noise3(P*1.3,11),noise3(P*1.3,12),noise3(P*1.3,13)],-1)-.5
    def folds(amount=1.0):
        q=P*np.array([1.1,.55,1.1])+warp*1.3
        h=ridge(noise3(q*1.2,21))**2*.5+ridge(noise3(q*2.3+9,22))**2*.25
        h=h*.35
        for s,sg in(('Left',1),('Right',-1)):
            side=(x*sg>0)
            for a,b,w,f in((s+'Arm',s+'ForeArm',.22,9),(s+'UpLeg',s+'Leg',.20,8)):
                t,d=limb(J(a),J(b)); g=np.exp(-((t-1.0)/w)**2)*side
                u=(P@d)*2.6+warp[...,0]*1.8+warp[...,1]; h=h+g*(ridge(noise3(np.stack([u*1.9,x*.5,z*.5],-1),31))**1.5)*.9
            t,d=limb(J(s+'UpLeg'),J(s+'Leg')); g=np.exp(-((t-.02)/.16)**2)*side*(ax<2.4); u=(y*.8+ax*1.0)*2.0+warp[...,2]*1.6; h=h+g*(ridge(noise3(np.stack([u,z*.4,x*0],-1),33))**1.5)*.7
            t,d=limb(J(s+'Leg'),J(s+'Foot')); g=np.exp(-((t-.95)/.18)**2)*side; u=y*3.0+warp[...,0]*1.5; h=h+g*(ridge(noise3(np.stack([u,x*.4,z*.4],-1),34))**1.5)*.8
            t,d=limb(J(s+'ForeArm'),J(s+'Hand')); g=np.exp(-((t-.85)/.2)**2)*side; u=(P@d)*3+warp[...,0]*1.5; h=h+g*(ridge(noise3(np.stack([u,y*.3,z*.4],-1),35))**1.5)*.6
            # armpit pull
            a=J(s+'Arm'); r=np.linalg.norm(P-a,axis=-1); g=np.exp(-(r/1.6)**2); u=np.arctan2(y-a[1],(x-a[0])*sg)*5+warp[...,0]*2; h=h+g*(ridge(noise3(np.stack([u,r*.6,z*.3],-1),36))**1.6)*.5
        wy=J('Hips')[1]+1.0; g=np.exp(-((y-wy)/.8)**2)*(ax<2.2); u=y*2.6+warp[...,1]*2.2; h=h+g*(ridge(noise3(np.stack([u,x*.35,z*.35],-1),37))**1.5)*.45
        return h*amount
    isc=K==1
    aw=c['W'][:,[7,8,9,10,12,13,14,15]].sum(1); armW=(aw[c['tt']]*c['ba']).sum(-1); tor=armW<.45
    comp=c['AC'][c['tt'][...,0]] if 'AC' in c else np.zeros((S,S),int)
    roles=spec['roles']; F=folds()
    front=N[...,2]>0
    weave=(noise3(P*42,51)-.5)
    def fab(base,m,rough=.85,fold=1.0,var=.10,amp=.055,streak=0):
        nonlocal col,rgh,hgt
        n=fbm(P*1.7,4,61); v=1+(n-.5)*var*2+weave*.05
        f=F*fold; sh=.80+.32*np.clip(f/0.9,0,1)
        cc=np.asarray(base)*(v*sh)[...,None]
        col=np.where(m[...,None],cc,col); rgh=np.where(m,rough+(n-.5)*.08,rgh); hgt=np.where(m,f*amp+weave*.002,hgt)
    def line(m,val,wid,depth=.01,colr=None,k=1.0,soft=.4):
        # val: signed distance-like field; draws a seam
        nonlocal col,hgt
        t=np.exp(-(val/wid)**2)*m; hgt=hgt-t*depth
        if colr is not None: col=mix(col,np.broadcast_to(np.asarray(colr),col.shape),np.clip(t*k,0,1))
        else: col=col*(1-.45*t*k)[...,None]
    hipY=J('Hips')[1]; waistY=hipY+1.15; neckY=J('Neck')[1]; shY=J('LeftArm')[1]
    armT=np.maximum(limb(J('LeftArm'),J('LeftForeArm'))[0]*(x>0),limb(J('RightArm'),J('RightForeArm'))[0]*(x<0))
    legT=np.maximum(limb(J('LeftUpLeg'),J('LeftLeg'))[0]*(x>0),limb(J('RightUpLeg'),J('RightLeg'))[0]*(x<=0))
    legx=np.where(x>0,J('LeftUpLeg')[0]+(J('LeftFoot')[0]-J('LeftUpLeg')[0])*np.clip((J('LeftUpLeg')[1]-y)/(J('LeftUpLeg')[1]-J('LeftFoot')[1]),0,1),J('RightUpLeg')[0]+(J('RightFoot')[0]-J('RightUpLeg')[0])*np.clip((J('RightUpLeg')[1]-y)/(J('RightUpLeg')[1]-J('RightFoot')[1]),0,1))
    outer=(x-legx)*np.sign(x); 
    def bounds(m): 
        yy=y[m]; return (yy.min(),yy.max()) if yy.size else (0,1)
    def denim(m,base='#33476b',fade=.55,rip=0):
        nonlocal col,rgh,hgt
        fab(H(base),m,.9,1.0,.16,.06)
        # fading on thigh front, knees, seat
        g=np.exp(-((legT-.55)/.38)**2)*np.exp(-((x-legx)/.55)**2)*front+.6*np.exp(-((legT+.02)/.12)**2)*(~front)
        w=np.clip(g*(.55+.9*fbm(P*2.6,3,71)),0,1)*fade; whisk=(ridge(noise3(np.stack([(y*.9+ax)*3.2,x*.2,z*.2],-1),72))**4)*np.exp(-((legT-.06)/.09)**2)*front
        lt=H('#9fb2cf'); cc=mix(col,lt*(.85+.3*weave)[...,None],np.clip(w+whisk*.35,0,1)); twill=np.sin((x+y*1.0+z)*150)*.03
        col=np.where(m[...,None],cc*(1+twill)[...,None],col)
        lo,hi=bounds(m); st=H('#b98a4a')
        line(m*(np.abs(N[...,0])>.6),(z-(legz(x,y))),.035,.02); 
        line(m*1.0,y-(hi-.30),.028,.02,st,.35); line(m*1.0,y-(lo+.14),.022,.012,st,.35)
        # pockets
        for s in(1,-1):
            a=np.hypot((x-s*1.55),(y-(hi-.25))); line(m*front*(y<hi-.28)*(x*s<1.62),a-.72,.02,.012,st,.4)
            px=np.abs(x-s*.95);py=y-(hi-1.05); bx=np.maximum(px-.42,np.abs(py)-.45); line(m*(~front),bx,.02,.012,st,.45)
        line(m*front*(y>hipY-.6)*(y<hi-.3),x-.03,.025,.015,None,.7)
    def legz(x,y): 
        a=J('LeftUpLeg');b=J('LeftFoot'); t=np.clip((a[1]-y)/(a[1]-b[1]),0,1); return a[2]+(b[2]-a[2])*t
    def tee(m,base,print_=None,rough=.88,collar=None,stripes=None):
        nonlocal col
        fab(base,m,rough,1.0,.05,.055); lo,hi=bounds(m)
        r=np.hypot(x,(z-J('Neck')[2])*1.0)
        am=m&(~tor); line(am*1.0,armT-(armT[am].max() if am.any() else 1)+.045,.008,.012); line(m*tor,y-(lo+.12),.02,.012); line(m*1.0,armW-.45,.05,.010,None,.55)
        nk=c['Al']; 
        cb=np.exp(-((y-(neckY+.05+.35*np.clip(-(z-J('Neck')[2]),-.6,.6)))/.10)**2)*m*(ax<1.3); hgt_=0
        col=col*(1-.18*cb)[...,None]
        if stripes is not None:
            s=(np.sin((y)*2*math.pi/stripes[1])>.15)*m*(armT<2); col=mix(col,np.broadcast_to(np.asarray(stripes[0]),col.shape)*np.linalg.norm(col,axis=-1,keepdims=True)/np.maximum(np.linalg.norm(col,axis=-1,keepdims=True),1e-6),np.clip(s*.85,0,1))
        if print_=='sol':
            cx,cy=0,shY-1.35; r=np.hypot(x-cx,y-cy);a=np.arctan2(y-cy,x-cx); t=((r<.36)|((r>.44)&(r<.66)&(np.cos(a*12)>.35)))&front&m&(ax<1.2); col=mix(col,np.broadcast_to(H('#e2a13a'),col.shape),t*.85*(.6+.5*fbm(P*6,2,81)))
            t=(np.abs(y-(cy-.86+.05*np.sin(x*9)))<.045)&front&m&(ax<.8); col=mix(col,np.broadcast_to(H('#2b6c8f'),col.shape),t*.85)
        if print_=='franja':
            t=((y>shY-1.55)&(y<shY-.95))*m*tor; col=mix(col,np.broadcast_to(H('#20242c'),col.shape),t*.9)
    # ---------------- per outfit
    for r,role in enumerate(roles):
        m=isc&(comp==r)
        if not m.any(): continue
        if role in('tee','innertee'):
            o=spec['outfit']
            if o=='hero': tee(m,H('#d9d6cf'))
            elif o=='work': tee(m,H('#e4e2dc'))
            elif o=='ftee': tee(m,H('#ecebe6'),'sol')
            elif o=='ftee2': tee(m,H('#ecebe6'),None,stripes=(H('#5a6272'),.46))
            else: tee(m,H('#ecebe6'),'franja')
        elif role=='collar': fab(H('#23272b'),m,.8,.3,.05,.02); line(m*1.0,np.sin(y*40)*.03,.02,.01,None,.4)
        elif role=='jacket':
            fab(H('#3b4238'),m,.72,1.15,.10,.07); lo,hi=bounds(m)
            cuff=np.maximum(limb(J('LeftForeArm'),J('LeftHand'))[0]*(x>0),limb(J('RightForeArm'),J('RightHand'))[0]*(x<0))
            rib=((y<lo+.38)&tor)|((cuff>.80)&~tor)
            col=np.where((m&rib)[...,None],H('#20241f')*(.8+.35*(np.sin((x+z)*46)>0))[...,None],col)
            line(m*1.0,armW-.45,.05,.02,None,.8); line(m*tor,np.abs(x)-1.75+.25*(y-hipY)/6,.02,.014)
            e=m*np.clip(1-c['Al']*1.05,0,1)
        elif role=='jeans': denim(m,'#2c3a55' if spec['outfit']=='hero' else '#3a5078',.40 if spec['outfit']=='hero' else .6)
        elif role=='shirt':
            fab(H('#e9e7e1'),m,.8,1.1,.05,.05); lo,hi=bounds(m)
            line(m*front*(ax<.5),x-.12,.012,.01); 
            b=(np.abs(x)<.035)&(np.abs(((y-hipY)/.62)%1-.5)<.055)&front&m; col=np.where(b[...,None],H('#9b968c'),col)
            q=(np.abs(np.sin(y*9))>.985)|(np.abs(np.sin(x*9))>.985); col=np.where((m&q)[...,None],col*.80,col); line(m*1.0,armW-.45,.05,.014,None,.7)
        elif role=='sweater':
            fab(H('#d8d2c6'),m,.95,.9,.08,.05); lo,hi=bounds(m); kn=np.sin((x+z*.5)*70)*np.sin(y*60); hgt=np.where(m,hgt+kn*.004,hgt); rib=(y<lo+.35)&tor; col=np.where((m&rib)[...,None],col*(.78+.2*(np.sin((x+z)*50)>0))[...,None],col)
            arg=np.abs(((x/.9+y/1.1)%1)-.5)+np.abs(((x/.9-y/1.1)%1)-.5); t=(arg<.22)&front&tor&(y>hipY+1.6)&(y<shY-.2)&m; col=mix(col,np.broadcast_to(H('#6f7f8f'),col.shape),t*.8)
        elif role in('chino',):
            fab(H('#d9d3c6'),m,.88,1.0,.07,.05); lo,hi=bounds(m); line(m*1.0,y-(hi-.3),.02,.014); line(m*front,(x-legx),.02,-.012,None,.0); line(m*(np.abs(N[...,0])>.6),z-legz(x,y),.03,.014)
            bl=(y>hi-.30)&(y<hi-.04)&m; col=np.where(bl[...,None],H('#3a2a20')*(.9+.3*weave)[...,None],col); rgh=np.where(bl,.5,rgh)
        elif role=='suit':
            fab(H('#cfd0d4'),m,.78,.55,.04,.03)
            # shirt + tie region: opening is modelled, detect by depth: central V
            vtop=neckY+.35; vbot=hipY+2.1; w=np.clip((y-vbot)/(vtop-vbot),0,1.2)*.62; sh=(ax<w)&front&(y>vbot)&m&(c['Al']<2); zc=z
            col=np.where(sh[...,None],H('#f1f1ef')*(.95+.1*weave)[...,None],col); tw=.10+.16*np.clip((vtop-y)/(vtop-vbot),0,1); ti=(ax<tw)&sh; col=np.where(ti[...,None],H('#7a1f2b')*(.8+.4*(np.sin((x+y)*26)>.2))[...,None],col); rgh=np.where(ti,.5,rgh)
            pin=np.abs(np.sin(x*16))>.992; col=np.where((m&pin&~sh)[...,None],col*1.12,col); cl=(y>neckY+.12)&m&(ax<.95)&(~sh); col=np.where((cl&(y>neckY+.38))[...,None],H('#f1f1ef'),col)
            t,_=limb(J('LeftForeArm'),J('LeftHand')); t2,_=limb(J('RightForeArm'),J('RightHand')); cf=(np.maximum(t*(x>0),t2*(x<0))>.93)&m; col=np.where(cf[...,None],H('#efefec'),col)
        elif role=='suitpants': fab(H('#c9cace'),m,.8,.5,.04,.03); line(m*front,(x-legx),.02,-.02,None,0)
        elif role=='overall':
            fab(H('#35507a'),m,.88,.9,.12,.05); lo,hi=bounds(m); st=H('#c9a25a'); line(m*front,np.maximum(np.abs(x)-.62,np.abs(y-(shY-1.5))-.45),.02,.014,st,.5); line(m*1.0,y-(waistY+.1),.02,.012,st,.4)
            d=fbm(P*2.2,4,91); col=mix(col,np.broadcast_to(H('#6b5b48'),col.shape),np.clip((d-.55)*3,0,.5)*m*(y<hipY+2))
            rf=((np.abs(y-(hipY-3.9))<.16))&m; col=np.where(rf[...,None],H('#d8dc5a'),col); rgh=np.where(rf,.35,rgh)
        elif role=='button': col=np.where(m[...,None],H('#b9b9b4'),col); rgh=np.where(m,.3,rgh)
        elif role=='jumpsuit':
            fab(H('#dedad2'),m,.85,.35,.08,.03); line(m*front*(y>hipY-.3),x,.03,.02,H('#77787a'),.9); d=fbm(P*1.9,4,92); col=mix(col,np.broadcast_to(H('#3a342c'),col.shape),np.clip((d-.56)*3.2,0,.6)*m)
            bl=(np.abs(y-waistY)<.13)&m; col=np.where(bl[...,None],col*.75,col); pt=(np.abs(ax-1.15)<.42)&(np.abs(y-(shY-1.0))<.10)&front&m&tor; col=np.where((pt&(x>0))[...,None],H('#e8e4da'),col)
        elif role=='police':
            fab(H('#22304a'),m,.8,.8,.06,.05); lo,hi=bounds(m)
            vest=tor&(y>hipY+1.25)&(y<shY+.35)&(ax<1.75+.2*np.clip(shY-1.2-y,0,1))&m; col=np.where(vest[...,None],H('#14181f')*(.9+.3*weave)[...,None],col); hgt=np.where(vest,hgt*.35+.03,hgt); rgh=np.where(vest,.7,rgh)
            for s in(1,-1):
                for yy in(hipY+2.1,):
                    bx=np.maximum(np.abs(x-s*.95)-.45,np.abs(y-yy)-.42); line(vest*front,bx,.03,.03)
            tx=(np.abs(y-(shY-.75))<.20)&(ax<.95)&vest; L_=np.zeros_like(tx)
            L_=text_mask('POLICÍA',np.where(front,x,-x),y,.0,shY-.72,1.75,.46)&vest; col=np.where(L_[...,None],H('#f0f2f4'),col); rgh=np.where(L_,.4,rgh)
            bd=np.hypot(x-1.0,(y-(shY-1.25))*.85)<.15; col=np.where((bd&front&vest)[...,None],H('#d8b04a'),col)
            pa=(~tor)&(armT>.10)&(armT<.5)&m&(np.abs(N[...,0])>.35); r=np.hypot(armT-.30,(z-J('LeftArm')[2])*.35); col=np.where((pa&(r<.11))[...,None],H('#2f7f93'),col); col=np.where((pa&(r<.06))[...,None],H('#e9c65a'),col)
        elif role=='policepants':
            fab(H('#182032'),m,.85,.9,.06,.05); lo,hi=bounds(m); st=(np.abs(z-legz(x,y))<.09)&(outer>.2)&m&(legT>.03); col=np.where(st[...,None],H('#2f7f93'),col)
            bl=(y>hi-.36)&m; col=np.where(bl[...,None],H('#0d0e10'),col); rgh=np.where(bl,.45,rgh); bk=bl&(ax<.17)&front; col=np.where(bk[...,None],H('#c9ccd0'),col)
        elif role=='shorts': denim(m,'#54749f',.6)
        elif role=='blouse':
            fab(H('#eceae6'),m,.7,.9,.04,.045); line(m*front,x-.05,.02,.012); line(m*1.0,armW-.45,.05,.012,None,.7)
        elif role=='skirt': fab(H('#cfcfd2'),m,.8,.35,.04,.03); lo,hi=bounds(m); line(m*(~front),x,.02,.02); line(m*1.0,y-(hi-.25),.02,.012)
        elif role=='sporttop': fab(H('#e6e6e6'),m,.65,.3,.04,.02); t=(np.abs(N[...,0])>.75)&m&tor; col=np.where(t[...,None],col*.35,col)
        elif role=='leggings':
            fab(H('#30343c'),m,.6,.35,.05,.02); t=(np.abs(z-legz(x,y)-.05)<.10)&(outer>.15)&m; col=np.where(t[...,None],H('#7fd0c4'),col)
    # ------------------------------------------------ shoes
    m=K==2
    if m.any():
        fy=y[m].min(); o=spec['shoes']; dress=o in('shoes01','shoes04'); boot=o=='shoes03'
        sole=y<fy+(.22 if not dress else .13); sock=y>J('LeftFoot')[1]+(.05 if not boot else .35)
        base=H({'shoes01':'#2e211a','shoes04':'#1d1a1c','shoes03':'#2b2521'}.get(o,'#e2e1dd')); cc=np.broadcast_to(base,col.shape)*(1+(fbm(P*3,3,95)-.5)*.25)[...,None]
        if not dress and not boot:
            acc=H('#2f3e52'); s1=(np.sin((z*1.0+y*1.6)*7)>.55)&(np.abs(N[...,0])>.55)&(y>fy+.35); cc=np.where(s1[...,None],acc,cc); lc=(np.sin(z*30)>0)&(N[...,1]>.35)&(z>.5)&(z<1.35)&(np.abs(ax-np.abs(J('LeftFoot')[0]))<.2); cc=np.where(lc[...,None],H('#f4f4f2'),cc); toe=(z>1.85); cc=np.where(toe[...,None],cc*.92,cc)
        col=np.where(m[...,None],cc,col); col=np.where((m&sole)[...,None],H('#d9d7d0') if not(dress or boot) else H('#141210'),col); col=np.where((m&sock)[...,None],(H('#e6e4df') if not dress else (H(spec['skin'])*.92 if spec.get('socks') else H('#23242a'))),col); rgh=np.where(m,.35 if dress else .7,rgh); hgt=np.where(m,noise3(P*9,97)*.01,hgt)
        grime=np.clip((fy+.35-y)*2.2,0,.5)*fbm(P*4,3,98); col=np.where(m[...,None],col*(1-grime)[...,None],col)
    # ------------------------------------------------ hair
    m=K==3; ht=J('HeadTop'); hc=(J('Head')+ht)/2; hair=H('#8a7a6c')
    vx,vy,vz=x-hc[0],y-(ht[1]+.15),z-hc[2]+.15
    ang=np.arctan2(vx,vz); st=noise3(np.stack([ang*26,y*1.1,vz*0+3],-1),101)*.5+noise3(np.stack([ang*70,y*1.6,vz*0+7],-1),102)*.35+noise3(np.stack([x*30,y*1.2,z*30],-1),103)*.3
    s_=np.clip(st/1.15,0,1); cc=hair*(.35+.95*s_)[...,None]*(1+.15*(fbm(P*2,3,104)-.5))[...,None]; col=np.where(m[...,None],cc,col); rgh=np.where(m,.50+.2*(1-s_),rgh); hgt=np.where(m,s_*.035,hgt)
    # ------------------------------------------------ hats
    m=K==4
    if m.any():
        if spec.get('helmet'): cc=np.broadcast_to(H('#e8b92c'),col.shape)*(1+(fbm(P*3,3,111)-.5)*.2)[...,None]; col=np.where(m[...,None],cc,col); rgh=np.where(m,.35,rgh); rd=np.exp(-((ax-.18)/.05)**2)+np.exp(-(ax/.05)**2); hgt=np.where(m,rd*.03,hgt)
        elif spec.get('fedora'):
            cc=np.broadcast_to(H('#d9cfb8'),col.shape)*(.86+.2*(np.sin(x*40)*np.sin(z*40+y*40)>0))[...,None]; col=np.where(m[...,None],cc,col); yb=np.percentile(y[m],35); b=(y>yb+.02)&(y<yb+.30)&m&(np.hypot(x,z-hc[2])<1.05); col=np.where(b[...,None],H('#33241c'),col); rgh=np.where(m,.85,rgh)
        else:
            base=H('#1c2740') if spec['outfit']=='police' else H('#dcd8d0'); cc=np.broadcast_to(base,col.shape)*(1+weave*.2)[...,None]; col=np.where(m[...,None],cc,col); a=np.arctan2(x,z-hc[2]); sm_=np.exp(-((((a/(math.pi/3))%1)-.5)*2/.05)**2); hgt=np.where(m,-sm_*.015,hgt)
            f=front&m&(ax<.30)&(y>J('Head')[1]+1.35)
            if spec['outfit']=='police': r=np.hypot(x,(y-(c['eyeL'][1]+.80))); col=np.where((m&front&(r<.20))[...,None],H('#d8b04a'),col); col=np.where((m&front&(r<.11))[...,None],H('#2f7f93'),col)
            else: r=np.hypot(x,(y-(c['eyeL'][1]+.80))); col=np.where((m&front&(r<.24)&(np.sin(y*24)>0))[...,None],H('#c4552e'),col)
    # ------------------------------------------------ eyes
    m=K==5
    if m.any():
        for e in(c['eyeL'],c['eyeR']):
            d=P-e; r=np.linalg.norm(d,axis=-1); near=m&(r<.45); dn=d/np.maximum(r,1e-6)[...,None]; gz=np.array([0,-.02,1.0]);gz/=np.linalg.norm(gz); a=np.arccos(np.clip(dn@gz,-1,1)); th=np.arctan2(dn[...,1],dn[...,0])
            white=H('#dcd6cf')*(1-.12*np.clip(a-.6,0,1))[...,None]; iris=mix(np.broadcast_to(H('#2c180d'),col.shape),np.broadcast_to(H('#7a4a26'),col.shape),np.clip(noise3(np.stack([th*9,a*10,a*0],-1),121)*.9,0,1)); cc=np.where((a<.46)[...,None],iris,white); cc=np.where(((a>.40)&(a<.47))[...,None],H('#170d08'),cc); cc=np.where((a<.19)[...,None],H('#050404'),cc)
            gl=np.linalg.norm(dn-np.array([.16,.22,.96]),axis=-1)<.09; cc=np.where(gl[...,None],np.array([.95,.95,.95]),cc); col=np.where(near[...,None],cc,col); rgh=np.where(near,.12,rgh)
    # ------------------------------------------------ skin
    m=K==0
    tt,ba=c['tt'],c['ba']; VI=c['VI']
    def fmap(n): f=B.feat(n); return (f[VI[tt]]*ba).sum(-1)*m
    sk=H(spec['skin']); n1=fbm(P*2.4,4,131);n2=fbm(P*11,3,132); cc=np.broadcast_to(sk,col.shape)*(1+(n1-.5)*.16+(n2-.5)*.12)[...,None]
    red=np.clip(fmap('cheek/l-cheek-volume-incr')+fmap('cheek/r-cheek-volume-incr'),0,1)*.45+np.clip(fmap('nose/nose-point-up'),0,1)*.55+np.clip(fmap('ears/l-ear-scale-incr')+fmap('ears/r-ear-scale-incr'),0,1)*.5
    cc=cc*(1+red[...,None]*np.array([.10,-.13,-.12])); rgS=np.full((S,S),.56)-.12*np.clip(fmap('nose/nose-point-up'),0,1)
    lu=fmap('mouth/mouth-upperlip-volume-incr');ll=fmap('mouth/mouth-lowerlip-volume-incr'); lip=np.clip(sm(.28,.60,np.maximum(lu,ll)),0,1)
    lc=H(spec['lips']) if spec.get('lips') else sk*np.array([.80,.50,.48]); cc=mix(cc,np.broadcast_to(lc,col.shape)*(1+(n2-.5)*.3)[...,None],lip*(.85 if spec.get('lips') else .62)); rgS=rgS-lip*.18
    eL,eR=c['eyeL'],c['eyeR']; de=np.minimum(np.linalg.norm(P-eL,axis=-1),np.linalg.norm(P-eR,axis=-1)); hd=y>J('Head')[1]-.6
    cc=cc*(1-(.20 if spec['g']=='male' else .08)*np.exp(-((de-.20)/.13)**2)*hd)[...,None]
    lid=sm(.205,.172,de)*hd*m; 
    if spec['g']=='female': cc=mix(cc,np.broadcast_to(H('#1b1210'),col.shape),np.clip(lid*.95,0,1)); shd=np.exp(-((de-.23)/.05)**2)*(y>eL[1]+.02)*hd; cc=mix(cc,np.broadcast_to(sk*np.array([.45,.34,.32]),col.shape),shd*.18)
    else: cc=mix(cc,np.broadcast_to(H('#2a1b15'),col.shape),np.clip(lid*.6,0,1))
    # eyebrows
    bn='eyebrow001' if spec['g']=='female' else 'eyebrow005'; mh=load_mhclo(ROOT+f'assets/base/eyebrows/{bn}/{bn}.mhclo'); C=fit(mh,V); o=load_obj(ROOT+f'assets/base/eyebrows/{bn}/{bn}.obj'); pts=[]
    for f_ in o[2]:
        q=C[f_]
        for a in np.linspace(.1,.9,5):
            for b in np.linspace(.1,.9,5): pts.append((q[0]*(1-a)+q[1]*a)*(1-b)+(q[-1]*(1-a)+q[2]*a)*b)
    pts=np.array(pts); near=m&hd&(np.abs(y-pts[:,1].mean())<.35)&(z>pts[:,2].min()-.2); bm=np.zeros((S,S))
    if near.any(): d,_=cKDTree(pts).query(P[near]); bm[near]=sm(.062,.018,d) if spec['g']=='male' else sm(.040,.008,d)
    strand=noise3(np.stack([x*34+y*18,y*9,z*0],-1),141); hc_=H(spec.get('haircol','#2a1f18')); old=spec.get('old',0); browc=hc_*(1-old)+H('#b9b4ad')*old
    cc=mix(cc,np.broadcast_to(browc,col.shape),np.clip(bm*(.72+.4*strand),0,1)*.82)
    # beard shadow
    if spec['g']=='male' and spec.get('beard'):
        chin=y; nb=eL[1]-1.05; jawz=J('Head')[2]; fz=(z-jawz); low=sm(nb+.05,nb-.12,y+.16*np.clip(ax-.45,0,1)*-1); reg=low*sm(-.05,.35,fz)*sm(J('Neck')[1]+.35,J('Neck')[1]+.75,y)*(1-lip); must=np.exp(-((y-(eL[1]-1.10))/.10)**2)*(ax<.42)*(z>eL[2]-.1); reg=np.clip(np.maximum(reg,must),0,1); sp=noise3(P*60,151); k=spec['beard']; cc=mix(cc,np.broadcast_to(hc_*(1-old)+H('#cfcac4')*old,col.shape),np.clip(reg*k*(.45+.75*sp),0,.85))
    # scalp under hair
    hp=[p for p in c['parts'] if p['kind'] in('hair',)]
    if spec.get('scalp'):
        mh=load_mhclo(ROOT+f"assets/base/hair/{spec['scalp']}/{spec['scalp']}.mhclo"); q=fit(mh,V); of=load_obj(ROOT+f"assets/base/hair/{spec['scalp']}/{spec['scalp']}.obj")[2]; q=np.concatenate([q]+[(q[[f[0] for f in of]]*(1-a)+q[[f[1] for f in of]]*a)*(1-b)+(q[[f[-1] for f in of]]*(1-a)+q[[f[2] for f in of]]*a)*b for a in(.2,.5,.8) for b in(.2,.5,.8)]); nr=m&hd; ds=np.full((S,S),9.); d,_=cKDTree(q).query(P[nr]); ds[nr]=d; t=sm(.20,.06,ds)*sm(eL[1]-.15,eL[1]+.30,y+.9*(z<J('Head')[2]+.15))*(1-np.clip(fmap('ears/l-ear-scale-incr')+fmap('ears/r-ear-scale-incr'),0,1)*1.6).clip(0,1); cc=mix(cc,np.broadcast_to(hc_*1.25,col.shape)*(.7+.6*noise3(P*45,181))[...,None],np.clip(t,0,1)*.9)
    if hp:
        q=hp[0]['V']; nr=m&hd; ds=np.full((S,S),9.); d,_=cKDTree(q).query(P[nr]); ds[nr]=d; t=sm(.30,.10,ds)*sm(eL[1]+.1,eL[1]+.6,y+.9*(z<J('Head')[2]+.2)); cc=mix(cc,np.broadcast_to(hc_*1.1,col.shape),np.clip(t,0,1)*.85)
    elif spec.get('helmet') is None and not spec.get('cap'): pass
    # age spots and wrinkles
    if old>.3: w=ridge(noise3(np.stack([x*2.0,y*9,z*2],-1),161))**6; cc=cc*(1-.18*w*hd)[...,None]
    hand=np.minimum(np.linalg.norm(P-J('LeftHand'),axis=-1),np.linalg.norm(P-J('RightHand'),axis=-1)); cc=cc*(1-.10*np.exp(-(hand/1.6)**2)*ridge(noise3(P*5,171))**3)[...,None]
    col=np.where(m[...,None],cc,col); rgh=np.where(m,rgS,rgh); hgt=np.where(m,(n2-.5)*.006+noise3(P*38,133)*.0025,hgt)
    c['bottom']=lambda pv:None
    return np.clip(col,0,1),rgh,hgt,None
_tm={}
def text_mask(s,x,y,cx,cy,w,h):
    from PIL import Image, ImageDraw, ImageFont
    if s not in _tm:
        f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',150); b=f.getbbox(s); im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8),0); ImageDraw.Draw(im).text((4-b[0],4-b[1]),s,font=f,fill=255); _tm[s]=np.array(im)
    im=_tm[s]; u=((x-cx)/w+.5)*im.shape[1]; v=(.5-(y-cy)/h)*im.shape[0]; ok=(u>=0)&(v>=0)&(u<im.shape[1]-1)&(v<im.shape[0]-1); o=np.zeros(x.shape,bool); o[ok]=im[v[ok].astype(int),u[ok].astype(int)]>110; return o
