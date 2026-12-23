# Efectos de sonido: recorta y nivela grabaciones CC0 y sintetiza el resto
import numpy as np, subprocess, os, json, wave
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'grabaciones',''); OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','audio',''); SR=32000; rng=np.random.default_rng(3)
def lee(f,mono=True):
    r=subprocess.run(['ffmpeg','-v','error','-i',R+f,'-f','f32le','-ac','1' if mono else '2','-ar',str(SR),'-'],capture_output=True).stdout; y=np.frombuffer(r,np.float32).astype(np.float64); return y if mono else y.reshape(-1,2).T
def rec(x,u=.012): # quita silencio al inicio y al final
    a=np.abs(x); k=np.where(a>u*a.max())[0]; return x[max(0,k[0]-40):k[-1]+200]
def nv(x,p=.89): return x/np.abs(x).max()*p
def fade(x,a=.002,b=.03): n=len(x); x=x.copy(); i=int(a*SR); j=int(b*SR); x[:i]*=np.linspace(0,1,i); x[n-j:]*=np.linspace(1,0,j); return x
def flt(x,fc,t='low',o=2): return sosfilt(butter(o,np.array(fc)/(SR/2),t,output='sos'),x)
def wav(n,x,sr=SR): w=wave.open(OUT+n+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x,-1,1)*32000).astype('<i2').tobytes()); w.close()
def mp3(n,x,br='64k'):
    y=x if x.ndim==2 else x[None]; w=wave.open('/tmp/_s.wav','wb'); w.setnchannels(y.shape[0]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y.T,-1,1)*32000).astype('<i2').tobytes()); w.close(); subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/_s.wav','-c:a','libmp3lame','-b:a',br,OUT+n+'.mp3'],check=True)
def bucle(x,T,cr=.6): # bucle con fundido cruzado; devuelve material periódico con margen
    n=int(T*SR); c=int(cr*SR); s=x[...,:n+c].copy(); w=np.sqrt(np.linspace(0,1,c)); s[...,:c]=s[...,:c]*w+x[...,n:n+c]*np.sqrt(np.linspace(1,0,c)); y=s[...,:n]; return np.concatenate([y[...,-int(.1*SR):],y,y[...,:int(.4*SR)]],-1)
