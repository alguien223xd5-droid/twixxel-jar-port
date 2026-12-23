import fs from 'fs'; import {MeshoptSimplifier,MeshoptEncoder} from 'meshoptimizer';
await MeshoptSimplifier.ready; const R='./temporal/people/raw/'; const meta=JSON.parse(fs.readFileSync(R+'meta.json')); const rd=(f,T)=>{const b=fs.readFileSync(R+f);return new T(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));};
const chunks=[];let off=0;const push=(ta)=>{const b=Buffer.from(ta.buffer,ta.byteOffset,ta.byteLength);const pad=(4-(off%4))%4;if(pad){chunks.push(Buffer.alloc(pad));off+=pad;}const o=off;chunks.push(b);off+=b.length;return o;};
const an=JSON.parse(fs.readFileSync(R+'anim.json'));an.qo=push(rd('anim.q',Int16Array));an.ro=push(rd('anim.r',Int16Array));
const people=[];
for(const m of meta){const P=rd(m.name+'.p',Float32Array),N=rd(m.name+'.n',Float32Array),U=rd(m.name+'.uv',Float32Array),I=rd(m.name+'.i',Uint32Array),SI=rd(m.name+'.si',Uint8Array),SW=rd(m.name+'.sw',Float32Array),T=rd(m.name+'.t',Uint8Array);
 const nv=P.length/3;const A=new Float32Array(nv*5);for(let i=0;i<nv;i++){A[i*5]=N[i*3];A[i*5+1]=N[i*3+1];A[i*5+2]=N[i*3+2];A[i*5+3]=U[i*2];A[i*5+4]=U[i*2+1];}
 const targets=m.name==='heroe'?[14000,4500,900]:[6500,2200,600];const lods=[];let src=I;
 for(const t of targets){const [idx,err]=MeshoptSimplifier.simplifyWithAttributes(src,P,3,A,5,[.35,.35,.35,.6,.6],null,Math.min(src.length,t*3),.05,['Prune']);let ii=idx;if(ii.length>t*3*1.35){const [j]=MeshoptSimplifier.simplifySloppy(ii,P,3,null,t*3,.08);ii=j;}
  const map=new Int32Array(nv).fill(-1);const vv=[];const oi=new Uint16Array(ii.length);for(let k=0;k<ii.length;k++){const v=ii[k];if(map[v]<0){map[v]=vv.length;vv.push(v);}oi[k]=map[v];}
  const n=vv.length;const p=new Int16Array(n*4),nn=new Int8Array(n*4),u=new Uint16Array(n*2),si=new Uint8Array(n*4),sw=new Uint8Array(n*4);
  vv.forEach((v,k)=>{for(let c=0;c<3;c++){p[k*4+c]=Math.round(P[v*3+c]*16000);nn[k*4+c]=Math.round(N[v*3+c]*127);}p[k*4+3]=T[v];u[k*2]=Math.round(Math.min(1,Math.max(0,U[v*2]))*65535);u[k*2+1]=Math.round(Math.min(1,Math.max(0,U[v*2+1]))*65535);let s=0;for(let c=0;c<4;c++){si[k*4+c]=SI[v*4+c];sw[k*4+c]=Math.round(SW[v*4+c]*255);s+=sw[k*4+c];}sw[k*4]+=255-s;});
  lods.push({n,i:oi.length,p:push(p),nn:push(nn),u:push(u),si:push(si),sw:push(sw),ix:push(oi),err:+err.toFixed(4)});src=I;}
 people.push({...m,lods});console.log(m.name.padEnd(12),lods.map(l=>`${l.i/3|0}t/${l.n}v e${l.err}`).join('  '));}
fs.mkdirSync('../datos',{recursive:true});fs.writeFileSync('../datos/gente.bin',Buffer.concat(chunks));fs.writeFileSync('../datos/gente.json',JSON.stringify({anim:an,people}));console.log('bin',off);
