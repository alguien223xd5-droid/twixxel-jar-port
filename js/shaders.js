// Sombreadores de la ciudad
export const TS=[6,6,3.2,2.4,4.2,3,5,4,6.5,5.5,9,6,3,2.6,3.2,2.6,4,4];
const TSG=`const float TS[18]=float[18](${TS.map(x=>x.toFixed(2)).join(',')});`;
// ---------- calzada
export const calleV=`in vec3 position;in vec4 aR;out vec3 vP;out vec4 vR;uniform float uAlz;void main(){vP=position;vR=aR;float d=distance(position,cameraPosition);vec3 p=position;p.y+=uAlz*clamp((d-90.)*.0035,0.,2.2);gl_Position=clip(p);}`;
export const calleF=`in vec3 vP;in vec4 vR;uniform sampler2DArray uTS,uTSn;
float bd(float x,float c,float w){float a=max(fwidth(x),1e-4);return smoothstep(w+a,w-a*.2,abs(x-c))*min(1.,2.*w/a);}
float esc(float a,float b,float x){float f=max(fwidth(x),1e-4);return smoothstep(a-f*.5,a+f*.5,x)*(1.-smoothstep(b-f*.5,b+f*.5,x));}
void main(){vec2 w=vP.xz;int tipo=int(vR.w+.5);float u=vR.x,v=vR.y,rv=vR.z,au=abs(u);vec4 r1=texture(uRuido,w*.0131),r2=texture(uRuido,w*.0041+.37),r3=texture(uRuido,w*.09);
 float k=smoothstep(.50,.60,r1.r*.55+r2.g*.30+r3.r*.18);if(tipo==2||tipo==3)k=max(k,smoothstep(.40,.55,r2.r));if(tipo==1)k*=.35;
 vec3 q0=vec3(w/5.6,0.),q1=vec3(w.yx/7.3,1.);vec3 c0=texture(uTS,q0).rgb,c1=texture(uTS,q1).rgb;vec3 n0=texture(uTSn,q0).rgb,n1=texture(uTSn,q1).rgb;vec3 alb=mix(c0,c1,k);vec3 nt=mix(n0,n1,k);float rug=mix(.80,.92,nt.b);
 alb*=mix(.78,1.12,r2.r)*mix(.9,1.08,r3.g);
 float hw=tipo==1?9.6:tipo==0||tipo==5?5.7:tipo==2?4.6:4.4;float pint=0.,ama=0.;
 if(tipo==4){float o=smoothstep(.45,.75,r1.b)*.14;alb*=1.-o;}
 else{ // huellas de llantas y aceite
  float cl=tipo==1?(au<5.25?3.5:7.0):tipo==0||tipo==5?1.75:tipo==2?1.95:2.1;float dx=abs(abs(au-cl)-.78);float hu=exp(-dx*dx*9.);alb*=1.-.13*hu*(.5+r1.g);rug-=.10*hu;float ac=exp(-(au-cl)*(au-cl)*7.)*smoothstep(.42,.75,r1.b+r3.r*.3);alb*=1.-.22*ac;rug-=.12*ac;
  if(tipo==0||tipo==1||tipo==5){float mn=min(v,rv);float cz=esc(1.0,4.0,mn)*smoothstep(hw,hw-.3,au);if(cz>0.){float s=fract(u/.95+.25);float f=fwidth(u/.95);pint=max(pint,cz*smoothstep(.5+f,.5-f,abs(s-.5)*2.));}
   float dl=step(4.6,mn);bool der=rv<v?u>0.:u<0.;if(der)pint=max(pint,esc(4.9,5.3,mn)*step(au,hw-(tipo==1?.3:2.4))*(tipo==1?step(1.6,au):step(.12,au)));
   if(tipo==1){ama=max(ama,bd(au,1.78,.06)*dl);pint=max(pint,bd(au,5.25,.065)*step(5.6,mn)*esc(0.,.42,fract(v/6.5)));pint=max(pint,bd(au,9.05,.055)*dl);}
   else{ama=max(ama,bd(u,0.,.06)*step(5.6,mn)*(mn<16.?1.:esc(0.,.5,fract(v/6.))));if(tipo==0){float pk=step(9.5,mn);float t=abs(fract((v)/5.8)-.5)*5.8;pint=max(pint,pk*bd(au,3.42,.045)*step(t,.45+.0));pint=max(pint,pk*step(3.42,au)*step(au,5.5)*smoothstep(.08,.03,t));}}
   }else if(tipo==2){ama=max(ama,max(bd(u,.13,.05),bd(u,-.13,.05)));pint=max(pint,bd(au,4.05,.06));}
   else ama=max(ama,bd(u,0.,.05)*esc(0.,.4,fract(v/7.)));}
 float des=smoothstep(.16,.42,r3.r*.6+nt.b*.25+r1.g*.22)*mix(.95,.6,k);pint*=des;ama*=des;alb=mix(alb,vec3(.62,.61,.58),pint*.86);alb=mix(alb,vec3(.60,.38,.045),ama*.86);rug=mix(rug,.55,max(pint,ama)*.7);
 float bo=smoothstep(hw-.75,hw-.05,au)*(tipo==4?0.:1.);alb*=1.-.42*bo*(.55+.6*r3.r);if(tipo==2||tipo==3){float tb=smoothstep(hw-.55,hw-.05,au+(r3.r-.5)*.8);alb=mix(alb,vec3(.115,.085,.055),tb*.8);}
 vec3 N=normalize(vec3((nt.r*2.-1.)*.75,1.,(nt.g*2.-1.)*.75));float ch=0.;
 if(uMojado>.01){float p=smoothstep(.60-.18*uMojado,.52-.18*uMojado,r1.r*.5+r2.g*.35+r3.r*.12-bo*.12);ch=p*uMojado;alb*=mix(1.,.52,uMojado*.85);rug=mix(rug,.34,uMojado*.7);rug=mix(rug,.045,ch);vec2 on=vec2(0.);if(uLluvia>.05){vec2 g=w*3.1;for(int i=0;i<2;i++){vec2 c=floor(g),f=fract(g)-.5;float h=hash2(c+float(i)*17.);float t=fract(uT*1.3+h);vec2 o=(vec2(hash2(c+3.1),hash2(c+7.7))-.5)*.5;vec2 d=f-o;float l=length(d);on+=d/(l+.01)*sin((l-t*.55)*42.)*smoothstep(.09,.0,abs(l-t*.55))*(1.-t);g=g*1.37+11.3;}}N=normalize(mix(N,vec3(on.x*.35*uLluvia,1.,on.y*.35*uLluvia),max(ch,uMojado*.5)));}
 vec3 V=normalize(cameraPosition-vP);Sup s;s.alb=alb;s.rug=clamp(rug,.04,1.);s.met=0.;s.ao=1.-.25*bo;s.emi=vec3(0.);s.hag=.1;s.F=1.;s.barniz=0.;s.trans=0.;salida(niebla(ilumina(vP,N,V,s),vP),1.);}`;
