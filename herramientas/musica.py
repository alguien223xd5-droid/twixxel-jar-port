# Música original de Bahía Brava, sintetizada desde cero
import numpy as np, sys, subprocess, os
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
SR=44100; rng=np.random.default_rng(7); OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','audio','')
f=lambda m: 440*2**((m-69)/12)
def env(n,a,d,s,r,dur):
    t=np.arange(n)/SR; e=np.where(t<a,t/max(a,1e-4),s+(1-s)*np.exp(-(t-a)/max(d,1e-4))); rel=np.exp(-np.maximum(0,t-dur)/max(r,1e-4)); return e*rel
def bl_saw(fr,n,ph=0.,det=0.):
    p=(ph+np.cumsum(np.broadcast_to(np.asarray(fr,float),(n,)))/SR)%1.; dt=np.broadcast_to(np.asarray(fr,float),(n,))/SR; y=2*p-1; a=p<dt; x=p[a]/dt[a]; y[a]-=x+x-x*x-1; b=p>1-dt; x=(p[b]-1)/dt[b]; y[b]-=x*x+x+x+1; return y
def sq(fr,n,w=.5): 
    p=np.cumsum(np.broadcast_to(np.asarray(fr,float),(n,)))/SR; a=bl_saw(fr,n); return .5*(a-bl_saw(fr,n,ph=w))
def lp(x,fc,o=2): return sosfilt(butter(o,min(fc,SR*.45)/(SR/2),output='sos'),x)
def hp(x,fc,o=2): return sosfilt(butter(o,fc/(SR/2),'high',output='sos'),x)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a/(SR/2),b/(SR/2)],'band',output='sos'),x)
def barr(x,f0,f1,tau,q=.9): # filtro pasabajos con envolvente (un polo doble por bloques)
    n=len(x); y=np.zeros(n); z1=z2=0.; B=256; t=np.arange(0,n,B)/SR; fc=f1+(f0-f1)*np.exp(-t/tau); zi=np.zeros((1,2))
    for i,k in enumerate(range(0,n,B)):
        s=butter(2,min(fc[i],SR*.45)/(SR/2),output='sos'); y[k:k+B],zi=sosfilt(s,x[k:k+B],zi=zi)
    return y
class Pista:
    def __init__(s,bpm,comp,sub=4): s.spb=60/bpm; s.st=s.spb/sub; s.bar=s.spb*4; s.n=int((comp*s.bar)*SR); s.T=s.n+SR*3; s.b={}; s.sw=0
    def bus(s,k):
        if k not in s.b: s.b[k]=np.zeros((2,s.T),np.float32)
        return s.b[k]
    def t(s,bar,pos): 
        sw=s.sw*s.st if int(pos)%2==1 else 0
        return bar*s.bar+pos*s.st+sw
    def put(s,k,t,x,v=1.,pan=0.,hum=.004):
        i=int(max(0,t+rng.normal(0,hum))*SR); B=s.bus(k); n=min(len(x),s.T-i); 
        if n<=0: return
        l=np.cos((pan+1)*np.pi/4)*1.2; r=np.sin((pan+1)*np.pi/4)*1.2; B[0,i:i+n]+=x[:n]*v*l; B[1,i:i+n]+=x[:n]*v*r
    def mezcla(s,g,rev=None,gan=1.,side=None):
        o=np.zeros((2,s.T))
        ir=None
        for k,B in s.b.items():
            x=B.astype(np.float64)*g.get(k,1.)
            if side and k in side[1]: x*=side[0][:s.T]
            o+=x
            if rev and k in rev:
                if ir is None: 
                    L=int(1.9*SR); e=np.exp(-np.arange(L)/SR*3.3); ir=np.stack([lp(rng.normal(size=L)*e,5200),lp(rng.normal(size=L)*e,5200)]); ir[:,:int(.012*SR)]=0; ir/=np.sqrt((ir**2).sum(1,keepdims=True))
                w=np.stack([fftconvolve(hp(x[c],160),ir[c])[:s.T] for c in(0,1)]); o+=w*rev[k]
        # la cola se suma al comienzo para que el bucle sea continuo
        m=o[:,:s.n].copy(); q=s.T-s.n; m[:,:q]+=o[:,s.n:s.n+q]; m=np.stack([hp(np.concatenate([c[-SR:],c]),32)[SR:] for c in m]); m=np.stack([c+.75*hp(np.concatenate([c[-SR:],c]),3200)[SR:] for c in m]); m*=gan/np.sqrt((m**2).mean())*.17; m=np.tanh(m*1.15)/1.0; return m*.93/np.abs(m).max()
