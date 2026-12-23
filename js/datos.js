// Carga de archivos con progreso
import * as THREE from '../lib/three.module.js';
// Los binarios viajan como texto base64: cargan en cualquier servidor y se comprimen en el camino
const deB64=s=>{if(Uint8Array.fromBase64)return Uint8Array.fromBase64(s).buffer;const d=atob(s),n=d.length,a=new Uint8Array(n);for(let i=0;i<n;i++)a[i]=d.charCodeAt(i);return a.buffer;};
export class Cargador{constructor(aviso){this.n=0;this.h=0;this.aviso=aviso||(()=>{});}
  _t(p){this.n++;return p.then(x=>{this.h++;this.aviso(this.h,this.n);return x;});}
  async _f(u,k=0){try{const r=await fetch(u);if(!r.ok)throw new Error(r.status+' '+u);return r;}catch(e){if(k<2){await new Promise(r=>setTimeout(r,500*(k+1)));return this._f(u,k+1);}throw e;}}
  json(u){return this._t(this._f(u).then(r=>r.json()));}
  bin(u){return this._t(this._f(u+'.b64.json').then(r=>r.json()).then(deB64));}
  img(u,op={}){return this._t(this._f(u).then(r=>r.blob()).then(b=>createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none',...op})).catch(()=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error('imagen '+u));i.src=u;})));}}
// Lee una malla compacta (posición Int16x4, normal Int8x4, uv Uint16x2, índice Uint16)
export function malla(buf,l,extra){const g=new THREE.BufferGeometry();g.setAttribute('aP',new THREE.BufferAttribute(new Int16Array(buf,l.p,l.n*4),4,false));g.setAttribute('aN',new THREE.BufferAttribute(new Int8Array(buf,l.nn,l.n*4),4,true));g.setAttribute('aU',new THREE.BufferAttribute(new Uint16Array(buf,l.u,l.n*2),2,true));if(l.si!=null){g.setAttribute('aI',new THREE.BufferAttribute(new Uint8Array(buf,l.si,l.n*4),4,false));g.setAttribute('aW',new THREE.BufferAttribute(new Uint8Array(buf,l.sw,l.n*4),4,true));}g.setIndex(new THREE.BufferAttribute(new Uint16Array(buf,l.ix,l.i),1));g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e9);return g;}
// Copia con instancias: comparte los atributos de la malla
export function conInst(g,atr,max){const o=new THREE.InstancedBufferGeometry();for(const k in g.attributes)o.setAttribute(k,g.attributes[k]);if(g.index)o.setIndex(g.index);for(const[k,n,T,norm]of atr){const a=new THREE.InstancedBufferAttribute(new (T||Float32Array)(max*n),n,!!norm);a.setUsage(THREE.DynamicDrawUsage);o.setAttribute(k,a);}o.instanceCount=0;o.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e9);return o;}