// ---------- aceras, plazas, andenes, bordillos
export const pisoV=`in vec3 position;in vec3 aN;in vec4 aC;out vec3 vP;out vec3 vN;flat out float vL;out vec3 vT;void main(){vP=position;vN=aN;vL=floor(aC.w*255.+.5);vT=aC.rgb;gl_Position=clip(position);}`;
export const pisoF=`in vec3 vP;in vec3 vN;flat in float vL;in vec3 vT;uniform sampler2DArray uTS,uTSn;${TSG}
void main(){vec3 N=normalize(vN);int L=int(vL+.5);float e=TS[L];vec3 an=abs(N);vec2 q=an.y>.6?vP.xz:(an.x>an.z?vP.zy:vP.xy);vec3 c=texture(uTS,vec3(q/e,vL)).rgb;vec3 n=texture(uTSn,vec3(q/e,vL)).rgb;vec4 r1=texture(uRuido,vP.xz*.021),r2=texture(uRuido,vP.xz*.0053+.2);
 if(L==7||L==8){vec3 c2=texture(uTS,vec3(q.yx/(e*2.7)+.31,vL)).rgb;c=mix(c,c2,.45);c*=mix(vec3(.80,.86,.72),vec3(1.16,1.08,.92),smoothstep(.3,.7,r2.r));c=mix(c,c*vec3(1.25,1.02,.62),smoothstep(.55,.78,r1.r)*.45);}
 else c*=mix(.80,1.10,r1.r)*mix(.86,1.08,r2.g);
 c*=vT;float rug=mix(.55,.95,n.b);vec3 nn=vec3((n.r*2.-1.)*.8,1.,(n.g*2.-1.)*.8);if(an.y>.6)N=normalize(vec3(nn.x+N.x,N.y,nn.z+N.z));
 float ho=smoothstep(.0,.16,abs(an.y)>.6?.16:1.);if(uMojado>.01&&an.y>.6){float p=smoothstep(.52,.44,r1.r*.6+r2.g*.35)*uMojado*(L==7||L==8||L==9?0.:1.);c*=mix(1.,.6,uMojado*.8);rug=mix(rug,.4,uMojado*.6);rug=mix(rug,.06,p*.9);N=normalize(mix(N,vec3(0.,1.,0.),p));}
 vec3 V=normalize(cameraPosition-vP);Sup s;s.alb=c;s.rug=rug;s.met=0.;s.ao=1.;s.emi=vec3(0.);s.hag=.2;s.F=1.;s.barniz=0.;s.trans=0.;salida(niebla(ilumina(vP,N,V,s),vP),1.);}`;
// ---------- terreno natural (malla instanciada que lee las alturas)
export const terV=`in vec3 position;in vec4 iO;uniform highp sampler2D uAltF;out vec3 vP;out vec3 vN;float al(ivec2 c){return texelFetch(uAltF,clamp(c,ivec2(0),ivec2(1024)),0).r;}
void main(){float e=iO.z;ivec2 c=ivec2(iO.xy)+ivec2(position.xz*e+.5);float h=al(c);int s=max(1,int(e));float dx=al(c+ivec2(s,0))-al(c-ivec2(s,0)),dz=al(c+ivec2(0,s))-al(c-ivec2(0,s));vN=normalize(vec3(-dx,float(s)*4.,-dz));vec2 p=vec2(c)*2.-1024.;if(abs(p.x)<564.5&&p.y>-424.5&&p.y<488.5)h-=.9+e*.12;vP=vec3(p.x,h-position.y*(2.+e*.8),p.y);gl_Position=clip(vP);}`;
export const terF=`in vec3 vP;in vec3 vN;uniform sampler2DArray uTS,uTSn;
void main(){vec3 N=normalize(vN);vec2 w=vP.xz;vec4 r1=texture(uRuido,w*.0061),r2=texture(uRuido,w*.041);float d=distance(vP,cameraPosition);float pe=1.-N.y;float roca=smoothstep(.16,.34,pe+(r2.r-.5)*.16);float ar=smoothstep(3.1,1.9,vP.y+(r2.g-.5)*1.4)*(1.-roca*.6);float mo=smoothstep(.40,.62,r1.r+(r2.r-.5)*.25);if(w.x>-560.&&w.y>440.)ar=max(ar,smoothstep(486.,491.,w.y));
 float lej=smoothstep(60.,260.,d);
 #define T(L,e) mix(texture(uTS,vec3(w/(e),L)).rgb,texture(uTS,vec3(w.yx/(e*4.3)+.17,L)).rgb,mix(.35,.8,lej))
 vec3 c=mix(T(7.,4.5),T(8.,6.5),mo);c*=mix(vec3(.70,.80,.58),vec3(1.12,1.05,.86),smoothstep(.28,.72,r1.g))*mix(.82,1.12,r2.r);vec3 nt=texture(uTSn,vec3(w/5.5,mo>.5?8.:7.)).rgb;float rug=.95;
 if(roca>.01){vec3 rc=N.y>.75?T(10.,9.):mix(texture(uTS,vec3(vP.zy/9.,10.)).rgb,texture(uTS,vec3(vP.xy/9.,10.)).rgb,smoothstep(.35,.65,abs(N.z)/(abs(N.x)+abs(N.z)+.001)));c=mix(c,rc*mix(.75,1.05,r1.b),roca);nt=mix(nt,texture(uTSn,vec3((w+vP.y)/9.,10.)).rgb,roca);}
 if(ar>.01){vec3 sc=T(9.,5.5)*vec3(.80,.755,.69);float hu=smoothstep(.75,.1,vP.y+(r2.r-.5)*.3);sc*=mix(1.,.55,hu);rug=mix(rug,.35,hu*ar);c=mix(c,sc,ar);nt=mix(nt,texture(uTSn,vec3(w/5.5,9.)).rgb,ar);}
 N=normalize(N+vec3(nt.r*2.-1.,0.,nt.g*2.-1.)*.6*(1.-lej*.7));if(uMojado>.01){c*=mix(1.,.68,uMojado);rug=mix(rug,.6,uMojado*.5);}
 vec3 V=normalize(cameraPosition-vP);Sup s;s.alb=c;s.rug=rug;s.met=0.;s.ao=mix(1.,.82,mo*(1.-ar));s.emi=vec3(0.);s.hag=.3;s.F=.6;s.barniz=0.;s.trans=0.;salida(niebla(ilumina(vP,N,V,s),vP),1.);}`;