# ---- batería
def bombo(v=1,f0=128,f1=46,d=.34,cl=.5):
    n=int(.6*SR); t=np.arange(n)/SR; fr=f1+(f0-f1)*np.exp(-t/.028); x=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/d); x[:600]+=rng.normal(size=600)*np.exp(-np.arange(600)/90)*cl*.5; return np.tanh(x*1.7)*v
def caja(v=1,d=.13,fr=186,ton=.5):
    n=int(.45*SR); t=np.arange(n)/SR; x=bp(rng.normal(size=n),900,9000)*np.exp(-t/d)*.9+np.sin(2*np.pi*(fr*t+20*np.exp(-t/.02)*t))*np.exp(-t/.075)*ton; return np.tanh(x*1.4)*v
def plato(v=1,d=.035,fc=7200):
    n=int(min(.9,d*8)*SR)+200; t=np.arange(n)/SR; return hp(rng.normal(size=n),fc,4)*np.exp(-t/d)*v*.8
def palma(v=1):
    n=int(.35*SR); t=np.arange(n)/SR; x=bp(rng.normal(size=n),850,5200); e=np.exp(-t/.085); 
    for k in(0,.011,.023): e+=1.4*np.exp(-np.maximum(0,t-k)/.005)*(t>=k)
    return x*e*v*.5
def conga(fr,v=1,d=.16,sl=0.):
    n=int(.5*SR); t=np.arange(n)/SR; x=np.sin(2*np.pi*np.cumsum(fr*(1+.10*np.exp(-t/.018)))/SR)*np.exp(-t/d)+.35*np.sin(2*np.pi*fr*2.27*t)*np.exp(-t/(d*.35)); x[:900]+=bp(rng.normal(size=900),900,6000)*np.exp(-np.arange(900)/120)*(.35+sl); return x*v*.8
def guira(v=1,d=.055,a=.004):
    n=int(.22*SR); t=np.arange(n)/SR; x=hp(rng.normal(size=n),4200)*(np.sin(2*np.pi*92*t)>-.2); return x*np.minimum(t/a,1)*np.exp(-np.maximum(0,t-a)/d)*v*.6
def clave(v=1,fr=2480): n=int(.12*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*fr*t)*np.exp(-t/.018)*v*.6
def campana(v=1,fr=560): n=int(.4*SR); return bp(sq(fr,n)+sq(fr*1.483,n),500,6500)*np.exp(-np.arange(n)/SR/.075)*v*.5
def timbal(fr,v=1): n=int(.4*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*fr*(1+.05*np.exp(-t/.02))*t)*np.exp(-t/.13)+hp(rng.normal(size=n),2500)*np.exp(-t/.03)*.35)*v*.8
# ---- instrumentos
def acordeon(m,dur,v=1):
    n=int((dur+.10)*SR); fr=f(m)*(1+.0028*np.sin(2*np.pi*5.2*np.arange(n)/SR)); x=sq(fr,n,.42)+.8*sq(fr*1.0065,n,.36)+.45*bl_saw(fr*.997,n)+.25*sq(fr*2.004,n,.3); return bp(x,240,4300,1)*env(n,.018,.5,.82,.025,dur)*v*.34
def gaita(m,dur,v=1):
    n=int((dur+.15)*SR); t=np.arange(n)/SR; fr=f(m)*(1+.006*np.sin(2*np.pi*5.6*t)*np.minimum(1,t/.25)-.03*np.exp(-t/.02)); ph=2*np.pi*np.cumsum(fr)/SR; x=np.sin(ph)+.28*np.sin(2*ph)+.12*np.sin(3*ph); so=bp(rng.normal(size=n),1200,5200)*.10; return (x+so)*env(n,.035,.4,.85,.05,dur)*v*.5
def bajo(m,dur,v=1,br=520,tipo=0):
    n=int((dur+.08)*SR); fr=f(m); x=bl_saw(fr,n)*.7+np.sin(2*np.pi*fr*np.arange(n)/SR)*.9 if tipo==0 else sq(fr,n,.5)*.5+np.sin(2*np.pi*fr*np.arange(n)/SR); x=barr(x,br*3.2,br*.7,.09); return x*env(n,.004,.28,.62,.03,dur)*v*.7