def per(n,f0,f1,): # ruido periódico en banda
    X=np.zeros(n//2+1,complex); k=np.arange(n//2+1)*SR/n; m=(k>=f0)&(k<=f1); X[m]=np.exp(2j*np.pi*rng.random(m.sum())); y=np.fft.irfft(X,n); return y/np.sqrt((y**2).mean())
t_=lambda d: np.arange(int(d*SR))/SR
E={}
# ---- motor: bucles por régimen
def fund(x): X=np.abs(np.fft.rfft(x*np.hanning(len(x)),len(x)*8)); k=np.arange(len(X))*SR/(len(x)*8); m=(k>25)&(k<400); return float(k[m][X[m].argmax()])
for i in range(6): x=nv(lee(f'mot{i}.wav')-0,.8); E[f'mot{i}']=dict(f=round(fund(x),1),d=round(len(x)/SR,4)); wav(f'mot{i}',x,SR)
# ---- golpes, puertas, vidrios
wav('arranque',fade(nv(rec(lee('arr1.wav')),.8))); wav('puerta',fade(nv(rec(lee('pue1.wav')),.9))); wav('puerta2',fade(nv(rec(lee('pue2.wav')),.8)))
c1=nv(rec(lee('cho1.ogg'))); m2=nv(rec(lee('met2.wav'))); m4=nv(rec(lee('met4.wav'))); m6=nv(rec(lee('met6.wav'))); m8=nv(rec(lee('met8.wav'))); v1=nv(rec(lee('vid1.ogg'))); v3=nv(rec(lee('vid3.ogg')))
def suma(*L): n=max(len(x)+o for x,_,o in L); y=np.zeros(n); [y.__setitem__(slice(o,o+len(x)),y[o:o+len(x)]+x*g) for x,g,o in L]; return y
def golpe(d,f0,f1): t=t_(d); return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/.03))/SR)*np.exp(-t/(d*.35))
wav('choque1',fade(nv(np.tanh(1.6*suma((c1,.9,0),(m2,.7,60),(golpe(.5,120,42),1.,0)))))); wav('choque2',fade(nv(np.tanh(1.5*suma((m4,.8,0),(m8,.7,200),(c1,.5,0),(golpe(.45,150,55),.8,0)))))); wav('choque3',fade(nv(suma((m6,1.,0),(golpe(.25,170,80),.5,0)))))
wav('vidrio',fade(nv(suma((v1,1.,0),(v3,.7,900)),.8))); wav('metal',fade(nv(suma((m6,.8,0),(m4,.6,400)),.8)))
p1,p2,p3=[nv(rec(lee(f'pu{i}.flac'),.05)) for i in(1,2,3)]; wav('punio1',fade(p1[:int(.4*SR)],.001,.1)*.95); wav('punio2',fade(p2[:int(.4*SR)],.001,.1)*.95); wav('golpe',fade(nv(suma((p3[:int(.6*SR)],.8,0),(golpe(.4,110,45),1.,0)))))
for i,a in enumerate(('pie1.ogg','pie2.ogg','pie3.ogg','pie4.ogg')): wav(f'paso{i+1}',fade(nv(rec(lee(a)),.7)))
for i,a in enumerate(('are1.ogg','are2.ogg')): wav(f'arena{i+1}',fade(nv(rec(lee(a)),.7)))
for i,a in enumerate(('gri1.flac','gri2.flac','gri3.flac')): x=nv(rec(lee(a)),.8); wav(f'voz{i+1}',fade(x)); y=resample_poly(x,20,29); wav(f'vozm{i+1}',fade(nv(y,.8)))
wav('electro',fade(nv(np.tile(rec(lee('ele.wav')),2),.7))); wav('mano',fade(nv(rec(lee('fre.wav')),.6)))
# ---- ambientes en bucle
def amb(n,f,T,ini=0,g=.7,br='56k',hp=60): x=lee(f,False); x=x[:,int(ini*SR):]; x=np.stack([flt(c,hp,'high') for c in x]); y=bucle(x,T); y=y/np.abs(y).max()*g; mp3(n,y,br); E[n]=dict(a=.1,b=round(.1+T,4))
amb('lluvia','llu.ogg',14,4,.8); amb('trafico','tra.ogg',22,6,.8,'48k',90); amb('aves','ave.wav',26,40,.8,'48k',400)
h=lee('heli.ogg',False); amb('heli','heli.ogg',8,6,.85,'56k',40)
# olas: varias capas de noise de mar moduladas, con grabación encima
o1,o2=lee('ola1.flac',False),lee('ola2.flac',False); n=int(16*SR); B=np.zeros((2,n)); 
for k,(o,q) in enumerate(((o1,0),(o2,3.6),(o1,6.2),(o2,9.7),(o1,12.0))):
    i=(int(q*SR)+np.arange(o.shape[1]))%n; w=np.sin(np.linspace(0,np.pi,o.shape[1]))**.7; g=(.9,.75,1.,.7,.85)[k]; a=o[:, ::1]; np.add.at(B[0],i,a[0]*w*g); np.add.at(B[1],i,a[1]*w*g)