// ---------- edificios: una caja por instancia
const FAC_COM=`
in vec3 position;in vec4 iA,iB,iC,iT;`;
export const facV=FAC_COM+`out vec3 vP;out vec3 vN;out vec2 vM;flat out vec4 vI;flat out vec3 vTi;flat out vec3 vD;flat out float vCa;
void main(){int id=gl_VertexID;int f=id/4;vec3 q=position;float y0=iB.x-(iC.w>.5?0.:1.6);vec3 l=vec3(q.x*iA.z,0.,q.z*iA.w);float c=cos(iB.z),s=sin(iB.z);vec3 n=f==0?vec3(0.,0.,-1.):f==1?vec3(1.,0.,0.):f==2?vec3(0.,0.,1.):f==3?vec3(-1.,0.,0.):vec3(0.,1.,0.);vP=vec3(iA.x+l.x*c+l.z*s,q.y>0.?iB.x+iB.y:y0,iA.y+l.z*c-l.x*s);vN=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);
 float L=(f==0||f==2)?iA.z*2.:iA.w*2.;float a=f==0?(iA.z-l.x):f==2?(iA.z+l.x):f==1?(iA.w-l.z):(iA.w+l.z);vM=f==4?l.xz:vec2(a,vP.y-iB.x);vD=vec3(L,iB.y,f==4?1.:0.);vI=vec4(iC.xyz,iB.w);vTi=iT.rgb;vCa=float(f);gl_Position=clip(vP);}`;