def sub808(m,dur,v=1): n=int((dur+.25)*SR); t=np.arange(n)/SR; fr=f(m)*(1+.6*np.exp(-t/.018)); return np.tanh(np.sin(2*np.pi*np.cumsum(fr)/SR)*1.8)*env(n,.003,.55,.35,.09,dur)*v*.75
def cuerda(m,dur,v=1,br=.5,dec=.996): # cuerda pulsada
    fr=f(m); N=SR/fr; L=int(N); n=int((dur+.9)*SR); x=np.zeros(n); e=lp(rng.uniform(-1,1,L+2),1500+br*7000); e-=e.mean(); x[:L+2]=e; fra=N-L; a=np.zeros(L+3); a[0]=1; g=dec**(1 if fr>200 else 1.0); a[L]=-g*.5*(1-fra)*1.0-g*.5*(1-fra)*0; a[L+1]=-g*.5; a[L+2]=-g*.5*fra; s=-(a[L]+a[L+1]+a[L+2]); a[L:L+3]*=g/s if s>0 else 1; y=lfilter([1.],a,x); y=y/max(1e-6,np.abs(y[:4000]).max()); r=np.exp(-np.maximum(0,np.arange(n)/SR-dur)/.12); return y*r*v*.6
def rhodes(m,dur,v=1):
    n=int((dur+.5)*SR); t=np.arange(n)/SR; fr=f(m); i=.9*np.exp(-t/.35)*(.4+v); x=np.sin(2*np.pi*fr*t+i*np.sin(2*np.pi*fr*t))+.16*np.sin(2*np.pi*fr*14*t)*np.exp(-t/.05)*v; return x*env(n,.004,1.3,.18,.18,dur)*(1+.14*np.sin(2*np.pi*4.6*t))*v*.36
def pad(m,dur,v=1,fc=1500):
    n=int((dur+.8)*SR); x=sum(bl_saw(f(m)*d,n,ph=rng.random()) for d in(.9935,1.,1.0062,2.001)); return lp(x,fc)*env(n,.35,9,.95,.45,dur)*v*.12
def lider(m,dur,v=1,m0=None,fc=3600):
    n=int((dur+.25)*SR); t=np.arange(n)/SR; fr=np.full(n,f(m)); 
    if m0: fr=f(m)+(f(m0)-f(m))*np.exp(-t/.03)
    fr=fr*(1+.0055*np.sin(2*np.pi*5.4*t)*np.clip((t-.18)/.3,0,1)); x=bl_saw(fr,n)+bl_saw(fr*1.007,n,.3)+.5*sq(fr*.5,n); return barr(x,fc,fc*.45,.4)*env(n,.012,.6,.75,.10,dur)*v*.24
def arpe(m,dur,v=1,fc=3000): n=int((dur+.2)*SR); x=sq(f(m),n,.32)+.5*bl_saw(f(m)*1.004,n); return barr(x,fc,500,.07)*env(n,.003,.16,.12,.07,dur)*v*.34
def marimba(m,dur,v=1): n=int(.7*SR); t=np.arange(n)/SR; fr=f(m); return (np.sin(2*np.pi*fr*t)*np.exp(-t/.26)+.42*np.sin(2*np.pi*fr*3.93*t)*np.exp(-t/.05)+.15*np.sin(2*np.pi*fr*9.2*t)*np.exp(-t/.02))*v*.6
def metal(ms,dur,v=1):
    n=int((dur+.12)*SR); x=0
    for m in ms: x=x+bl_saw(f(m),n,rng.random())+bl_saw(f(m)*1.005,n,rng.random())
    return barr(x/len(ms),4800,1500,.16)*env(n,.022,.3,.7,.05,dur)*v*.36
def piano(m,dur,v=1):
    n=int((dur+.35)*SR); t=np.arange(n)/SR; fr=f(m); x=0
    for k in range(1,9): x=x+np.sin(2*np.pi*fr*k*np.sqrt(1+.0004*k*k)*t+k)*np.exp(-t*(1.2+.75*k)*(fr/260)**.35)/k**1.15
    x[:400]+=rng.normal(size=400)*np.exp(-np.arange(400)/60)*.12; return x*env(n,.002,3,.9,.08,dur)*v*.42
