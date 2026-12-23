# Junta las texturas sueltas en láminas y los efectos cortos en una sola pista
import os, json, wave, sys
from PIL import Image
A=os.path.dirname(os.path.abspath(__file__)); J=os.path.join(A,'..'); S=os.path.join(A,'..','fuente'); 
CA=['sedan','taxi','policia','compacto','deportivo','camioneta','platon','furgon','bus']; GE=['heroe','h_camiseta','h_sueter','h_ejecutivo','h_obrero','h_mecanico','policia','h_abuelo','m_camiseta','m_shorts','m_oficina','m_deporte']
def hoja(t,sal,fs,cols,q,volt=False,por=4):
    if t=='alta': return sum(una(t,f'{sal}_{k//por}',fs[k:k+por],2 if por==4 else 1,q,volt) for k in range(0,len(fs),por))
    return una(t,sal,fs,cols,q,volt)
def una(t,sal,fs,cols,q,volt):
    im=[Image.open(f'{S}/tex/{t}/{f}.webp').convert('RGB') for f in fs]; w,h=im[0].size; o=Image.new('RGB',(w*cols,h*((len(im)+cols-1)//cols)))
    for i,a in enumerate(im): o.paste(a.transpose(Image.FLIP_TOP_BOTTOM) if volt else a,((i%cols)*w,(i//cols)*h))
    os.makedirs(f'{J}/tex/{t}',exist_ok=True); o.save(f'{J}/tex/{t}/{sal}.webp',quality=q,method=5); return os.path.getsize(f'{J}/tex/{t}/{sal}.webp')
tot=0
for t in ('alta','baja'):
    for k,q in (('c',88),('n',90)): tot+=hoja(t,f'suelos_{k}',[f'suelo_{i}_{k}' for i in range(18)],5,q); tot+=hoja(t,f'fachadas_{k}',[f'fachada_{i}_{k}' for i in range(21)],5,q)
    for k,q in (('a',90),('b',92),('c',92)): tot+=hoja(t,f'carros_{k}',[f'carro_{n}_{k}' for n in CA],3,q,por=2)
    for k,q in (('a',90),('n',90)): tot+=hoja(t,f'gente_{k}',[f'gente_{n}_{k}' for n in GE],4,q,True)
    for f in ('objetos_c','objetos_n','follaje','letreros'): b=open(f'{S}/tex/{t}/{f}.webp','rb').read(); open(f'{J}/tex/{t}/{f}.webp','wb').write(b); tot+=len(b)
E=json.load(open(f'{S}/audio/efectos.json')); d=b''; idx={}
for f in sorted(os.listdir(f'{S}/audio')):
    if not f.endswith('.wav'): continue
    w=wave.open(f'{S}/audio/{f}'); assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(32000,1,2),f; n=w.getnframes(); idx[f[:-4]]=[len(d)//2,n]; d+=w.readframes(n)+b'\0\0'*640
os.makedirs(f'{J}/audio',exist_ok=True); o=wave.open(f'{J}/audio/efectos.wav','wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(32000); o.writeframes(d); o.close(); E['_i']=idx; json.dump(E,open(f'{J}/audio/efectos.json','w'))
print('texturas',tot>>10,'KB; efectos',len(d)>>10,'KB',len(idx))