export const facSV=FAC_COM+`void main(){vec3 q=position;vec3 l=vec3(q.x*iA.z,0.,q.z*iA.w);float c=cos(iB.z),s=sin(iB.z);gl_Position=clip(vec3(iA.x+l.x*c+l.z*s,q.y>0.?iB.x+iB.y:iB.x-1.6,iA.y+l.z*c-l.x*s));}`;
export const facF=`in vec3 vP;in vec3 vN;in vec2 vM;flat in vec4 vI;flat in vec3 vTi;flat in vec3 vD;flat in float vCa;uniform sampler2DArray uTF,uTFn,uTS,uTSn;uniform vec4 uTam[21];
vec3 cuarto(vec2 f,vec2 tam,float prof,vec3 vt,float h,float on,bool tienda){ // interior simulado detrás del vidrio
 vec3 o=vec3(f*tam,0.);vec3 iv=1./max(abs(vt),1e-4);float tx=(vt.x>0.?tam.x-o.x:o.x)*iv.x,ty=(vt.y>0.?tam.y-o.y:o.y)*iv.y,tz=prof*iv.z;float t=min(min(tx,ty),tz);vec3 p=o+vt*t;vec3 pared=mix(vec3(.62,.55,.46),vec3(.50,.55,.58),step(.5,fract(h*7.3)))*mix(.7,1.1,fract(h*31.7));vec3 c;
 if(t==tz){c=pared*.85;if(tienda){vec2 g=vec2(p.x/.42,p.y/.52);float es=fract(g.y);vec3 pr=.5+.5*cos(6.28*(hash2(floor(g)+h*40.)+vec3(0.,.33,.67)));c=es<.16||p.y>tam.y*.74?pared*.7:mix(vec3(.05),pr*.62,step(.10,fract(g.x)))*(.6+.4*es);}else{float cu=step(abs(fract(p.x/tam.x*1.7+h*3.)-.5),.17)*step(1.2,p.y)*step(p.y,2.1);c=mix(c,.5+.5*cos(6.28*(h*5.+vec3(0.,.3,.6))),cu*.7);c*=p.y<.9&&fract(h*13.)>.4?.45:1.;}}
 else if(t==ty)c=vt.y>0.?vec3(.78)+on*vec3(.9)*smoothstep(.28,.18,abs(fract(p.z/1.8)-.5))*step(abs(p.x/tam.x-.5),.32):vec3(.20,.16,.13);else c=pared*.8;return c*mix(1.,.55,p.z/prof*.8);}
void main(){vec3 N=normalize(vN);vec3 V=normalize(cameraPosition-vP);float d=distance(vP,cameraPosition);vec4 r1=texture(uRuido,vec2(vM.x*.021+vI.w*.13,vM.y*.0043));vec4 r2=texture(uRuido,vM*.05+vI.w*.37);Sup s;s.met=0.;s.ao=1.;s.F=1.;s.barniz=0.;s.trans=0.;s.emi=vec3(0.);s.hag=max(vM.y,.2);
 float L=vI.x;vec4 T=uTam[int(L+.5)];bool calle=vI.y>=0.;float hb=calle?5.:0.;float nc=max(1.,floor(vD.x/(T.x/T.z)+.5)),nf=max(1.,floor((vD.y-hb)/(T.y/T.w)+.5));vec2 cel=vec2(vM.x/vD.x*nc,max(vM.y-hb,0.)/max(vD.y-hb,1.)*nf);float nm=max(1.,floor(vD.x/5.+.5));vec2 cm=vec2(vM.x/vD.x*nm,clamp(vM.y/5.,.012,.988));
 vec2 dc=fwidth(cel);vec2 uA=vec2(cel.x/T.z+floor(vI.w*7.)/T.z,1.-cel.y/T.w),uB=vec2((cm.x+floor(vI.w*13.))*.25,(vI.z+1.-cm.y)*.25);vec2 uR=vM/6.;
 vec4 gA=vec4(dFdx(uA),dFdy(uA)),gB=vec4(dFdx(uB),dFdy(uB)),gR=vec4(dFdx(uR),dFdy(uR));vec3 al,nt;
 if(vD.z>.5){al=textureGrad(uTS,vec3(uR,11.),gR.xy,gR.zw).rgb*mix(.6,1.05,r2.r)*mix(vec3(.9),vec3(1.05,1.,.92),fract(vI.w*17.));nt=textureGrad(uTSn,vec3(uR,11.),gR.xy,gR.zw).rgb;s.alb=al;s.rug=.9;N=normalize(vec3(nt.r-.5,1.,nt.g-.5));s.hag=.4+vP.y-suelo2(vP.xz);
  if(uMojado>.01){s.alb*=mix(1.,.6,uMojado);s.rug=mix(.9,.12,uMojado*smoothstep(.55,.45,r2.g));}salida(niebla(ilumina(vP,N,V,s),vP),1.);return;}
 bool pb=calle&&vM.y<5.;float li=pb?vI.y:L;vec2 u=pb?uB:uA;vec4 g=pb?gB:gA;al=textureGrad(uTF,vec3(u,li),g.xy,g.zw).rgb;nt=textureGrad(uTFn,vec3(u,li),g.xy,g.zw).rgb;float vid=1.-smoothstep(.09,.17,nt.b);float lum=dot(al,vec3(.3,.59,.11));
 float pin=smoothstep(.20,.46,lum)*(1.-vid);if(L==16.&&!pb)pin=1.;vec3 ti=vTi*vTi;al*=mix(vec3(1.),ti*mix(1.,1.12,pin),pin);
 float man=smoothstep(.42,.80,r1.r)*.30+smoothstep(.5,.85,r2.g)*.10;float base=exp(-max(vM.y,0.)*1.6)*.32;al*=1.-(man+base)*(1.-vid*.7);
 vec3 T1=normalize(vec3(-N.z,0.,N.x));vec2 q=nt.rg*2.-1.;float fn=1.-smoothstep(60.,240.,d)*.6;fn*=mix(.72,.10,vid);N=normalize(N+T1*q.x*fn-vec3(0.,1.,0.)*q.y*fn);s.rug=mix(nt.b,1.,.05);s.alb=al;
 vec2 ce=pb?floor(cm):floor(cel);float hv=hash2(ce+vec2(vI.w*91.7+vCa*13.1,pb?77.:3.));float hv2=hash2(ce.yx*1.7+vec2(vI.w*31.,vCa*5.3+9.));bool of=L<2.5||L==6.||L==8.||L==9.;float pl=pb?.82:of?.34:.40;if(of&&!pb){float pi=hash2(vec2(ce.y,vI.w*57.));pl=pi>.72?.85:pi<.35?.06:.28;}
 float on=step(hv,pl*clamp(uNoche*1.15,0.,1.));on=mix(on,pl*uNoche,smoothstep(.45,1.1,max(dc.x,dc.y)));vec3 lz=of?mix(vec3(.80,.92,1.),vec3(1.,.90,.72),step(.55,hv2)):mix(vec3(1.,.70,.38),vec3(1.,.86,.66),hv2);if(!pb&&hv2>.93)lz=vec3(.45,.60,1.);if(pb)lz=mix(vec3(1.,.86,.66),vec3(.86,.95,1.),step(.6,hv2));
 if(vid>.01){vec3 inte=vec3(0.);
#ifdef INTERIOR
  if(d<95.&&(pb?(vI.y==18.||vI.y==19.):(L<2.5||L==8.||L==14.||L==10.||L==6.||L==13.))){vec2 tam=pb?vec2(vD.x/nm,5.):vec2(vD.x/nc,(vD.y-hb)/nf);vec2 f=pb?vec2(fract(cm.x),clamp(vM.y/5.,0.,1.)):fract(cel);if(!pb&&of){float gr=3.;f.x=(mod(ce.x,gr)+f.x)/gr;tam.x*=gr;ce.x=floor(ce.x/gr);hv=hash2(ce+vec2(vI.w*91.7+vCa*13.1,3.));}vec3 vt=vec3(dot(-V,T1),-V.y,dot(V,normalize(vN)));vt.x*=1.;vec3 cu=cuarto(f,tam,pb?6.5:4.8,vec3(vt.x,vt.y,max(vt.z,.02)),hv,on,pb&&vI.y==18.);float vis=visC(vP+vN*2.,s.hag);vec3 luzI=lz*on*(pb?.17:.15)+uSH[0]*.30*vis+uLuzC*.016*vis;inte=cu*luzI;s.alb=mix(s.alb,vec3(.02),vid);float w=1.-smoothstep(60.,95.,d);inte=mix(lz*on*(.03+lum*.45),inte,w);}
  else
#endif
  inte=lz*on*(.04+lum*.62)*(pb?.62:.5)*mix(.5,1.1,fract(hv*19.));
  s.emi=inte*vid;s.rug=mix(s.rug,.03,vid);s.F=mix(1.,of?2.2:1.25,vid);}
 if(vI.y==18.&&pb&&uNoche>.05)s.emi+=al*uNoche*.12*step(3.6,vM.y);
 salida(niebla(ilumina(vP,N,V,s),vP),1.);}`.replace('void main(){vec3 N=normalize(vN);vec3 V=normalize(cameraPosition-vP);float d=distance','float suelo2(vec2 p){return texture(uAlt,(p+1025.)/2050.).r;}\nvoid main(){vec3 N=normalize(vN);vec3 V=normalize(cameraPosition-vP);float d=distance');
