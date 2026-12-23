// Utilidades compartidas: azar con semilla, ruido, matemáticas.
export const clamp=(x,a,b)=>x<a?a:x>b?b:x;
export const lerp=(a,b,t)=>a+(b-a)*t;
export const suave=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
export function azar(semilla){let s=semilla>>>0||1;const f=()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};
  f.r=(a,b)=>a+(b-a)*f();f.i=(a,b)=>Math.floor(a+(b-a+1)*f());f.de=l=>l[Math.floor(f()*l.length)];f.si=p=>f()<p;return f;}
const hash=(x,y,s)=>{let h=(Math.imul(x,374761393)+Math.imul(y,668265263)+Math.imul(s,1274126177))|0;h=Math.imul(h^(h>>>13),1274126177);return((h^(h>>>16))>>>0)/4294967296;};
export function ruido(x,y,s=0){const i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);return lerp(lerp(hash(i,j,s),hash(i+1,j,s),u),lerp(hash(i,j+1,s),hash(i+1,j+1,s),u),v);}
export function fbm(x,y,o=4,s=0){let r=0,a=.5,n=0;for(let k=0;k<o;k++){r+=a*ruido(x,y,s+k*7);n+=a;x=x*2.03+13.7;y=y*2.03+7.1;a*=.5;}return r/n;}
export const angDif=(a,b)=>{let d=(b-a)%(Math.PI*2);if(d>Math.PI)d-=Math.PI*2;if(d<-Math.PI)d+=Math.PI*2;return d;};
export const dist2=(ax,az,bx,bz)=>(ax-bx)*(ax-bx)+(az-bz)*(az-bz);
export const amort=(a,b,l,dt)=>a+(b-a)*(1-Math.exp(-l*dt));
// Curva suave por puntos (Catmull-Rom centrípeta) muestreada cada `paso` metros
export function spline(P,paso=8){const o=[];const n=P.length;const at=(i)=>P[clamp(i,0,n-1)];for(let i=0;i<n-1;i++){const p0=i?at(i-1):[2*P[0][0]-P[1][0],2*P[0][1]-P[1][1]],p1=at(i),p2=at(i+1),p3=i<n-2?at(i+2):[2*P[n-1][0]-P[n-2][0],2*P[n-1][1]-P[n-2][1]];const L=Math.hypot(p2[0]-p1[0],p2[1]-p1[1]);const m=Math.max(1,Math.round(L/paso));for(let k=0;k<m;k++){const t=k/m,t2=t*t,t3=t2*t;const f=q=>.5*((2*p1[q])+(-p0[q]+p2[q])*t+(2*p0[q]-5*p1[q]+4*p2[q]-p3[q])*t2+(-p0[q]+3*p1[q]-3*p2[q]+p3[q])*t3);o.push([f(0),f(1)]);}}o.push([...P[n-1]]);return o;}
export function segPunto(px,pz,ax,az,bx,bz){const dx=bx-ax,dz=bz-az;const l=dx*dx+dz*dz||1e-9;const t=clamp(((px-ax)*dx+(pz-az)*dz)/l,0,1);const x=ax+dx*t,z=az+dz*t;return{t,x,z,d:Math.hypot(px-x,pz-z)};}
