// Núcleo gráfico: uniformes compartidos, iluminación, sombras, reflejos y posproceso.
import * as THREE from '../lib/three.module.js'; import {GLSL_CIELO,texturaRuido} from './cielo.js'; import {clamp,lerp} from './util.js';
export const CALIDADES={
  baja:{tex:'baja',px:.62,maxPx:1.0,hdr:false,msaa:0,s0:1024,s1:0,pcf:1,env:32,interior:0,bloom:0,aniso:2,dist:.6,gente:10,autos:12,faros:1,detalle:0,nubes:2,cadaS:2},
  media:{tex:'baja',px:.8,maxPx:1.4,hdr:true,msaa:0,s0:1536,s1:1024,pcf:1,env:64,interior:0,bloom:1,aniso:4,dist:.8,gente:18,autos:18,faros:2,detalle:1,nubes:3,cadaS:1},
  alta:{tex:'alta',px:1,maxPx:1.75,hdr:true,msaa:4,s0:2048,s1:2048,pcf:2,env:128,interior:1,bloom:1,aniso:8,dist:1,gente:30,autos:26,faros:3,detalle:1,nubes:5,cadaS:1},
  ultra:{tex:'alta',px:1,maxPx:2.5,hdr:true,msaa:4,s0:4096,s1:2048,pcf:3,env:256,interior:1,bloom:1,aniso:16,dist:1.35,gente:44,autos:34,faros:4,detalle:1,nubes:7,cadaS:1}};
export const NF=4,NP=6;
const v4=n=>Array.from({length:n},()=>new THREE.Vector4());
export const U={uCA:{value:null},uCB:{value:null},uSolV:{value:new THREE.Vector3()},uLuzD:{value:new THREE.Vector3(0,1,0)},uLuzC:{value:new THREE.Vector3()},uSH:{value:null},uCiudad:{value:new THREE.Vector3()},uExpo:{value:1},uT:{value:0},uNoche:{value:0},uVis:{value:null},uAlt:{value:null},uNoc:{value:null},uRuido:{value:null},
  uS0:{value:null},uMS0:{value:new THREE.Matrix4()},uS1:{value:null},uMS1:{value:new THREE.Matrix4()},uSP:{value:new THREE.Vector4(1/2048,1/2048,60,300)},uSc:{value:new THREE.Vector3()},uEnv:{value:null},uEnvN:{value:6},uNb:{value:new THREE.Vector4(.00030,.0016,0,0)},uMojado:{value:0},uLluvia:{value:0},uNubes:{value:.35},uViento:{value:new THREE.Vector2(1,.3)},
  uFP:{value:v4(NF)},uFD:{value:v4(NF)},uNF:{value:0},uPP:{value:v4(NP)},uPC:{value:v4(NP)},uNP:{value:0},uTS:{value:null},uTSn:{value:null},uTF:{value:null},uTFn:{value:null}};
