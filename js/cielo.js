// Cielo, sol, luna, nubes y luz ambiental. Todo sale de una tabla de dispersión atmosférica calculada en la CPU.
import * as THREE from '../lib/three.module.js'; import {clamp,lerp,suave} from './util.js';
const TU=48,TV=32; // azimut relativo al sol x elevación
const BR=[5.8e-6,13.5e-6,33.1e-6],BO=[.65e-6*1.0,1.9e-6*1.0,.085e-6*1.0],HR=8000,HM=1250,RT=6371e3;
const masa=(c)=>{const z=Math.acos(clamp(c,-1,1))*180/Math.PI;return z<96?1/(Math.max(c,-.09)+.15*Math.pow(Math.max(93.885-z,.4),-1.253)):60;};
export class Cielo{
  constructor(){this.hora=9.5;this.nub=.35;this.lluvia=0;this.sol=new THREE.Vector3();this.luzDir=new THREE.Vector3(0,1,0);this.luzCol=new THREE.Vector3();this.sh=Array.from({length:9},()=>new THREE.Vector3());this.A=new Float32Array(TU*TV*4);this.B=new Float32Array(TU*TV*4);
    const mk=d=>{const t=new THREE.DataTexture(d,TU,TV,THREE.RGBAFormat,THREE.HalfFloatType);t.magFilter=t.minFilter=THREE.LinearFilter;t.wrapS=t.wrapT=THREE.ClampToEdgeWrapping;return t;};this.hA=new Uint16Array(TU*TV*4);this.hB=new Uint16Array(TU*TV*4);this.tA=mk(this.hA);this.tB=mk(this.hB);this.expo=1;this.noche=0;this.amb=new THREE.Vector3();this.ciudad=new THREE.Vector3();this.dirs=[];for(let k=0;k<220;k++){const y=1-2*(k+.5)/220,a=k*2.399963,r=Math.sqrt(1-y*y);this.dirs.push([r*Math.cos(a),y,r*Math.sin(a)]);}}
  posSol(h){const a=(h-6)/12*Math.PI,t=.42;return this.sol.set(Math.cos(a),Math.sin(a)*Math.cos(t),Math.sin(a)*Math.sin(t)).normalize();}
  *tabla(){const s=this.sol,E=22,turb=lerp(1.0,2.6,this.lluvia)*lerp(1,1.5,this.nub),BM=16e-6*turb;const sy=s.y,A=this.A,B=this.B;const ms=masa(sy);const horiz=Math.hypot(s.x,s.z)||1e-6;
    const N=14;for(let j=0;j<TV;j++){const q=(j+.5)/TV*2-1;const el=Math.sign(q)*q*q*Math.PI/2;const ey=Math.sin(Math.max(el,.002)),er=Math.cos(Math.max(el,.002));
      for(let i=0;i<TU;i++){const az=(i+.5)/TU*Math.PI;const mu=clamp(ey*sy+er*horiz*Math.cos(az),-1,1);const L=Math.min(120000,ey>1e-3?60000/ey:1e9,(-ey*RT+Math.sqrt(ey*ey*RT*RT+2*RT*60000)));let r=[0,0,0],m=[0,0,0],tr=0,tm=0,prev=0;const pr=.0597*(1+mu*mu);
        for(let k=0;k<N;k++){const f1=(k+1)/N,t1=L*f1*f1,dt=t1-prev,t=prev+dt*.5;prev=t1;const h=t*ey+t*t*er*er/(2*RT);const dr=Math.exp(-h/HR),dm=Math.exp(-h/HM);const odr=tr+dr*dt*.5,odm=tm+dm*dt*.5;tr+=dr*dt;tm+=dm*dt;
          // altura del sol vista desde la muestra (sombra de la Tierra)
          const cs=sy+Math.sqrt(2*h/RT);const vis=suave(-.075,.03,cs);const sr=dr*HR*Math.min(ms,38),sm=dm*HM*Math.min(ms,38);
          for(let c=0;c<3;c++){const at=Math.exp(-(BR[c]*(odr+sr)+BM*1.1*(odm+sm)+BO[c]*(odr+sr)*.9));const e=E*at*vis;r[c]+=dr*BR[c]*(e*pr+e*.055)*dt+dm*BM*e*.028*dt;m[c]+=dm*BM*e*dt;}}
        const o=(j*TU+i)*4;const nu=this.lluvia*.8;for(let c=0;c<3;c++){A[o+c]=r[c];B[o+c]=m[c]*(1-nu);}A[o+3]=B[o+3]=1;if(i%12===11)yield;}}
    // noche: resplandor tenue, luna y luz de la ciudad en el horizonte
    const n=suave(.06,-.16,sy);this.noche=suave(.10,-.03,sy);const gl=[.0105,.0085,.0075];for(let j=0;j<TV;j++){const q=(j+.5)/TV*2-1;const g=Math.exp(-Math.max(0,q)*5);for(let i=0;i<TU;i++){const o=(j*TU+i)*4;A[o]+=n*(.0016+gl[0]*g);A[o+1]+=n*(.0030+gl[1]*g);A[o+2]+=n*(.0068+gl[2]*g);}}
    // cielo cubierto: tiende a gris uniforme
    const g=Math.max(this.lluvia*.85,suave(.75,1,this.nub)*.6);if(g>0){let a=0;for(let j=TV>>1;j<TV;j++)for(let i=0;i<TU;i++){const o=(j*TU+i)*4;a+=(A[o]*.3+A[o+1]*.6+A[o+2]*.1);}a/=TU*TV/2;for(let j=0;j<TV;j++)for(let i=0;i<TU;i++){const o=(j*TU+i)*4;const q=.62+.55*(j/TV);A[o]=lerp(A[o],a*.98*q,g);A[o+1]=lerp(A[o+1],a*q,g);A[o+2]=lerp(A[o+2],a*1.06*q,g);}}
    const H=THREE.DataUtils.toHalfFloat;for(let k=0;k<A.length;k++){this.hA[k]=H(Math.min(A[k],60000));this.hB[k]=H(Math.min(B[k],60000));}this.tA.needsUpdate=this.tB.needsUpdate=true;}
  muestra(x,y,z){const s=this.sol;const h=Math.hypot(x,z)||1e-6,hs=Math.hypot(s.x,s.z)||1e-6;const az=Math.acos(clamp((x*s.x+z*s.z)/(h*hs),-1,1))/Math.PI;const el=Math.asin(clamp(y,-1,1))/(Math.PI/2);const v=(Math.sign(el)*Math.sqrt(Math.abs(el))*.5+.5)*TV-.5,u=az*TU-.5;const i=clamp(Math.round(u),0,TU-1),j=clamp(Math.round(v),0,TV-1),o=(j*TU+i)*4;const mu=x*s.x+y*s.y+z*s.z,g=.76;const ph=.0796*(1-g*g)/Math.pow(1+g*g-2*g*mu,1.5);return[this.A[o]+this.B[o]*ph,this.A[o+1]+this.B[o+1]*ph,this.A[o+2]+this.B[o+2]*ph];}
  // versión completa (cambios bruscos de hora) y versión repartida en varios cuadros
  actualizar(){this.g=null;const g=this._gen();while(!g.next().done);}
  avanza(ms){if(!this.g)this.g=this._gen();const t=performance.now();let r;do{r=this.g.next();}while(!r.done&&performance.now()-t<ms);if(r.done){this.g=null;return true;}return false;}
  *_gen(){this.posSol(this.hora);yield*this.tabla();yield;const s=this.sol;const ms=Math.min(masa(s.y),40);const nub=lerp(1,.16,Math.max(this.lluvia,suave(.72,1,this.nub)));const vis=suave(-.035,.05,s.y);const col=[0,1,2].map(c=>7.6*Math.exp(-(BR[c]*HR*ms*1.05+18e-6*HM*ms+BO[c]*HR*ms*.8))*vis*nub);
    if(vis>.002){this.luzDir.copy(s);this.luzCol.fromArray(col);}else{ // luna
      const a=(((this.hora+6)%24)-0)/12*Math.PI;this.luzDir.set(-Math.cos(a)*.8,Math.max(.35,Math.sin(a)*.85),.45).normalize();const f=suave(-.035,-.12,s.y)*lerp(1,.25,this.lluvia);this.luzCol.set(.020*f,.027*f,.043*f);}
    this.luzDir.y=Math.max(this.luzDir.y,.045);this.luzDir.normalize();
    // armónicos esféricos (irradiancia) con rebote del suelo
    const sh=Array.from({length:9},()=>[0,0,0]);const w=4*Math.PI/this.dirs.length;const sk=[0,0,0];for(const[x,y,z]of this.dirs)if(y>0){const c=this.muestra(x,y,z);for(let k=0;k<3;k++)sk[k]+=c[k]*y*w;}
    const L=this.luzDir,LC=this.luzCol;const reb=[.20,.185,.165].map((a,k)=>a*(sk[k]*.75+[LC.x,LC.y,LC.z][k]*L.y*.55)/Math.PI);
    for(const[x,y,z]of this.dirs){const c=y>0?this.muestra(x,y,z):reb;const b=[.282095,.488603*y,.488603*z,.488603*x,1.092548*x*y,1.092548*y*z,.315392*(3*z*z-1),1.092548*x*z,.546274*(x*x-y*y)];for(let k=0;k<9;k++)for(let q=0;q<3;q++)sh[k][q]+=c[q]*b[k]*w;}
    const f=[.282095*Math.PI,.488603*2.094395,.488603*2.094395,.488603*2.094395,1.092548*.785398,1.092548*.785398,.315392*.785398,1.092548*.785398,.546274*.785398];for(let k=0;k<9;k++)this.sh[k].set(sh[k][0]*f[k]/Math.PI,sh[k][1]*f[k]/Math.PI,sh[k][2]*f[k]/Math.PI);
    this.amb.fromArray(sk);const lum=.3*sk[0]+.6*sk[1]+.1*sk[2]+(.3*LC.x+.6*LC.y+.1*LC.z)*Math.max(.15,L.y)*.75;this.lum=lum;this.expo=clamp(1.55/(lum*.42+.40),.05,3.2);
    const c=this.ciudad;c.set(.30,.285,.265).multiply(new THREE.Vector3(sk[0]*.55+LC.x*.16,sk[1]*.55+LC.y*.16,sk[2]*.55+LC.z*.16)).multiplyScalar(1/Math.PI);const nn=this.noche;c.x+=.030*nn;c.y+=.022*nn;c.z+=.014*nn;}
}
export const GLSL_CIELO=`
uniform sampler2D uCA,uCB;uniform vec3 uSolV;
vec3 atm(vec3 d){float h=length(d.xz)+1e-5,hs=length(uSolV.xz)+1e-5;float c=clamp(dot(d.xz,uSolV.xz)/(h*hs),-1.,1.);float u=acos(c)*.31831;float e=asin(clamp(d.y,-1.,1.))*.63662;vec2 t=vec2(u,sign(e)*sqrt(abs(e))*.5+.5);float mu=dot(d,uSolV);float ph=.0796*.4224/pow(max(1.5776-1.52*mu,1e-3),1.5);return texture(uCA,t).rgb+texture(uCB,t).rgb*ph;}
vec3 atmSuave(vec3 d){float h=length(d.xz)+1e-5,hs=length(uSolV.xz)+1e-5;float c=clamp(dot(d.xz,uSolV.xz)/(h*hs),-1.,1.);vec2 t=vec2(acos(c)*.31831,.60);float mu=dot(d,uSolV);float ph=.0796*min(.4224/pow(max(1.5776-1.52*mu,1e-3),1.5),3.2);return texture(uCA,t).rgb+texture(uCB,t).rgb*ph;}
`;
// Ruido repetible para nubes, agua y charcos
export function texturaRuido(n=256){const d=new Uint8Array(n*n*4);const rnd=(x,y,s)=>{let h=(Math.imul(x,374761393)+Math.imul(y,668265263)+Math.imul(s,1274126177))|0;h=Math.imul(h^(h>>>13),1274126177);return((h^(h>>>16))>>>0)/4294967296;};
  const val=(x,y,p,s)=>{const i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);const a=((i%p)+p)%p,b=(a+1)%p,c=((j%p)+p)%p,e=(c+1)%p;return(rnd(a,c,s)*(1-u)+rnd(b,c,s)*u)*(1-v)+(rnd(a,e,s)*(1-u)+rnd(b,e,s)*u)*v;};
  const fb=(x,y,p,o,s)=>{let r=0,a=.5,t=0;for(let k=0;k<o;k++){r+=a*val(x*p,y*p,p,s+k);t+=a;a*=.5;p*=2;}return r/t;};
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x=i/n,y=j/n,o=(j*n+i)*4;d[o]=255*fb(x,y,4,6,1);d[o+1]=255*fb(x,y,8,5,31);d[o+2]=255*(1-Math.abs(2*fb(x,y,6,5,57)-1));d[o+3]=255*val(x*n/2,y*n/2,n/2,91);}
  const t=new THREE.DataTexture(d,n,n,THREE.RGBAFormat);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t;}