def bomba(p,pat,d=.75,rel=.16): # compresión lateral al ritmo del bombo
    e=np.ones(p.T); 
    for b in range(int(p.T/SR/p.bar)+1):
        for s in pat:
            i=int((b*p.bar+s*p.st)*SR); L=int(.30*SR); j=min(p.T,i+L)
            if i<p.T: e[i:j]=np.minimum(e[i:j],1-d*np.exp(-np.arange(j-i)/SR/rel))
    return e
def mel(p,k,ins,b0,notas,v=1.,pan=0.,tr=0,leg=.92,**q):
    a=None
    for i,(pos,m,d) in enumerate(notas):
        kw=dict(q); 
        if ins is lider: kw['m0']=a
        p.put(k,p.t(b0+pos//16,pos%16),ins(m+tr,d*p.st*leg,v*(.9+.1*(pos%4==0)),**kw),1,pan); a=m+tr
def guarda(nom,m,p):
    import wave; w=wave.open('/tmp/_m.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); ex=int(.6*SR); y=np.concatenate([m[:,-int(.1*SR):],m,m[:,:ex]],1); w.writeframes((np.clip(y.T,-1,1)*32000).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/_m.wav','-c:a','libmp3lame','-b:a','104k','-ar','44100',OUT+nom+'.mp3'],check=True); print(nom,round(p.n/SR,3),'s',os.path.getsize(OUT+nom+'.mp3')>>10,'KB'); return round(p.n/SR,4)
# ================================================================ emisoras
def marea(): # cumbia electrónica
    p=Pista(94,40); Am,G,F,E=(57,60,64),(55,59,62),(53,57,60),(52,56,59,62); PR=[Am,Am,G,G,F,F,E,Am]; A=[(0,76,3),(3,74,1),(4,72,2),(6,69,2),(8,72,2),(10,74,2),(12,76,4),(16,79,3),(19,76,1),(20,74,2),(22,72,2),(24,74,6),(32,74,3),(35,72,1),(36,71,2),(38,67,2),(40,71,2),(42,72,2),(44,74,4),(48,77,3),(51,74,1),(52,72,2),(54,71,2),(56,72,6),(64,72,3),(67,74,1),(68,72,2),(70,69,2),(72,65,2),(74,69,2),(76,72,4),(80,81,3),(83,79,1),(84,77,2),(86,76,2),(88,77,4),(92,74,4),(96,76,2),(98,80,2),(100,83,2),(102,80,2),(104,76,2),(106,74,2),(108,71,4),(112,72,2),(114,71,2),(116,69,8)]
    B=[(2,69,2),(4,72,2),(6,76,4),(12,74,2),(14,72,2),(16,74,4),(22,71,2),(24,67,6),(34,65,2),(36,69,2),(38,72,4),(44,71,2),(46,69,2),(48,71,4),(54,68,2),(56,64,6),(66,69,2),(68,72,2),(70,76,4),(76,77,2),(78,76,2),(80,74,4),(86,71,2),(88,74,6),(98,72,2),(100,71,2),(102,69,2),(104,68,2),(106,71,2),(108,76,4),(112,69,10)]; PB=[Am,G,F,E,Am,G,E,Am]
    for b in range(40):
        s='i' if b<4 else 'A' if b<12 else 'B' if b<20 else 'A' if b<28 else 'q' if b<32 else 'B'; k=(b-4)%8 if b<28 else (b-28)%4 if b<32 else (b-32)%8; ch=(PB if s=='B' else PR)[k] if s not in 'q' else [Am,F,E,Am][k]; r=ch[0]-12
        for q in range(4):
            p.put('per',p.t(b,q*4),guira(1.,.075),.50,.35); p.put('per',p.t(b,q*4+2),guira(.6,.035),.42,.35); p.put('per',p.t(b,q*4+3),guira(.7,.035),.42,.35)
        for q in(4,12): p.put('per',p.t(b,q),conga(330,1,.10,.5),.42,-.3)
        if s!='q' or k==3:
            for q in(0,8): p.put('bom',p.t(b,q),bombo(1,110,48,.26),.80)
            for q,fr,v in((6,205,.7),(7,205,.45),(10,262,.6),(14,205,.8),(15,262,.5)): p.put('per',p.t(b,q),conga(fr,v,.19),.55,-.2)
        if s in 'AB':
            for q in(4,12): p.put('per',p.t(b,q),palma(.8),.36,.1)
        if b%8==7:
            for i,q in enumerate((8,9,10,11,12,13,14,15)): p.put('per',p.t(b,q),timbal(300+18*(i%3)*4-6*i,.55+.05*i),.45,.2)
        for q,o,d in((0,0,6),(8,7,3.4),(12,12 if b%2 else 0,3.4)): p.put('baj',p.t(b,q),bajo(r+o,d*p.st,1,430),.95)
        if s!='i':
            for q in(2,6,10,14): [p.put('aco',p.t(b,q),acordeon(m+12,1.3*p.st,.6),.36,-.35) for m in ch]
        if s in 'qi': [p.put('pad',p.t(b,0),pad(m,p.bar*.96,1,1300),.8,(-1)**i*.5) for i,m in enumerate(ch)]
    mel(p,'mel',acordeon,4,A,1,.12); mel(p,'mel2',gaita,12,B,1,-.1,12); mel(p,'mel',acordeon,20,A,1,.12); mel(p,'mel',acordeon,20,A,.45,.4,-12 if 0 else 3 if 0 else 0); mel(p,'mel2',gaita,28,[(0,76,6),(8,79,2),(10,76,2),(12,74,4),(16,77,6),(24,76,2),(26,72,6),(32,71,6),(40,74,2),(42,71,2),(44,68,4),(48,69,12)],.8,-.1,12); mel(p,'mel2',gaita,32,B,1,-.1,12); mel(p,'mel',acordeon,32,B,.55,.3)
    return guarda('marea',p.mezcla(dict(bom=.9,per=.62,baj=.80,aco=.62,mel=.95,mel2=.62,pad=.5),dict(per=.10,aco=.16,mel=.20,mel2=.34,pad=.3)),p)
def neon(): # sintetizadores nocturnos
    p=Pista(106,40); C=[(52,59,62,66),(48,55,59,64),(57,60,64,67),(47,54,57,62)]; L=[(0,71,6),(6,74,2),(8,78,6),(14,76,2),(16,76,10),(28,74,2),(30,72,2),(32,72,6),(38,76,2),(40,79,6),(46,78,2),(48,74,8),(58,69,3),(61,71,3),(64,71,6),(70,78,2),(72,83,6),(78,81,2),(80,79,8),(90,76,2),(92,74,4),(96,76,4),(100,72,4),(104,69,4),(108,67,4),(112,66,10),(124,69,4)]; L2=[(0,83,4),(6,81,2),(8,79,4),(14,78,2),(16,79,4),(22,76,2),(24,71,8),(32,72,4),(38,74,2),(40,76,4),(46,79,2),(48,78,6),(56,74,8),(64,83,4),(70,86,2),(72,83,4),(78,79,2),(80,76,12),(96,81,4),(102,79,2),(104,76,4),(110,74,2),(112,74,4),(118,71,2),(120,69,8)]
    for b in range(40):
        ch=C[(b//2)%4]; s=0 if b<4 else 1 if b<12 else 2 if b<20 else 3 if b<24 else 4 if b<32 else 5; r=ch[0]-12
        if s!=0 and s!=3: 
            for q in(0,8) if s<4 else (0,4,8,12): p.put('bom',p.t(b,q),bombo(1,150,48,.22),.85)
            for q in(4,12): p.put('caj',p.t(b,q),caja(1,.16),.72)
        for q in range(16):
            if s>0: p.put('hat',p.t(b,q),plato(.75 if q%4==2 else .35,.05 if q%4==2 else .022),.30,.15)
            if s!=3 or 1:
                if q%2==0: p.put('baj',p.t(b,q),bajo(r+(12 if q%8==6 else 0),1.5*p.st,.9,620,1),.80 if s else .55)
            o=[0,1,2,3,2,1,3,2][q%8]; p.put('arp',p.t(b,q),arpe(ch[o]+12+(12 if (q//8+b)%2 and o==0 else 0),.9*p.st,.9,1500+90*(b%16)*1.8),.42,.55*np.sin(q*.785))
        if b%2==0: [p.put('pad',p.t(b,0),pad(m+(0 if i else 0),p.bar*1.95,1,1100+500*(s in(2,5))),.9,(-1)**i*.6) for i,m in enumerate(ch)]
        if b%8==7:
            for i in range(6): p.put('caj',p.t(b,10+i),timbal(260-26*i,.8),.5,-.4+.16*i)
    mel(p,'lid',lider,4,L,1,.05); mel(p,'lid',lider,12,L2,1,-.05); mel(p,'lid',lider,24,L,1,.05); mel(p,'lid',lider,24,[(a,m-5 if 0 else m-12,d) for a,m,d in L],.5,-.3); mel(p,'lid',lider,32,L2,1,-.05)
    return guarda('neon',p.mezcla(dict(bom=1.,caj=.8,hat=.7,baj=.78,arp=.7,pad=.8,lid=.92),dict(caj=.35,arp=.25,pad=.25,lid=.38),1.,(bomba(p,(0,8),.55),('baj','pad','arp'))),p)
def brava(): # ritmo urbano con marimba y metales
    p=Pista(92,36); C=[(55,58,62),(51,55,58),(58,62,65),(53,57,60)]; R=[(0,74,2),(3,70,1),(4,67,2),(7,70,1),(8,74,2),(11,77,1),(12,74,3),(16,75,2),(19,70,1),(20,67,2),(23,70,1),(24,75,2),(27,79,1),(28,75,3),(32,77,2),(35,74,1),(36,70,2),(39,74,1),(40,77,2),(43,82,1),(44,77,3),(48,77,2),(51,72,1),(52,69,2),(55,72,1),(56,74,2),(59,72,1),(60,69,3)]
    Z=[(0,79,3),(4,82,2),(6,79,2),(8,77,3),(12,74,4),(18,75,2),(20,77,2),(22,79,2),(24,75,6),(32,74,3),(36,77,2),(38,74,2),(40,70,3),(44,72,4),(50,74,2),(52,72,2),(54,69,2),(56,67,6)]
    for b in range(36):
        ch=C[b%4]; s=0 if b<4 else 1 if b<12 else 2 if b<20 else 3 if b<24 else 4; r=ch[0]-24
        if s!=3 or b==23:
            for q in(0,4,8,12): p.put('bom',p.t(b,q),bombo(1,120,47,.24),.92)
            for q in(3,6,11,14): p.put('caj',p.t(b,q),caja(.8 if q in(6,14) else .65,.07,230,.7),.66,.08)
        for q in range(16):
            if q%2==0 or rng.random()<.25: p.put('hat',p.t(b,q),plato(.5 if q%4 else .75,.02),.26,-.25)
        if s in(2,4): 
            for q in(4,12): p.put('caj',p.t(b,q),palma(.9),.42,-.1)
            for q in(2,7,10,15): p.put('per',p.t(b,q),conga(300 if q%2 else 230,.7,.12),.45,.4)
        if s: 
            for q,o,d in((0,0,3),(3,0,2.6),(6,0,2),(8,0,3),(11,12,1.4),(14,7,1.6)): p.put('baj',p.t(b,q),sub808(r+12+o,d*p.st,1),.95)
        for q in(2,5,10,13) if s!=3 else (0,): [p.put('pia',p.t(b,q),piano(m+12,(1.4 if s!=3 else 14)*p.st,.7),.34,.3-.25*i) for i,m in enumerate(ch)]
        if s==4 or s==2:
            if b%4==3: p.put('met',p.t(b,8),metal([m+12 for m in ch],2*p.st,1),.62,.2); p.put('met',p.t(b,11),metal([m+12 for m in ch],1.2*p.st,1),.62,.2); p.put('met',p.t(b,14),metal([m+14 for m in ch],1.8*p.st,1),.62,.2)
        if s==3: [p.put('pad',p.t(b,0),pad(m,p.bar*.97,1,900),1.,(-1)**i*.5) for i,m in enumerate(ch)]
    for b in(0,4,8,12,16,24,28,32): mel(p,'mar',marimba,b,R,.9 if b not in(12,16) else .6,-.15)
    for b in(12,16,28,32): mel(p,'lid',gaita,b,Z,1,.1)
    mel(p,'lid',lider,20,[(0,67,8),(8,70,8),(16,75,8),(24,74,8),(32,77,8),(40,74,6),(46,72,2),(48,72,8),(56,69,8)],.8,0.,0,.95,fc=2200)
    return guarda('brava',p.mezcla(dict(bom=1.,caj=.75,hat=.6,per=.6,baj=.82,pia=.72,mar=.82,lid=.72,met=.8,pad=.7),dict(caj=.10,pia=.18,mar=.26,lid=.34,met=.28,pad=.3),1.,(bomba(p,(0,4,8,12),.42,.10),('baj','pad','pia'))),p)
def lento(): # bossa tranquila para la madrugada
    p=Pista(78,28); p.sw=.16; C=[(53,57,60,64,67),(52,55,58,62),(45,55,61,64),(50,53,57,60,64),(55,58,62,65,69),(48,58,62,64,69),(53,57,60,64),(48,56,62,64)]; L=[(4,72,3),(7,74,1),(8,76,4),(14,74,2),(16,74,6),(24,70,4),(28,67,4),(33,69,3),(36,73,3),(40,76,6),(48,77,5),(54,76,2),(56,72,6),(66,74,3),(70,77,2),(72,81,5),(78,79,2),(80,76,8),(92,74,4),(96,72,10),(112,74,3),(116,72,3),(120,68,6)]; L2=[(0,81,4),(6,79,2),(8,76,6),(18,74,2),(20,76,2),(22,79,4),(28,77,4),(32,76,5),(38,73,2),(40,69,7),(50,72,2),(52,74,2),(54,77,2),(56,76,6),(64,74,4),(70,70,2),(72,69,6),(82,72,2),(84,74,2),(86,76,6),(96,72,12),(116,67,3),(120,69,6)]
    for b in range(28):
        ch=C[b%8]; r=ch[0]-12 if ch[0]>50 else ch[0]
        for q,v in((0,.8),(3,.45),(6,.75),(10,.6),(13,.45)): [p.put('gui',p.t(b,q),cuerda(m,2.2*p.st,v*(.75+.25*rng.random()),.30,.9955),.34,-.35) for m in ch[1:]]
        for q,o,d in((0,0,5.5),(6,7,1.8),(8,7,5.5),(14,0,1.8)): p.put('baj',p.t(b,q),bajo(r+o-(12 if r>47 else 0),d*p.st,.9,300),.86)
        if b>=4:
            for q in(0,6,8,14): p.put('bom',p.t(b,q),bombo(.8,82,46,.18,.1),.55)
            for q in((0,3,6,10,13) if b%2==0 else (2,4,8,11,14)): p.put('per',p.t(b,q),clave(.7,1720),.26,.35)
        for q in range(16): p.put('per',p.t(b,q),plato(.55 if q%4==0 else .28,.03,8200),.20,.2,.006)
        if b>=12: [p.put('rho',p.t(b,q),rhodes(m,d*p.st,.62),.36,.3-.15*i) for i,m in enumerate(ch[1:]) for q,d in((2,5),(9,6))]
    mel(p,'mel',rhodes,4,L,1,.1,0); mel(p,'mel',gaita,12,L2,.85,0.,0); mel(p,'mel',rhodes,20,L,1,.1,0)
    n=p.T; cr=np.zeros(n); k=rng.integers(0,n,900); cr[k]=rng.normal(size=900)*.35; cr=lp(cr,5000)+lp(rng.normal(size=n),2600)*.006; p.put('vin',0,cr,.35,0)
    return guarda('lento',p.mezcla(dict(gui=.95,baj=.8,bom=.7,per=.55,rho=.75,mel=.95,vin=.3),dict(gui=.18,rho=.2,mel=.32,per=.12)),p)
def tema(): # menú: guitarra y mar
    p=Pista(84,24); C=[(50,57,62,65,69),(46,53,58,62,65),(53,60,65,69,72),(48,55,60,64,67)]*3+[(55,58,62,67,70),(50,57,62,65,69),(46,53,58,62,65),(45,52,57,61,64)]*3; L=[(0,69,6),(6,72,2),(8,74,8),(16,74,4),(20,72,4),(24,70,8),(32,69,6),(38,72,2),(40,77,6),(46,76,2),(48,76,12),(64,81,6),(70,79,2),(72,77,8),(80,77,4),(84,74,4),(88,70,8),(96,72,6),(102,74,2),(104,69,8),(112,67,12)]; L2=[(0,74,6),(6,79,2),(8,82,8),(16,81,6),(22,79,2),(24,77,8),(32,77,4),(36,74,4),(40,70,8),(48,73,6),(54,76,2),(56,81,8),(64,82,6),(70,81,2),(72,79,8),(80,77,6),(86,76,2),(88,74,8),(96,77,4),(100,74,4),(104,70,4),(108,69,4),(112,69,14)]
    for b in range(24):
        ch=C[b]; 
        for q in range(16): 
            m=ch[[0,2,3,4,3,2,4,3,1,3,4,2,3,4,2,3][q]]; p.put('gui',p.t(b,q),cuerda(m,3.4*p.st,.85 if q%4==0 else .5,.42,.9972),.52,-.3+.05*(q%5))
        [p.put('pad',p.t(b,0),pad(m,p.bar*.98,1,900+40*b),.85,(-1)**i*.6) for i,m in enumerate(ch[1:])]; p.put('baj',p.t(b,0),bajo(ch[0]-12 if ch[0]>47 else ch[0],10*p.st,.9,240),.8); p.put('baj',p.t(b,10),bajo((ch[0]-12 if ch[0]>47 else ch[0])+7,5*p.st,.7,240),.8)
        if b>=8:
            for q in(0,7,10): p.put('per',p.t(b,q),bombo(.9,90,46,.25,.1),.55)
            for q in(4,12): p.put('per',p.t(b,q),conga(210,.8,.2),.35,.3); p.put('per',p.t(b,q+2),conga(286,.5,.14),.30,.3)
            for q in range(0,16,2): p.put('per',p.t(b,q),plato(.4,.04,8000),.16,-.3)
    mel(p,'mel',gaita,8,L,.9,.05); mel(p,'mel',gaita,16,L2,.95,.05); mel(p,'mel',rhodes,16,L2,.6,-.2,-12)
    return guarda('tema',p.mezcla(dict(gui=.95,pad=.8,baj=.7,per=.75,mel=.85),dict(gui=.3,pad=.3,per=.22,mel=.5)),p)
def caza(): # persecución
    p=Pista(134,32); R=[38,38,41,36,38,38,43,45]; O=[0,0,12,0,0,10,0,12,0,0,7,0,12,0,10,7]
    for b in range(32):
        r=R[(b//2)%8]; s=0 if b<4 else 1 if b<16 else 2 if b<20 else 3
        for q in range(16): p.put('cue',p.t(b,q),lp(bl_saw(f(r+O[q]),int(1.6*p.st*SR))+bl_saw(f(r+O[q])*1.008,int(1.6*p.st*SR),.4),900+60*(b%16))*env(int(1.6*p.st*SR),.004,.09,.25,.03,.8*p.st),.42 if q%4 else .55,.25*(-1)**q)
        if s!=2:
            for q in((0,6,10) if s==1 or s==0 else (0,3,6,8,11,14)): p.put('bom',p.t(b,q),bombo(1,140,50,.2),.95)
            for q in(4,12): p.put('caj',p.t(b,q),caja(1,.12),.8)
            for q in range(16): p.put('hat',p.t(b,q),plato(.6 if q%4==0 else .32,.018),.30,.2)
        for i,q in enumerate((0,3,6,8,10,12,13,14)): p.put('tim',p.t(b,q),timbal([180,240,180,300,240,180,240,300][i],.7),.42,.5*np.sin(i))
        if b%4==0 or s==3 and b%2==0:
            for q,d in((0,3),(6,2),(12,3)): p.put('met',p.t(b,q),metal([r+24,r+31,r+36,r+39],d*p.st,1),.62,.1)
        if b%8 in(6,7): [p.put('met',p.t(b,q),metal([r+24+q//4,r+36+q//4],1.5*p.st,1),.45,-.2) for q in range(0,16,4)]
    M=[(0,74,6),(8,77,6),(16,81,10),(28,79,3),(32,77,6),(40,74,6),(48,72,12),(64,74,6),(72,77,6),(80,82,10),(92,81,3),(96,79,6),(104,76,6),(112,73,14)]; mel(p,'lid',lider,8,M,1,0); mel(p,'lid',lider,20,M,1,0); mel(p,'lid',lider,20,M,.6,.3,-12)
    return guarda('caza',p.mezcla(dict(cue=.95,bom=1.,caj=.8,hat=.5,tim=.6,met=.75,lid=.6),dict(caj=.2,met=.35,lid=.35,tim=.2,cue=.12)),p)
if __name__=='__main__':
    import json; T={}; W=sys.argv[1:] or ['marea','neon','brava','lento','tema','caza']; pj=OUT+'pistas.json'
    if os.path.exists(pj): T=json.load(open(pj))
    for w in W: T[w]=globals()[w]()
    json.dump(T,open(pj,'w'))
