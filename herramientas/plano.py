import json,numpy as np,cv2
w=json.load(open('../datos/mundo.json')); H=np.fromfile('../datos/alturas.bin',np.int16).reshape(1025,1025)/100.
S=2048; h=cv2.resize(H,(S,S)); gy,gx=np.gradient(h); sh=np.clip(.75-gx*.9-gy*.9,.35,1.25); im=np.zeros((S,S,3),np.float32); land=h>0; im[~land]=(150,110,40); im[land]=(110,150,120); im[(h>0)&(h<2.4)]=(150,200,225); im[h>40]=(100,130,110); im*=sh[...,None]; im=np.clip(im,0,255).astype(np.uint8)
P=lambda x,z:(int(round(x+1024)),int(round(z+1024)))
C=dict(centro=(170,170,180),comercial=(170,180,190),colonial=(150,190,220),vivienda=(150,190,160),playa=(200,200,180),industrial=(150,150,150),parque=(90,170,110),plaza=(140,170,210))
for b in w['manz']: cv2.rectangle(im,P(b['x0'],b['z0']),P(b['x1'],b['z1']),C[b['d']],-1)
l=w['lago']; cv2.ellipse(im,P(l['x'],l['z']),(int(l['rx']),int(l['rz'])),0,0,360,(170,130,60),-1)
for v in w['vias']:
    p=np.array([P(*q) for q in v['pts']]); cv2.polylines(im,[p],False,(70,70,72),int(2*v['hw']),cv2.LINE_AA)
for e in w['edif']: g=int(min(255,60+e['h']*1.6)); cv2.rectangle(im,P(e['x0'],e['z0']),P(e['x1'],e['z1']),(g,g//2+40,60),-1); cv2.rectangle(im,P(e['x0'],e['z0']),P(e['x1'],e['z1']),(30,30,30),1)
for c in w['casas']: r=cv2.boxPoints(((c['x']+1024,c['z']+1024),(c['w'],c['d']),-np.degrees(c['r']))); cv2.fillPoly(im,[r.astype(int)],(60,90,200))
for q in w['props']:
    if 'arbol' in q['t'] or 'palma' in q['t'] or 'florido' in q['t']: cv2.circle(im,P(q['x'],q['z']),2,(40,110,40),-1)
for q in w['bosque']: cv2.circle(im,P(q[1],q[2]),3,(45,100,50),-1)
for q in w['lugares']: cv2.circle(im,P(q['x'],q['z']),6,(0,0,255),-1); cv2.putText(im,q['nombre'],P(q['x']+8,q['z']),0,.6,(255,255,255),2,cv2.LINE_AA)
cv2.imwrite('/tmp/plano.jpg',im)