export const facEnvF=`in vec3 vP;in vec3 vN;in vec2 vM;flat in vec4 vI;flat in vec3 vTi;flat in vec3 vD;flat in float vCa;uniform vec4 uTam[21];
void main(){vec3 N=normalize(vN);float L=vI.x;vec4 T=uTam[int(L+.5)];float nc=max(1.,floor(vD.x/(T.x/T.z)+.5)),nf=max(1.,floor(vD.y/(T.y/T.w)+.5));vec2 cel=vec2(vM.x/vD.x*nc,max(vM.y,0.)/vD.y*nf);vec2 f=fract(cel);float ven=L<2.5||L==8.?.9:.45;float w=step(abs(f.x-.5),ven*.5)*step(abs(f.y-.5),.36);vec3 c=mix(vTi*vTi*.55,vec3(.06,.08,.10),w);if(vD.z>.5){c=vec3(.25);w=0.;}float hag=max(vM.y,.2);float vis=visC(vP+N*2.2,hag);float sm=dot(N,uLuzD)>0.?sombra(vP,N):0.;vec3 o=c*(uLuzC*sm*max(dot(N,uLuzD),0.)+sh(N)*vis*vis*1.2+luzNoche(vP,N,hag));float hv=hash2(floor(cel)+vec2(vI.w*91.7+vCa*13.1,3.));o+=w*atmSuave(reflect(normalize(vP-cameraPosition),N))*.35;o+=w*step(hv,.34*uNoche)*vec3(1.,.8,.55)*.5;if(vI.y>=0.&&vM.y<4.5&&vD.z<.5)o+=uNoche*vec3(1.,.82,.6)*.55*step(.25,fract(vM.x*.2));oC=vec4(min(niebla(o,vP),vec3(200.)),1.);}`;
export const envSueloF=`in vec3 vP;void main(){float r=texture(uRuido,vP.xz*.02).r;vec3 c=mix(vec3(.10),vec3(.20,.19,.18),r);float vis=visC(vP,.3);float sm=sombra(vP,vec3(0.,1.,0.));vec3 o=c*(uLuzC*sm*max(uLuzD.y,0.)+sh(vec3(0.,1.,0.))*vis*vis+luzNoche(vP,vec3(0.,1.,0.),0.));oC=vec4(min(o,vec3(200.)),1.);}`;
// ---------- piezas: cajas y cilindros con textura del suelo
export const piezaV=`in vec3 position;in vec3 aN;in vec4 iP,iS,iR,iT;out vec3 vP;out vec3 vN;out vec3 vQ;out vec3 vLN;flat out vec4 vTi;flat out float vE;flat out float vYb;
vec3 rq(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
void main(){vec3 p=position;float t=p.y>0.?iP.w:1.;p.xz*=t;vec3 l=p*iS.xyz;vP=iP.xyz+rq(iR,l);vN=rq(iR,normalize(aN/max(iS.xyz,vec3(.01))));vLN=aN;vQ=l;vTi=iT;vE=iS.w;vYb=iP.y;gl_Position=clip(vP);}`;
export const piezaF=`in vec3 vP;in vec3 vN;in vec3 vQ;in vec3 vLN;flat in vec4 vTi;flat in float vE;flat in float vYb;uniform sampler2DArray uTS,uTSn;${TSG}
void main(){vec3 N=normalize(vN);float L=floor(vTi.a*255.+.5);vec3 al;float rug=.8;float met=0.;vec3 a=abs(vLN);vec2 q=a.y>.6?vQ.xz:(a.x>a.z?vQ.zy:vQ.xy);if(L<17.5){float e=TS[int(L)];vec3 c=texture(uTS,vec3(q/e+.13,L)).rgb;vec3 n=texture(uTSn,vec3(q/e+.13,L)).rgb;al=c*vTi.rgb*vTi.rgb;rug=mix(.45,.95,n.b);if(L==14.){rug=.45;vec3 T=normalize(cross(vec3(0.,1.,.001),N));N=normalize(N+T*(n.r*2.-1.)*.8);}}
 else{al=vTi.rgb*vTi.rgb;rug=L<20.?.55:L<30.?.25:.12;met=L>=40.?.9:0.;}
 al*=mix(.78,1.08,texture(uRuido,q*.07+vP.xz*.01).r);vec3 V=normalize(cameraPosition-vP);Sup s;s.alb=al;s.rug=rug;s.met=met;s.ao=1.;s.emi=vTi.rgb*vTi.rgb*max(vE,0.)*mix(.25,1.6,uNoche);s.hag=max(vP.y-texture(uAlt,(vP.xz+1025.)/2050.).r,.2);s.F=1.;s.barniz=0.;s.trans=0.;if(uMojado>0.&&N.y>.5){s.rug=mix(s.rug,.25,uMojado*.7);s.alb*=mix(1.,.7,uMojado);}salida(niebla(ilumina(vP,N,V,s),vP),1.);}`;
export const piezaSV=`in vec3 position;in vec4 iP,iS,iR;vec3 rq(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}void main(){vec3 p=position;p.xz*=p.y>0.?iP.w:1.;gl_Position=clip(iP.xyz+rq(iR,p*iS.xyz));}`;
// ---------- objetos (mobiliario) y plantas
const OBJ_COM=`in vec4 aP,aN;in vec2 aU;in vec4 iP,iQ;in float iE;uniform float uEs;vec3 rq(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}`;
export const objV=OBJ_COM+`out vec3 vP,vN;out vec2 vU;out float vA;flat out float vE;flat out float vY;void main(){vec3 l=aP.xyz*uEs*iP.w;vP=iP.xyz+rq(iQ,l);vN=rq(iQ,aN.xyz);vU=aU;vA=aP.w/32767.;vE=iE;vY=iP.y;gl_Position=clip(vP);}`;
export const objSV=OBJ_COM+`void main(){gl_Position=clip(iP.xyz+rq(iQ,aP.xyz*uEs*iP.w));}`;
export const objF=`in vec3 vP,vN;in vec2 vU;in float vA;flat in float vE;flat in float vY;uniform sampler2D uOC,uON;
void main(){vec3 c=texture(uOC,vU).rgb;vec3 n=texture(uON,vU).rgb;vec3 N=normalize(vN);if(dot(N,cameraPosition-vP)<-.18*distance(cameraPosition,vP))N=-N;vec3 dp1=dFdx(vP),dp2=dFdy(vP);vec2 du1=dFdx(vU),du2=dFdy(vU);vec3 p2=cross(dp2,N),p1=cross(N,dp1);vec3 T=p2*du1.x+p1*du2.x,B=p2*du1.y+p1*du2.y;float iv=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-12));vec2 q=(n.rg*2.-1.)*.9;vec3 N2=normalize(N+(T*q.x-B*q.y)*iv);if(dot(N2,N2)>.5)N=N2;
 Sup s;s.alb=c;s.rug=max(n.b,.05);s.met=step(.5,-1.);s.ao=vA;s.emi=vec3(0.);s.hag=max(vP.y-vY,.05)+.1;s.F=1.;s.barniz=0.;s.trans=0.;vec2 g=(vU-vec2(.125,0.))/vec2(.015625);if(g.x>0.&&g.x<8.&&g.y>0.&&g.y<8.){int id=int(floor(g.y))*8+int(floor(g.x));float k=0.;float ex=1./max(uExpo,.35);if(id==0||id==1||id==6)k=uNoche*9.*ex;else if(id==2)k=(vE==2.?3.6:.06)*ex;else if(id==3)k=(vE==1.?3.6:.06)*ex;else if(id==4)k=(vE==0.?3.6:.06)*ex;else if(id==5)k=(vE==2.?1.6:.08)*ex;else if(id==7)k=step(.5,fract(uT*.8))*4.*ex;else k=(.6+uNoche)*ex;s.emi=c*k*(id<2?.7:1.);s.alb=c*.3;}
 vec3 V=normalize(cameraPosition-vP);if(uMojado>0.&&N.y>.4){s.rug=mix(s.rug,.25,uMojado*.7);s.alb*=mix(1.,.72,uMojado);}salida(niebla(ilumina(vP,N,V,s),vP),1.);}`;