B/=np.abs(B).max(); t=np.arange(n)/SR; B+=np.stack([per(n,80,900),per(n,80,900)])*.035*(1+.6*np.sin(2*np.pi*t/16*2)); y=np.concatenate([B[:,-int(.1*SR):],B,B[:,:int(.4*SR)]],1); mp3('olas',y/np.abs(y).max()*.75,'56k'); E['olas']=dict(a=.1,b=16.1)
tr=lee('tru.ogg',False); mp3('trueno',fade(tr[0]/np.abs(tr).max()*.9+0*tr[1],.005,.6),'48k'); g=nv(rec(lee('gav.wav')),.7); mp3('gaviota',fade(g),'48k')
# ---- derrape: chirrido de caucho sintetizado, periódico
n=int(2*SR); t=np.arange(n)/SR; lf=per(n,1,14); lf/=np.abs(lf).max(); lf2=per(n,1,9); lf2/=np.abs(lf2).max(); y=0
for f0,a in((872,1.),(1310,.55),(1766,.42),(2621,.22),(655,.35)): f=f0*(1+.030*lf+.012*lf2); f*=round(f.mean()*2)/2/f.mean(); y=y+a*np.sin(2*np.pi*np.cumsum(f)/SR+2.2*per(n,30,240)*.16)
y=y*(.62+.38*per(n,6,70)/2.2)+per(n,700,5200)*.42; y=np.tanh(y*.9); wav('derrape',np.concatenate([y])/np.abs(y).max()*.7); E['derrape']=dict(a=0,b=2.)
n=int(1.5*SR); y=per(n,120,1500)*1.0+per(n,1500,5200)*.45; y*=(1+.5*per(n,10,60)*.4); wav('tierra',y/np.abs(y).max()*.7); E['tierra']=dict(a=0,b=1.5)
n=int(2*SR); wav('viento',(lambda y:y/np.abs(y).max()*.7)(per(n,90,700)+.35*per(n,700,3000))); E['viento']=dict(a=0,b=2.)
# ---- sirena, bocinas
n=int(4.0*SR); t=np.arange(n)/SR; k=.5-.5*np.cos(2*np.pi*t/4.0); f=620*2**(k**.8*1.18); ph=2*np.pi*np.cumsum(f)/SR; ph*=round(ph[-1]/(2*np.pi))*2*np.pi/ph[-1]; y=np.sin(ph)+.45*np.sin(2*ph+.4)+.30*np.sin(3*ph)+.12*np.sin(5*ph); y=np.tanh(y*1.1); y=flt(np.concatenate([y,y]),[420,4200],'band')[n:]; d=int(.09*SR); y=y+.30*np.roll(y,d)+.18*np.roll(y,int(.21*SR)); wav('sirena',y/np.abs(y).max()*.6); E['sirena']=dict(a=0,b=4.)
def bocina(nom,fs,g=1.): 
    n=SR; t=np.arange(n)/SR; y=0
    for f in fs: 
        for k in range(1,12): y=y+np.sin(2*np.pi*f*k*t+k*.7)*(1/k**.75)*np.exp(-((f*k-1500)/2200)**2)
    y=np.tanh(y*.8); wav(nom,y/np.abs(y).max()*.62); E[nom]=dict(a=0,b=1.)
bocina('bocina1',(415,523)); bocina('bocina2',(349,440)); bocina('bocina3',(233,294,349))
# ---- interfaz
def ton(f,d,v=1,arm=(1,.3,.1),dec=.12): t=t_(d); return sum(a*np.sin(2*np.pi*f*(i+1)*t) for i,a in enumerate(arm))*np.exp(-t/dec)*np.minimum(1,t/.003)*v
def sec(L,arm=(1,.35,.12),dec=.18,cola=.5): T=max(t+d for t,_,d in L)+cola; y=np.zeros(int(T*SR)+10); 
def sec(L,arm=(1,.35,.12),dec=.18,cola=.5,v=.6):
    T=max(t for t,_ in L)+cola; y=np.zeros(int(T*SR)+SR)
    for t,m in L: x=ton(440*2**((m-69)/12),cola+.2,1,arm,dec); i=int(t*SR); y[i:i+len(x)]+=x
    y=y[:int(T*SR)]; ir=rng.normal(size=int(.5*SR))*np.exp(-np.arange(int(.5*SR))/SR*9); y=y+fftconvolve(y,ir/np.sqrt((ir**2).sum()))[:len(y)]*.22; return fade(nv(y,v),.001,.15)