export const GL_V=`precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;precision highp sampler3D;
uniform mat4 viewMatrix,projectionMatrix,modelMatrix;uniform vec3 cameraPosition;uniform float uT;uniform sampler2D uAlt;uniform vec2 uViento;
float suelo(vec2 p){return texture(uAlt,(p+1025.)/2050.).r;}
vec3 giraY(vec3 p,float a){float c=cos(a),s=sin(a);return vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);}
vec4 clip(vec3 P){return projectionMatrix*(viewMatrix*vec4(P,1.));}
`;
export const GL_F=`precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;precision highp sampler3D;precision highp sampler2DShadow;precision highp samplerCube;
layout(location=0) out vec4 oC;
uniform vec3 cameraPosition;uniform float uT,uNoche,uExpo,uMojado,uLluvia,uEnvN;uniform vec3 uLuzD,uLuzC,uSH[9],uCiudad,uSc;uniform sampler3D uVis;uniform sampler2D uNoc,uRuido,uAlt;uniform sampler2DShadow uS0;uniform mat4 uMS0;
#ifdef SOMBRA_LEJOS
uniform sampler2DShadow uS1;uniform mat4 uMS1;
#endif
uniform vec4 uSP,uNb;
#ifndef ES_ENV
uniform samplerCube uEnv;
#endif
uniform vec4 uFP[${NF}],uFD[${NF}],uPP[${NP}],uPC[${NP}];uniform int uNF,uNP;
${GLSL_CIELO}
float hash1(float n){return fract(sin(n)*43758.5453);}
float hash2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
vec3 sh(vec3 n){return max(uSH[0]+uSH[1]*n.y+uSH[2]*n.z+uSH[3]*n.x+uSH[4]*(n.x*n.y)+uSH[5]*(n.y*n.z)+uSH[6]*(3.*n.z*n.z-1.)+uSH[7]*(n.x*n.z)+uSH[8]*(n.x*n.x-n.y*n.y),vec3(0.));}
float ruidoP(vec2 p){return texture(uRuido,p).r;}
float capaVis(float h){return log2(1.+max(h,0.)*.25)*2.0533-.42;}
float visC(vec3 P,float hag){vec3 q=vec3((P.x+640.)/1280.,(P.z+610.)/1280.,(clamp(capaVis(hag),0.,11.)+.5)/12.);float v=texture(uVis,q).r;vec2 b=max(abs(q.xy-.5)-.44,0.)*16.6;return mix(v,1.,clamp(max(b.x,b.y),0.,1.));}
float pcf(sampler2DShadow s,vec3 c,float t){
#if PCF==1
 return (texture(s,vec3(c.xy+vec2(-.5,-.5)*t,c.z))+texture(s,vec3(c.xy+vec2(.5,-.5)*t,c.z))+texture(s,vec3(c.xy+vec2(-.5,.5)*t,c.z))+texture(s,vec3(c.xy+vec2(.5,.5)*t,c.z)))*.25;
#else
 float a=hash2(gl_FragCoord.xy)*6.2832;float k=0.;for(int i=0;i<PCFN;i++){float r=sqrt((float(i)+.5)/float(PCFN))*t*1.7;float b=a+float(i)*2.39996;k+=texture(s,vec3(c.xy+vec2(cos(b),sin(b))*r,c.z));}return k/float(PCFN);
#endif
}
float sombra(vec3 P,vec3 N){float nl=clamp(dot(N,uLuzD),0.,1.);vec3 Q=P+N*(.035+.09*(1.-nl))+uLuzD*.02;float d=max(abs(P.x-uSc.x),abs(P.z-uSc.z));vec4 c=uMS0*vec4(Q,1.);vec3 q=c.xyz*.5+.5;vec2 e=max(abs(q.xy-.5),0.);float w=1.-smoothstep(.42,.49,max(e.x,e.y));float s0=1.;if(w>0.&&q.z<1.)s0=pcf(uS0,q,uSP.x);
#ifdef SOMBRA_LEJOS
 if(w<1.){vec4 c1=uMS1*vec4(P+N*(.25+.5*(1.-nl)),1.);vec3 q1=c1.xyz*.5+.5;vec2 e1=abs(q1.xy-.5);float w1=1.-smoothstep(.44,.49,max(e1.x,e1.y));float s1=1.;if(w1>0.&&q1.z<1.)s1=mix(1.,pcf(uS1,q1,uSP.y),w1);return mix(s1,s0,w);}return s0;
#else
 return mix(1.,s0,w);
#endif
}
float D_G(float nh,float a){float d=nh*nh*(a*a-1.)+1.;return a*a/(3.14159*d*d+1e-6);}
float V_S(float nl,float nv,float a){return .5/(mix(2.*nl*nv,nl+nv,a)+1e-4);}
vec3 fres(vec3 f,float c){float x=1.-c;float x2=x*x;return f+(max(vec3(1.),f)-f)*(x2*x2*x);}
vec3 envL(vec3 R,float r){
#ifdef ES_ENV
 return atmSuave(R)*.6;
#else
 return textureLod(uEnv,vec3(R.x,R.y,R.z),r*(1.7-.7*r)*uEnvN).rgb;
#endif
}
vec3 luzNoche(vec3 P,vec3 N,float hag){if(uNoche<.01)return vec3(0.);vec3 e=texture(uNoc,(P.xz+N.xz*1.2+1024.)/2048.).rgb;e=e*e*2.2;float f=1.-smoothstep(4.5,10.,hag)*.94;float up=N.y>0.?mix(.62,1.,N.y):mix(.62,.12,-N.y);return e*f*up*uNoche*.62;}
vec3 locales(vec3 P,vec3 N,vec3 V,vec3 dif,vec3 F0,float a){vec3 o=vec3(0.);
 for(int i=0;i<uNF;i++){vec3 L=uFP[i].xyz-P;float d2=dot(L,L);if(d2>4900.)continue;float d=sqrt(d2);L/=d;float c=dot(-L,uFD[i].xyz);float sp=smoothstep(.80,.985,c);sp=sp*sp*.85+smoothstep(.5,.9,c)*.05;float at=sp*uFP[i].w/(1.+d2*.055)*(1.-smoothstep(40.,70.,d));if(at<.0005)continue;float nl=max(dot(N,L),0.);vec3 H=normalize(L+V);float nh=max(dot(N,H),0.);o+=vec3(1.,.95,.86)*at*nl*(dif+fres(F0,max(dot(V,H),0.))*D_G(nh,a)*V_S(nl,max(dot(N,V),.02),a));}
 for(int i=0;i<uNP;i++){vec3 L=uPP[i].xyz-P;float d2=dot(L,L);float R=uPP[i].w;if(d2>R*R)continue;float d=sqrt(d2);L/=d;float f=1.-d/R;float at=f*f/(1.+d2*.10);float nl=dot(N,L)*.75+.25;nl=max(nl,0.);vec3 H=normalize(L+V);o+=uPC[i].rgb*at*(nl*dif+max(dot(N,L),0.)*fres(F0,max(dot(V,H),0.))*D_G(max(dot(N,H),0.),max(a,.06))*V_S(max(dot(N,L),0.),max(dot(N,V),.02),a));}
 return o;}
struct Sup{vec3 alb;float rug;float met;float ao;vec3 emi;float hag;float F;float barniz;float trans;};
vec3 ilumina(vec3 P,vec3 N,vec3 V,Sup s){float hag=s.hag;float vis=visC(P+N*2.2,hag);float a=max(s.rug*s.rug,.002);vec3 dif=s.alb*(1.-s.met);vec3 F0=mix(vec3(.04*s.F),s.alb,s.met);float nv=clamp(dot(N,V),1e-3,1.);
 float nl=dot(N,uLuzD);float sm=(nl>0.||s.trans>0.)?sombra(P,N):0.;vec3 H=normalize(uLuzD+V);float vh=clamp(dot(V,H),0.,1.);vec3 F=fres(F0,vh);vec3 c=vec3(0.);float nlp=max(nl,0.);
 c+=uLuzC*sm*nlp*(dif*(1.-F)+F*D_G(max(dot(N,H),0.),max(a,.004))*V_S(nlp,nv,a)*3.14159*.32);
 if(s.trans>0.)c+=uLuzC*sm*dif*s.trans*(max(-nl,0.)*.8+pow(max(dot(-V,uLuzD),0.),4.)*.8);
 float rebote=.16*vis*(1.-.5*N.y);vec3 am0=sh(N);am0=mix(am0,vec3(dot(am0,vec3(.3,.59,.11))),.28);vec3 amb=am0*vis*(.42+.58*vis)*2.05+uLuzC*max(uLuzD.y,0.)*rebote*vis*vec3(1.,.93,.83)*.62;amb+=uSH[0]*.10;
 vec3 nn=luzNoche(P,N,hag);c+=dif*(amb+nn)*s.ao;
 vec3 R=reflect(-V,N);float so=clamp(pow(nv+s.ao*vis,exp2(-14.*a-1.))-1.+s.ao*vis,0.,1.);so=mix(so,vis*s.ao,.35);
 vec2 br=vec2(-1.04,1.04)*(min((1.-s.rug)*(1.-s.rug),exp2(-9.28*nv))*(1.-s.rug)+(s.rug*-.0275+.0425))+vec2(s.rug*-.572+1.04,s.rug*.022-.04);
 vec3 spec=F0*br.x+br.y*s.F;vec3 eR=envL(R,s.rug);c+=eR*spec*mix(.35,1.,so);
#ifdef BARNIZ
 if(s.barniz>0.){float fr=.04+.96*pow(1.-nv,5.);vec3 e2=envL(R,.03);c=c*(1.-fr*s.barniz)+e2*fr*s.barniz*mix(.4,1.,so);c+=uLuzC*sm*nlp*D_G(max(dot(N,H),0.),.0045)*V_S(nlp,nv,.0045)*(.04+.96*pow(1.-vh,5.))*s.barniz;}
#endif
 c+=locales(P,N,V,dif*.32,F0,max(a,.02));return c+s.emi;}
vec3 niebla(vec3 c,vec3 P){vec3 d=P-cameraPosition;float L=length(d);vec3 v=d/L;float hm=max(P.y,0.)*.5+max(cameraPosition.y,0.)*.5;float den=uNb.x*(1.+2.2*exp(-hm*.018))+uNb.y*uLluvia;float f=1.-exp(-L*den);
#ifdef BAJA_NIEBLA
 vec3 fc=uCiudad*1.0;
#else
 vec3 fc=mix(uCiudad*.95,atmSuave(v),.62);
#endif
 return mix(c,fc,f);}
vec3 filmico(vec3 x){x=max(x,0.);x*=mat3(.94,.03,.03,.045,.925,.03,.03,.045,.925);vec3 a=x*(x*2.35+.045),b=x*(x*2.28+.62)+.155;return clamp(a/b,0.,1.);}
vec3 aSRGB(vec3 c){return mix(c*12.92,1.055*pow(max(c,1e-5),vec3(.41666))-.055,step(.0031308,c));}
void salida(vec3 c,float al){c=clamp(c*uExpo,0.,48.);
#ifdef DIRECTO
 c=filmico(c*1.05);c=mix(vec3(dot(c,vec3(.25,.65,.1))),c,1.10);oC=vec4(aSRGB(clamp(c,0.,1.)),al);
#else
 oC=vec4(c,al);
#endif
}
vec3 desNorm(vec2 t,float k){vec2 n=(t*2.-1.)*k;return vec3(n,sqrt(max(1.-dot(n,n),.05)));}
`;
const NOMU=['uCA','uCB','uSolV','uLuzD','uLuzC','uSH','uCiudad','uExpo','uT','uNoche','uVis','uAlt','uNoc','uRuido','uS0','uMS0','uS1','uMS1','uSP','uSc','uEnv','uEnvN','uNb','uMojado','uLluvia','uViento','uFP','uFD','uNF','uPP','uPC','uNP'];
export class Motor{
  constructor(lienzo,cal='alta'){this.lienzo=lienzo;const r=this.r=new THREE.WebGLRenderer({canvas:lienzo,antialias:cal==='baja',alpha:false,powerPreference:'high-performance',stencil:false,preserveDrawingBuffer:!!(globalThis.location&&location.pathname.includes('/dev/'))});r.outputColorSpace=THREE.LinearSRGBColorSpace;r.toneMapping=THREE.NoToneMapping;r.autoClear=false;r.sortObjects=true;r.info.autoReset=false;this.gl=r.getContext();const g=this.gl;this.fl=!!g.getExtension('EXT_color_buffer_float')||!!g.getExtension('EXT_color_buffer_half_float');g.getExtension('OES_texture_float_linear');this.an=g.getExtension('EXT_texture_filter_anisotropic');
    this.escena=new THREE.Scene();this.escena.matrixWorldAutoUpdate=false;this.esSombra=new THREE.Scene();this.esLejos=new THREE.Scene();this.esEnv=new THREE.Scene();this.esAlfa=new THREE.Scene();this.cam=new THREE.PerspectiveCamera(60,1.7,.18,3600);this.escala=1;this.mats=[];U.uRuido.value=texturaRuido(256);this.poner(cal);
    const tri=new THREE.BufferGeometry();tri.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3));tri.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e9);this.tri=tri;this.camO=new THREE.OrthographicCamera(-1,1,1,-1,0,1);this.paso=new THREE.Scene();this.quad=new THREE.Mesh(tri,null);this.quad.frustumCulled=false;this.paso.add(this.quad);this.hacerPost();}
  poner(cal){this.cal=cal;const q=this.q=CALIDADES[cal];if(!this.fl)q.hdr=false;this.defs={};if(!q.hdr)this.defs.DIRECTO='';if(q.s1)this.defs.SOMBRA_LEJOS='';this.defs.PCF=q.pcf;this.defs.PCFN=q.pcf===3?12:7;if(cal==='baja')this.defs.BAJA_NIEBLA='';if(q.interior)this.defs.INTERIOR='';if(q.detalle)this.defs.DETALLE='';this.defs.NUB=q.nubes;
    const S=(n)=>{const t=new THREE.WebGLRenderTarget(n,n,{depthTexture:new THREE.DepthTexture(n,n,THREE.UnsignedIntType),format:THREE.RedFormat,type:THREE.UnsignedByteType,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter,generateMipmaps:false});t.depthTexture.compareFunction=THREE.LessEqualCompare;t.depthTexture.minFilter=t.depthTexture.magFilter=THREE.LinearFilter;return t;};
    this.rtS0&&this.rtS0.dispose();this.rtS1&&this.rtS1.dispose();this.rtS0=S(q.s0);U.uS0.value=this.rtS0.depthTexture;if(q.s1){this.rtS1=S(q.s1);U.uS1.value=this.rtS1.depthTexture;}else this.rtS1=null;this.radio0=cal==='baja'?34:cal==='media'?46:58;this.radio1=330;U.uSP.value.set(1.35/q.s0,1.35/(q.s1||1),0,0);this.camS0=new THREE.OrthographicCamera(-1,1,1,-1,0,1);this.camS1=new THREE.OrthographicCamera(-1,1,1,-1,0,1);this.s1viejo=1e9;
    this.rtEnv&&this.rtEnv.dispose();this.rtEnv=new THREE.WebGLCubeRenderTarget(q.env,{type:this.fl?THREE.HalfFloatType:THREE.UnsignedByteType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,magFilter:THREE.LinearFilter});U.uEnv.value=this.rtEnv.texture;U.uEnvN.value=Math.log2(q.env)-1;this.camE=new THREE.PerspectiveCamera(90,1,.5,2600);this.caraEnv=0;this.envPos=new THREE.Vector3(1e9,0,0);this.sinEnv=true;this.camE.matrixAutoUpdate=false;}
  // Material con toda la iluminación compartida
  mat(v,f,op={}){const u={};for(const n of NOMU)u[n]=U[n];Object.assign(u,op.u||{});const m=new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:GL_V+v,fragmentShader:(op.env?'#define ES_ENV\n':'')+GL_F+f,uniforms:u,defines:{...this.defs,...(op.d||{})},side:op.lado??THREE.FrontSide,transparent:!!op.transp,depthWrite:op.dw??true,depthTest:op.dt??true,blending:op.mezcla??(op.transp?THREE.NormalBlending:THREE.NoBlending),premultipliedAlpha:!!op.pre,polygonOffset:!!op.po,polygonOffsetFactor:op.po?op.po[0]:0,polygonOffsetUnits:op.po?op.po[1]:0});if(op.nombre)m.name=op.nombre;if(op.df)m.depthFunc=op.df;return m;}
  matS(v,f='void main(){}',op={}){const u={uT:U.uT,uAlt:U.uAlt,uViento:U.uViento,...(op.u||{})};return new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:GL_V+v,fragmentShader:'precision highp float;precision highp sampler2DArray;'+f,uniforms:u,defines:{SOLO_SOMBRA:'',...this.defs,...(op.d||{})},side:op.lado??THREE.DoubleSide,colorWrite:false,polygonOffset:true,polygonOffsetFactor:op.po??1.6,polygonOffsetUnits:3});}
  tam(w,h){const q=this.q;const dpr=Math.min((window.devicePixelRatio||1)*q.px,q.maxPx)*this.escala;const W=Math.max(320,Math.round(w*dpr)),H=Math.max(180,Math.round(h*dpr));if(W===this.W&&H===this.H)return;this.W=W;this.H=H;this.cam.aspect=w/h;this.cam.updateProjectionMatrix();
    if(q.hdr){this.r.setPixelRatio(1);this.r.setSize(W,H,false);const T=THREE;this.rt&&this.rt.dispose();const o={type:T.HalfFloatType,format:T.RGBAFormat,samples:q.msaa,depthBuffer:true,minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false};this.rt=new T.WebGLRenderTarget(W,H,o);this.bl&&this.bl.forEach(b=>b.dispose());this.bl=[];if(q.bloom){let a=W>>1,b=H>>1;for(let k=0;k<5;k++){this.bl.push(new T.WebGLRenderTarget(Math.max(4,a),Math.max(4,b),{type:T.HalfFloatType,format:T.RGBAFormat,depthBuffer:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter}));a>>=1;b>>=1;}}}
    else{this.r.setPixelRatio(1);this.r.setSize(W,H,false);}}
  hacerPost(){const V='in vec3 position;out vec2 t;void main(){t=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}';const mk=(f,u)=>new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:'precision highp float;'+V,fragmentShader:'precision highp float;in vec2 t;layout(location=0) out vec4 o;'+f,uniforms:u,depthTest:false,depthWrite:false,blending:THREE.NoBlending});
    this.mBaja=mk('uniform sampler2D a;uniform vec2 p;uniform float k;void main(){vec3 c=texture(a,t+p*vec2(-.5,-.5)).rgb+texture(a,t+p*vec2(.5,-.5)).rgb+texture(a,t+p*vec2(-.5,.5)).rgb+texture(a,t+p*vec2(.5,.5)).rgb;c*=.25;if(k>0.){c=min(c,vec3(24.));float l=max(c.r,max(c.g,c.b));c*=smoothstep(.85,2.6,l);}o=vec4(c,1.);}',{a:{value:null},p:{value:new THREE.Vector2()},k:{value:0}});
    this.mSube=mk('uniform sampler2D a;uniform vec2 p;uniform float k;void main(){vec3 c=texture(a,t).rgb*4.;c+=2.*(texture(a,t+p*vec2(1.,0.)).rgb+texture(a,t-p*vec2(1.,0.)).rgb+texture(a,t+p*vec2(0.,1.)).rgb+texture(a,t-p*vec2(0.,1.)).rgb);c+=texture(a,t+p).rgb+texture(a,t-p).rgb+texture(a,t+p*vec2(1.,-1.)).rgb+texture(a,t+p*vec2(-1.,1.)).rgb;o=vec4(c/16.*k,1.);}',{a:{value:null},p:{value:new THREE.Vector2()},k:{value:1}});this.mSube.blending=THREE.AdditiveBlending;this.mSube.transparent=true;
    this.mFin=mk(`uniform sampler2D a,b;uniform vec2 p;uniform float kb,uT,vel,dano,noche,gris;
vec3 filmico(vec3 x){x=max(x,0.);x*=mat3(.94,.03,.03,.045,.925,.03,.03,.045,.925);vec3 a=x*(x*2.35+.045),b=x*(x*2.28+.62)+.155;return clamp(a/b,0.,1.);}
vec3 aS(vec3 c){return mix(c*12.92,1.055*pow(max(c,1e-5),vec3(.41666))-.055,step(.0031308,c));}float L(vec3 c){return dot(c,vec3(.3,.59,.11));}
vec3 tm(vec3 c){return aS(filmico(c*1.05));}
vec3 lee(vec2 q){vec3 c=texture(a,q).rgb;
#ifdef VEL
 if(vel>.01){vec2 d=(q-vec2(.5,.46));float r=dot(d,d);vec2 s=d*vel*min(r*3.,.6)*.020;for(int i=1;i<5;i++)c+=texture(a,q-s*float(i)).rgb;c*=.2;}
#endif
 return c;}
void main(){vec2 q=t;vec3 h=lee(q);vec3 c;
#ifdef FXAA
 vec3 m=tm(h);float lm=L(m),n=L(tm(texture(a,q+vec2(0.,p.y)).rgb)),s=L(tm(texture(a,q-vec2(0.,p.y)).rgb)),e=L(tm(texture(a,q+vec2(p.x,0.)).rgb)),w=L(tm(texture(a,q-vec2(p.x,0.)).rgb));float mx=max(lm,max(max(n,s),max(e,w))),mn=min(lm,min(min(n,s),min(e,w)));if(mx-mn>max(.045,mx*.11)){bool hz=abs(n+s-2.*lm)>=abs(e+w-2.*lm);vec2 st=hz?vec2(0.,p.y):vec2(p.x,0.);float a1=hz?s:w,a2=hz?n:e;if(abs(a1-lm)>abs(a2-lm))st=-st;h=mix(h,(texture(a,q+st*.5).rgb+texture(a,q+st*.5+(hz?vec2(p.x,0.):vec2(0.,p.y))).rgb+texture(a,q+st*.5-(hz?vec2(p.x,0.):vec2(0.,p.y))).rgb)/3.,.8);}
#endif
 h+=texture(b,q).rgb*kb;c=filmico(h*1.05);float l=L(c);
 c=mix(vec3(l),c,mix(1.16,1.04,noche));c=pow(max(c,0.),vec3(1.03,1.,.985));c=mix(c,c*c*(3.-2.*c),.26);vec3 so=mix(vec3(-.004,.002,.010),vec3(.0,.002,.012),noche);c+=so*(1.-l)*(1.-l);c*=mix(vec3(1.02,1.,.965),vec3(.98,1.,1.04),noche);
 vec2 d=q-.5;c*=1.-dot(d,d)*.42;c=mix(c,vec3(L(c))*.8,gris);c=mix(c,vec3(.55,.02,.01)*(.4+l),dano*smoothstep(.12,.55,dot(d,d)*1.5));vec3 g=aS(clamp(c,0.,1.));float r=fract(sin(dot(gl_FragCoord.xy+fract(uT)*61.,vec2(12.9898,78.233)))*43758.5453);g+=(r-.5)*.012;o=vec4(g,1.);}`,{a:{value:null},b:{value:null},p:{value:new THREE.Vector2()},kb:{value:.055},uT:U.uT,vel:{value:0},dano:{value:0},noche:U.uNoche,gris:{value:0}});}
  dibQ(m,rt){this.quad.material=m;this.r.setRenderTarget(rt);this.r.render(this.paso,this.camO);}
  ajustaS(cam,centro,rad,L,N,prof=420){const f=new THREE.Vector3().copy(L).normalize();const up=Math.abs(f.y)>.98?new THREE.Vector3(1,0,0):new THREE.Vector3(0,1,0);const x=new THREE.Vector3().crossVectors(up,f).normalize(),y=new THREE.Vector3().crossVectors(f,x);const tex=2*rad/N;const cx=Math.round(centro.dot(x)/tex)*tex,cy=Math.round(centro.dot(y)/tex)*tex,cz=centro.dot(f);const P=new THREE.Vector3().addScaledVector(x,cx).addScaledVector(y,cy).addScaledVector(f,cz+prof);cam.left=-rad;cam.right=rad;cam.top=rad;cam.bottom=-rad;cam.near=1;cam.far=prof*2;cam.updateProjectionMatrix();cam.matrixWorld.makeBasis(x,y,f).setPosition(P);cam.matrixWorldInverse.copy(cam.matrixWorld).invert();cam.matrixAutoUpdate=false;cam.matrixWorldAutoUpdate=false;return new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);}
  sombras(centro,cuadro,forzar){const r=this.r,q=this.q;const L=U.uLuzD.value;if(cuadro%q.cadaS===0||forzar){U.uSc.value.copy(centro);U.uMS0.value.copy(this.ajustaS(this.camS0,centro,this.radio0,L,q.s0,260));r.setRenderTarget(this.rtS0);r.clear(false,true,false);r.render(this.esSombra,this.camS0);}
    if(this.rtS1&&(forzar||this.s1viejo>50||!this.s1c||this.s1c.distanceTo(centro)>45||this.s1L.distanceTo(L)>.006)){this.s1viejo=0;this.s1c=centro.clone();this.s1L=L.clone();U.uMS1.value.copy(this.ajustaS(this.camS1,centro,this.radio1,L,q.s1,900));r.setRenderTarget(this.rtS1);r.clear(false,true,false);r.render(this.esLejos,this.camS1);}}
  capturaEnv(pos,caras=1){const C=[[1,0,0,0,-1,0],[-1,0,0,0,-1,0],[0,1,0,0,0,1],[0,-1,0,0,0,-1],[0,0,1,0,-1,0],[0,0,-1,0,-1,0]];const r=this.r,c=this.camE;for(let k=0;k<caras;k++){const i=this.caraEnv;if(i===0)this.envPos.copy(pos);const[fx,fy,fz,ux,uy,uz]=C[i];const f=new THREE.Vector3(fx,fy,fz),u=new THREE.Vector3(ux,uy,uz),x=new THREE.Vector3().crossVectors(f,u);c.matrixWorld.makeBasis(x,u,f.clone().negate()).setPosition(this.envPos);c.matrixWorldInverse.copy(c.matrixWorld).invert();c.matrixWorldAutoUpdate=false;this.rtEnv.texture.generateMipmaps=i===5;r.setRenderTarget(this.rtEnv,i);r.clear(true,true,false);r.render(this.esEnv,c);this.caraEnv=(i+1)%6;}r.setRenderTarget(null);}
  pinta(est={}){const r=this.r,q=this.q,c=this.cam;c.updateMatrixWorld();const rt=q.hdr?this.rt:null;r.setRenderTarget(rt);r.setClearColor(0,1);r.clear(true,true,false);r.render(this.escena,c);r.render(this.esAlfa,c);if(!q.hdr)return;
    if(q.bloom){let s=this.rt.texture,w=this.W,h=this.H;this.bl.forEach((b,k)=>{const m=this.mBaja;m.uniforms.a.value=s;m.uniforms.p.value.set(1/w,1/h);m.uniforms.k.value=k===0?1:0;this.dibQ(m,b);s=b.texture;w=b.width;h=b.height;});for(let k=this.bl.length-1;k>0;k--){const m=this.mSube;m.uniforms.a.value=this.bl[k].texture;m.uniforms.p.value.set(1/this.bl[k].width,1/this.bl[k].height);m.uniforms.k.value=.95;this.dibQ(m,this.bl[k-1]);}}
    const m=this.mFin;const d=(q.msaa?'':'F')+(est.vel>.01&&this.cal!=='media'?'V':'');if(m.userData.d!==d){m.userData.d=d;m.defines={};if(d.includes('F'))m.defines.FXAA='';if(d.includes('V'))m.defines.VEL='';m.needsUpdate=true;}m.uniforms.a.value=this.rt.texture;m.uniforms.b.value=q.bloom?this.bl[0].texture:null;m.uniforms.kb.value=q.bloom?lerp(.05,.085,U.uNoche.value):0;m.uniforms.p.value.set(1/this.W,1/this.H);m.uniforms.vel.value=est.vel||0;m.uniforms.dano.value=est.dano||0;m.uniforms.gris.value=est.gris||0;this.dibQ(m,null);}
  // Textura en capas creada capa por capa a partir de imágenes ya decodificadas
  capas(w,h,n,srgb,aniso=this.q.aniso,rep=true){const g=this.gl,t=g.createTexture();const lv=Math.floor(Math.log2(Math.max(w,h)))+1;g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D_ARRAY,t);g.texStorage3D(g.TEXTURE_2D_ARRAY,lv,srgb?g.SRGB8_ALPHA8:g.RGBA8,w,h,n);const P=(a,b)=>g.texParameteri(g.TEXTURE_2D_ARRAY,a,b);P(g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);P(g.TEXTURE_MAG_FILTER,g.LINEAR);const W=rep?g.REPEAT:g.CLAMP_TO_EDGE;P(g.TEXTURE_WRAP_S,W);P(g.TEXTURE_WRAP_T,W);if(this.an)g.texParameterf(g.TEXTURE_2D_ARRAY,this.an.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(aniso,g.getParameter(this.an.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));this.r.resetState();const x=new THREE.DataArrayTexture(null,w,h,n);this.r.properties?0:0;x.userData={gl:t,srgb,w,h};this.enlaza(x,t);return x;}
  enlaza(x,t){const p=this.r.properties.get(x);p.__webglTexture=t;p.__webglInit=true;x.version=0;}
  capa(x,i,img,volt=false){const g=this.gl;g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D_ARRAY,x.userData.gl);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,volt);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL,g.NONE);g.pixelStorei(g.UNPACK_ALIGNMENT,4);g.texSubImage3D(g.TEXTURE_2D_ARRAY,0,0,0,i,x.userData.w,x.userData.h,1,g.RGBA,g.UNSIGNED_BYTE,img);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);this.r.resetState();}
  mips(x){const g=this.gl;g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D_ARRAY,x.userData.gl);g.generateMipmap(g.TEXTURE_2D_ARRAY);this.r.resetState();}
  tex2(img,srgb,rep=false,volt=false){const t=new THREE.Texture(img);t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;t.wrapS=t.wrapT=rep?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;t.flipY=volt;t.anisotropy=this.q.aniso;t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;t.premultiplyAlpha=false;t.needsUpdate=true;return t;}
}