const VIENTO=`vec3 mece(vec3 l,vec3 P,float h){float a=l.y/max(h,.5);float f=uT*1.1+P.x*.05+P.z*.07;float w=(sin(f)+.5*sin(f*2.3+1.))*.012*length(uViento);l.xz+=uViento*w*a*a*h*.9;float g=length(l.xz);l.y+=sin(uT*2.6+g*2.+P.x+l.x*1.7)*.020*g*a*length(uViento)*.6;return l;}`;
export const plaV=OBJ_COM+`uniform float uAl;${VIENTO}out vec3 vP,vN;out vec2 vU;out float vA;flat out float vY;flat out float vS;void main(){vec3 l=mece(aP.xyz*uEs,iP.xyz,uAl)*iP.w;vP=iP.xyz+rq(iQ,l);vN=rq(iQ,aN.xyz);vU=aU;vA=aP.w/32767.;vY=iP.y;vS=iE;gl_Position=clip(vP);}`;
export const plaSV=OBJ_COM+`uniform float uAl;${VIENTO}out vec2 vU;void main(){vec3 l=mece(aP.xyz*uEs,iP.xyz,uAl)*iP.w;vU=aU;gl_Position=clip(iP.xyz+rq(iQ,l));}`;
export const plaSF=`precision highp sampler2D;in vec2 vU;uniform sampler2D uFo;void main(){if(texture(uFo,vU).a<.42)discard;}`;
export const plaF=`in vec3 vP,vN;in vec2 vU;in float vA;flat in float vY;flat in float vS;uniform sampler2D uFo;
void main(){vec4 c=texture(uFo,vU);
#ifdef ALFA_COB
 float a=(c.a-.42)/max(fwidth(c.a),1e-4)+.5;if(a<.02)discard;float al=clamp(a,0.,1.);
#else
 if(c.a<.40)discard;float al=1.;
#endif
 vec3 N=normalize(vN);vec3 V=normalize(cameraPosition-vP);Sup s;float r=texture(uRuido,vP.xz*.007).r;bool hoja=c.g>c.r*.95||c.r>c.g*1.5;s.alb=c.rgb*mix(vec3(.86,.92,.80),vec3(1.12,1.06,.92),fract(vS*7.31))*mix(.85,1.12,r);s.rug=hoja?.55:.9;s.met=0.;s.ao=mix(.35,1.,vA);s.emi=vec3(0.);s.hag=max(vP.y-vY,.1);s.F=.8;s.barniz=0.;s.trans=hoja?.7:0.;vec3 o=ilumina(vP,N,V,s);o-=s.alb*luzNoche(vP,N,s.hag)*s.ao*.62;salida(niebla(max(o,vec3(0.)),vP),al);}`;