wav('bip',fade(ton(784,.22,.6))); wav('bip2',fade(ton(1175,.5,.7,(1,.4,.2),.2))); wav('caja',sec([(0,88),(.07,93)],(1,.5,.35,.2),.16,.5)); wav('exito',sec([(0,67),(.11,71),(.22,74),(.36,79),(.36,71),(.36,74),(.62,83),(.62,79)],(1,.45,.3,.15),.34,1.2,.75)); wav('fallo',sec([(0,62),(.18,61),(.36,60),(.6,55),(.6,51)],(1,.6,.4,.3),.30,1.0,.6)); wav('mision',sec([(0,62),(.0,69),(.16,74),(.32,77),(.48,81)],(1,.4,.25),.30,1.0,.6)); wav('alerta',sec([(0,76),(.09,82),(.18,76),(.27,82)],(1,.7,.5,.3),.07,.35,.55)); wav('clic',fade(ton(1320,.06,.4,(1,.2),.018),.001,.02)); wav('aviso',sec([(0,81),(.08,86)],(1,.2),.12,.35,.4))
t=t_(.55); f=1500+900*np.sin(2*np.pi*7.5*t)*np.exp(-t*1.2)+500*np.exp(-t/.05); y=np.sin(2*np.pi*np.cumsum(f)/SR)*(.6+.4*np.sin(2*np.pi*62*t))+.4*np.sin(4*np.pi*np.cumsum(f)/SR); e=np.minimum(1,t/.02)*np.exp(-np.maximum(0,t-.12)/.12)+.8*np.exp(-((t-.36)/.06)**2); wav('loro',fade(nv(np.tanh(y*1.5)*e,.6)))
t=t_(.8); f=2650+90*np.sin(2*np.pi*26*t); y=np.sin(2*np.pi*np.cumsum(f)/SR)*(1+.7*np.sin(2*np.pi*26*t))+rng.normal(size=len(t))*.12; e=np.minimum(1,t/.02)*np.where((t>.34)&(t<.42),.05,1)*np.minimum(1,(.8-t)/.06); wav('silbato',nv(y*e,.55))
t=t_(.24); wav('aire',fade(nv(flt(rng.normal(size=len(t)),[500,2600],'band')*np.sin(np.pi*t/.24)**2,.5))); t=t_(.7); y=sum(flt(rng.normal(size=len(t)),[900,5200],'band')*np.exp(-((t-k)/.035)**2) for k in(.08,.27,.46,.6)); wav('comer',fade(nv(y,.5)))
t=t_(1.6); y=flt(rng.normal(size=len(t)),[2200,9000],'band')*np.clip(np.sin(np.pi*np.clip((t-.0)/.9,0,1))*1.4,0,1)*.7; y=suma((y,1.,0),(m6,.5,int(.95*SR)),(m4,.5,int(1.2*SR))); wav('taller',fade(nv(y,.6)))
n=int(.05*SR); t=np.arange(n)/SR; wav('direccional',fade(np.sin(2*np.pi*1900*t)*np.exp(-t/.004)*.5+rng.normal(size=n)*np.exp(-t/.0015)*.3,.0003,.01))
t=t_(1.1); y=per(len(t),100,1800)*np.exp(-t/.28)+.6*per(len(t),1500,7000)*np.exp(-t/.4)*np.minimum(1,t/.05); wav('salpica',fade(nv(y,.7)))
json.dump(E,open(OUT+'efectos.json','w')); tot=sum(os.path.getsize(OUT+f) for f in os.listdir(OUT)); print(json.dumps(E)); print(len(os.listdir(OUT)),'archivos',tot>>10,'KB')