// ---------- letreros y vallas
export const letV=`in vec3 position;in vec4 iP,iL;out vec3 vP;out vec3 vN;out vec2 vU;flat out float vNl;flat out float vF;void main(){float r=iP.w;vec3 l=position*vec3(iL.x*.5,iL.y*.5,.10);float c=cos(r),s=sin(r);vP=iP.xyz+vec3(l.x*c+l.z*s,l.y,l.z*c-l.x*s)+vec3(s,0.,c)*.12;int f=gl_VertexID/4;vec3 n=f==0?vec3(0.,0.,1.):f==1?vec3(1.,0.,0.):f==2?vec3(-1.,0.,0.):f==3?vec3(0.,1.,0.):vec3(0.,-1.,0.);vN=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);vU=position.xy*.5+.5;vNl=iL.z;vF=float(f);gl_Position=clip(vP);}`;
export const letF=`in vec3 vP;in vec3 vN;in vec2 vU;flat in float vNl;flat in float vF;uniform sampler2D uLe,uLe2;void main(){vec3 N=normalize(vN);vec3 c;vec2 u=vec2(vU.x,1.-vU.y);if(vNl<-.5){float k=-vNl-1.;c=texture(uLe2,vec2(u.x,(k+u.y)*.5)).rgb;}else if(vNl<31.5){float n=vNl;c=texture(uLe,vec2((mod(n,4.)+u.x)*.25,(floor(n/4.)+u.y)*.0625)).rgb;}else{float n=vNl-32.;c=texture(uLe,vec2((mod(n,2.)+u.x)*.5,.5+(floor(n/2.)+u.y)*.25)).rgb;}if(vF>.5)c=vec3(.05);Sup s;s.alb=c;s.rug=.45;s.met=0.;s.ao=1.;float pr=smoothstep(.12,.5,max(c.r,max(c.g,c.b)));s.emi=vF>.5?vec3(0.):c*(vNl>31.5?.75:mix(.35,1.35,pr))*uNoche/max(uExpo,.35);s.hag=3.8;s.F=1.;s.barniz=0.;s.trans=0.;vec3 V=normalize(cameraPosition-vP);salida(niebla(ilumina(vP,N,V,s),vP),1.);}`;
// ---------- toldos
export const tolV=`in vec3 position;in vec3 aN;in vec4 iP,iL;out vec3 vP;out vec3 vN;out vec2 vU;flat out float vC;void main(){float r=iP.w;vec3 l=vec3(position.x*iL.x*.5,position.y,position.z*iL.y);float c=cos(r),s=sin(r);vP=iP.xyz+vec3(l.x*c+l.z*s,l.y,l.z*c-l.x*s);vN=vec3(aN.x*c+aN.z*s,aN.y,aN.z*c-aN.x*s);vU=vec2(position.x*iL.x*.5,position.z);vC=iL.z;gl_Position=clip(vP);}`;
export const tolF=`in vec3 vP;in vec3 vN;in vec2 vU;flat in float vC;void main(){vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 a=vC<.5?vec3(.42,.03,.03):vC<1.5?vec3(.02,.13,.09):vC<2.5?vec3(.03,.08,.22):vC<3.5?vec3(.50,.20,.03):vec3(.05);float f=fwidth(vU.x)*2.;float k=smoothstep(.25-f,.25+f,abs(fract(vU.x/.42)-.5));vec3 c=mix(a,vC>3.5?a:vec3(.62,.60,.55),vC>3.5?0.:k);Sup s;s.alb=c;s.rug=.9;s.met=0.;s.ao=1.;s.emi=vec3(0.);s.hag=3.;s.F=.5;s.barniz=0.;s.trans=.35;vec3 V=normalize(cameraPosition-vP);salida(niebla(ilumina(vP,N,V,s),vP),1.);}`;
// ---------- cielo
export const cieV=`in vec3 position;out vec3 vD;uniform mat4 uIV;void main(){vec4 a=uIV*vec4(position.xy,1.,1.);vD=a.xyz/a.w-cameraPosition;gl_Position=vec4(position.xy,1.,1.);}`;
export const cieF=`in vec3 vD;uniform float uNubes;uniform vec2 uViento;
float dn(vec2 p,float cob){vec4 a=texture(uRuido,p*.55);float n=a.r*.62+texture(uRuido,p*1.9+.3).g*.26+texture(uRuido,p*5.7).r*.12;return smoothstep(1.-cob,1.-cob+.30,n);}
void main(){vec3 d=normalize(vD);vec3 c=atm(vec3(d.x,max(d.y,-.02),d.z));if(d.y<0.)c=mix(c,uCiudad,clamp(-d.y*9.,0.,1.));float mu=dot(d,uSolV);float cob=mix(.26,.80,clamp(uNubes+uLluvia*.6,0.,1.));
 c+=(smoothstep(.99985,.99994,mu)*70.+pow(max(mu,0.),900.)*3.)*uLuzC*(1.-uNoche)*(1.-uLluvia*.95);
 if(uNoche>.02&&d.y>0.){vec3 q=d*190.;vec3 i=floor(q);float h=fract(sin(dot(i,vec3(127.1,311.7,74.7)))*43758.5453);if(h>.9972){vec3 f=fract(q)-.5;float s=smoothstep(.35,.0,length(f));c+=s*s*(.10+.9*fract(h*917.))*.42*uNoche*smoothstep(0.,.25,d.y)*vec3(.9,.95,1.)*(.75+.25*sin(uT*3.+h*900.));}
  float ml=dot(d,uLuzD);if(uSolV.y<-.03){float r=smoothstep(.99955,.99966,ml);vec3 x=d-uLuzD;float cr=texture(uRuido,x.xz*9.+.4).r;c=mix(c,vec3(.95,.93,.86)*(.45+.75*cr)*.9,r*uNoche);c+=pow(max(ml,0.),500.)*.05*uNoche;}}
 if(d.y>.015){float t=1./(d.y+.045);vec2 p=d.xz*t*.16+uViento*uT*.0011+.21;float n=dn(p,cob);if(n>.004){vec2 l=uSolV.y>-.04?uSolV.xz:uLuzD.xz;l=normalize(l+1e-4)*.020;float o=0.;
 #if NUB>2
  for(int i=1;i<=NUB;i++)o+=dn(p+l*float(i)*.8,cob)*.9/float(NUB)*2.2;
 #else
  o=dn(p+l*1.5,cob)*1.6;
 #endif
  o+=n*.8;float ph=.55+.9*pow(max(mu,0.),6.)+3.2*pow(max(mu,0.),60.);vec3 lu=uLuzC*exp(-o*1.05)*ph*.44*smoothstep(-.02,.05,uLuzD.y);vec3 am=uSH[0]*(.95-.42*n)*1.12+uSH[1]*.25+uNoche*vec3(.010,.008,.007);vec3 cc=lu+am*mix(1.,.5,uLluvia);float a=clamp(n*1.25,0.,1.)*smoothstep(.015,.17,d.y);c=mix(c,cc,a*.94);}}
 salida(c,1.);}`;
export const cieEnvF=`in vec3 vP;void main(){vec3 d=normalize(vP-cameraPosition);vec3 c=d.y>0.?atm(d):mix(atm(vec3(d.x,.01,d.z)),uSH[0]*.25,clamp(-d.y*4.,0.,1.));vec2 p=d.xz/(max(d.y,0.)+.06)*.16+.21;float n=smoothstep(.62,.85,texture(uRuido,p*.55).r*.7+texture(uRuido,p*1.9).g*.3)*smoothstep(.03,.2,d.y);c=mix(c,uLuzC*.36+uSH[0]*.8,n*.7);oC=vec4(min(c,vec3(200.)),1.);}`;
// ---------- mar
export const marV=`in vec3 position;out vec3 vP;void main(){vec3 p=position;p.xz+=floor(cameraPosition.xz/16.)*16.;p.y=uNivel(p.xz);vP=p;gl_Position=clip(p);}`.replace('void main','float uNivel(vec2 p){return sin(uT*.55+p.x*.03+p.y*.045)*.07+sin(uT*.31+p.y*.02)*.05;}\nvoid main');
export const marF=`in vec3 vP;uniform vec4 uLago;
float ol(vec2 p){float t=uT;return texture(uRuido,p*.021+vec2(t*.0052,t*.0031)).r*1.1+texture(uRuido,p.yx*.067+vec2(-t*.011,t*.0083)).g*.42+texture(uRuido,p*.23+vec2(t*.031,-t*.022)).r*.13;}
void main(){vec2 w=vP.xz;float d=distance(vP,cameraPosition);float e=.35+d*.004;float f=1./(1.+d*.006);float h0=ol(w),hx=ol(w+vec2(e,0.)),hz=ol(w+vec2(0.,e));vec3 N=normalize(vec3(-(hx-h0)/e*1.5*f,1.,-(hz-h0)/e*1.5*f));float hs=(abs(w.x)<1022.&&abs(w.y)<1022.)?texture(uAlt,(w+1025.)/2050.).r:-16.;float pr=vP.y-hs;vec3 V=normalize(cameraPosition-vP);float nv=clamp(dot(N,V),.02,1.);float F=.02+.98*pow(1.-nv,5.);F=mix(F,F*.72,smoothstep(100.,900.,d));vec3 R=reflect(-V,N);R.y=abs(R.y);
 vec3 cielo=atm(normalize(vec3(R.x,max(R.y,.02),R.z)))*mix(1.,.8,uNubes2());float sm=sombra(vP,vec3(0.,1.,0.));vec3 lu=uLuzC*max(uLuzD.y,0.)*sm+sh(vec3(0.,1.,0.))+uNoche*vec3(.010,.012,.014);vec3 ag=mix(vec3(.055,.20,.19),vec3(.004,.030,.050),1.-exp(-max(pr,0.)*.42));ag=mix(ag,vec3(.10,.12,.09),0.);vec3 c=ag*lu*.62*(1.-F)+cielo*F;vec3 H=normalize(V+uLuzD);c+=uLuzC*sm*D_G(max(dot(N,H),0.),mix(.045,.12,clamp(d*.002,0.,1.)))*F*.30;
 float ban=sin(pr*5.5-uT*1.15+texture(uRuido,w*.02).r*7.);float es=smoothstep(.75,.05,pr)*smoothstep(.25,.9,ban*.5+.5+texture(uRuido,w*.13+uT*.01).r*.4-.2);es=max(es,smoothstep(.22,.02,pr)*.8);es*=.55+.6*texture(uRuido,w*.35).g;es+=smoothstep(.80,.93,h0*.72)*.35*smoothstep(4.,9.,pr)*f;c=mix(c,vec3(.80)*lu*.42,clamp(es,0.,1.)*.85);
 vec3 nn=texture(uNoc,(w+1024.)/2048.).rgb;c+=nn*nn*uNoche*.25;float al=smoothstep(.0,.55,pr)*.45+smoothstep(.2,3.2,pr)*.55;al=max(al,clamp(es,0.,1.));al=max(al,F);if(pr<0.)discard;salida(niebla(c,vP),al);}`.replace('void main','float uNubes2(){return clamp(uLluvia,0.,1.);}\nvoid main');
// ---------- sombra de contacto, destellos y partículas
export const mancV=`in vec3 position;in vec4 iP,iQ;out vec2 vU;out vec3 vP;flat out float vK;void main(){float c=cos(iP.w),s=sin(iP.w);vec3 l=vec3(position.x*iQ.x,0.,position.y*iQ.y);vP=iP.xyz+vec3(l.x*c+l.z*s,0.,l.z*c-l.x*s);vU=position.xy;vK=iQ.z;gl_Position=clip(vP);gl_Position.z-=.0006*gl_Position.w;}`;
export const mancF=`precision highp float;in vec2 vU;in vec3 vP;flat in float vK;layout(location=0) out vec4 oC;void main(){vec2 q=abs(vU);float a=(1.-smoothstep(.45,1.,q.x))*(1.-smoothstep(.55,1.,q.y));oC=vec4(0.,0.,0.,a*vK);}`;
export const desV=`in vec3 position;in vec4 iP,iQ;out vec2 vU;flat out vec4 vC;out float vD;void main(){vec4 v=viewMatrix*vec4(iP.xyz,1.);vD=-v.z;float t=iP.w;v.xy+=position.xy*t;v.z+=min(.6,t*.3);vU=position.xy;vC=iQ;gl_Position=projectionMatrix*v;}`;
export const desF=`in vec2 vU;flat in vec4 vC;in float vD;void main(){float r=length(vU);if(r>1.)discard;float a=1.-r;float g=pow(a,3.)*.55+pow(a,14.)*3.;float f=exp(-vD*(uNb.x*2.+uNb.y*uLluvia));vec3 c=vC.rgb*vC.a*g*f*uExpo;
#ifdef DIRECTO
 c=min(c,vec3(1.2));
#endif
 oC=vec4(c,0.);}`;
export const parV=`in vec3 position;in vec4 iP,iQ,iR;out vec2 vU;flat out vec4 vC;flat out float vT;out vec3 vP;void main(){vec4 v=viewMatrix*vec4(iP.xyz,1.);float a=iR.x;vec2 q=position.xy;q=vec2(q.x*cos(a)-q.y*sin(a),q.x*sin(a)+q.y*cos(a));if(iR.y>1.5&&iR.y<2.5){vec3 d=normalize((viewMatrix*vec4(iR.z,-1.,iR.w,0.)).xyz);vec3 s=normalize(cross(d,vec3(0.,0.,1.)));v.xyz+=d*position.y*iP.w+s*position.x*iP.w*.018;}else v.xy+=q*iP.w;vU=position.xy;vC=iQ;vT=iR.y;vP=iP.xyz;gl_Position=projectionMatrix*v;}`;
export const parF=`in vec2 vU;flat in vec4 vC;flat in float vT;in vec3 vP;void main(){float r=length(vU);float a;vec3 c=vC.rgb;if(vT<.5){if(r>1.)discard;float n=texture(uRuido,vU*.22+vP.xz*.1+vC.a).r;a=smoothstep(1.,.1,r+(n-.5)*.9)*vC.a;c*=uLuzC*max(uLuzD.y,.1)*.55+uSH[0]*1.1+luzNoche(vP,vec3(0.,1.,0.),1.);c=niebla(c,vP);}else if(vT<1.5){if(r>1.)discard;a=smoothstep(1.,0.,r)*vC.a;c*=6./max(uExpo,.2);}else if(vT<2.5){a=(1.-abs(vU.x))*(1.-abs(vU.y))*vC.a;c*=uSH[0]*2.2+uLuzC*.15+luzNoche(vP,vec3(0.,1.,0.),2.);}else{if(r>1.)discard;a=smoothstep(1.,.6,r)*vC.a;c*=uLuzC*.5+uSH[0]*1.1+luzNoche(vP,vec3(0.,1.,0.),1.);}salida(c,clamp(a,0.,1.));}`;
export const desEnvF=`in vec2 vU;flat in vec4 vC;in float vD;void main(){float r=length(vU);if(r>1.)discard;float a=1.-r;oC=vec4(vC.rgb*vC.a*(a*a*1.6+pow(a,8.)*5.),0.);}`;
