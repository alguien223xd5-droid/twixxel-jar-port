// Bakes sky visibility (volume) and street lighting (map) for the city. gcc -O3 -march=native -ffast-math -fopenmp
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define HN 1025
static short Hs[HN*HN]; static float hg(float x,float z){float u=(x+1024)*.5f,v=(z+1024)*.5f;if(u<0)u=0;if(v<0)v=0;if(u>HN-1.01f)u=HN-1.01f;if(v>HN-1.01f)v=HN-1.01f;int i=u,j=v;u-=i;v-=j;short*p=Hs+j*HN+i;return((p[0]*(1-u)+p[1]*u)*(1-v)+(p[HN]*(1-u)+p[HN+1]*u)*v)*.01f;}
#define MN 1640
#define MS 0.8f   /* 1312 m city square */
#define MX -656.f
#define MZ -626.f
static float*T; static inline float top(float x,float z){int i=(int)((x-MX)/MS),j=(int)((z-MZ)/MS);if(i<0||j<0||i>=MN||j>=MN)return -100;return T[j*MN+i];}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");if(fread(Hs,2,HN*HN,f)!=HN*HN)return 1;fclose(f);f=fopen(v[2],"rb");int n[3];if(fread(n,4,3,f)!=3)return 1;float*B=malloc(n[0]*20),*L=malloc(n[1]*32),*S=malloc(n[2]*32);if(fread(B,20,n[0],f)!=n[0]||fread(L,32,n[1],f)!=n[1]||fread(S,32,n[2],f)!=n[2])return 2;fclose(f);
 T=malloc(4*(size_t)MN*MN);for(int k=0;k<MN*MN;k++)T[k]=-100;for(int b=0;b<n[0];b++){float*q=B+5*b;for(int j=(q[1]-MZ)/MS;j<=(q[3]-MZ)/MS;j++)for(int i=(q[0]-MX)/MS;i<=(q[2]-MX)/MS;i++)if(i>=0&&j>=0&&i<MN&&j<MN){float x=MX+(i+.5f)*MS,z=MZ+(j+.5f)*MS;if(x>q[0]&&x<q[2]&&z>q[1]&&z<q[3]&&q[4]>T[j*MN+i])T[j*MN+i]=q[4];}}
 enum{W=256,NS=12,ND=72};static const float HH[NS]={.6f,2.5f,5,8,12,18,26,38,55,80,115,160};float cs=1280.f/W;unsigned char*V=malloc(W*W*NS);unsigned char*ok=malloc(W*W*NS);
 #pragma omp parallel for schedule(dynamic,2)
 for(int j=0;j<W;j++)for(int i=0;i<W;i++){float x=-640+(i+.5f)*cs,z=-610+(j+.5f)*cs,g=hg(x,z);for(int s=0;s<NS;s++){float y=g+HH[s];int id=(s*W+j)*W+i;if(top(x,z)>y){V[id]=0;ok[id]=0;continue;}float acc=0,tw=0;for(int d=0;d<ND;d++){float uz=1-(d+.5f)/ND;float a=2.39996323f*d;float r=sqrtf(1-uz*uz);float dx=r*cosf(a),dz=r*sinf(a);float w=.35f+uz;tw+=w;float t=1.2f,hit=0;if(uz<.985f)while(t<260){float px=x+dx*t,pz=z+dz*t,py=y+uz*t;if(py>g+215)break;if(top(px,pz)>py){hit=1;break;}t+=t<30?1.1f:(t<90?2.0f:3.5f);}if(!hit)acc+=w;}V[id]=(unsigned char)(255*acc/tw+.5f);ok[id]=1;}}
 // fill cells that fall inside buildings from their valid neighbours
 for(int s=0;s<NS;s++)for(int it=0;it<14;it++){unsigned char*o2=malloc(W*W);memcpy(o2,ok+s*W*W,W*W);unsigned char*v2=malloc(W*W);memcpy(v2,V+s*W*W,W*W);for(int j=0;j<W;j++)for(int i=0;i<W;i++){int k=j*W+i;if(o2[k])continue;int a=0,m=0;for(int q=-1;q<=1;q++)for(int p=-1;p<=1;p++){int I=i+p,J=j+q;if(I<0||J<0||I>=W||J>=W)continue;int r=J*W+I;if(o2[r]){a+=v2[r];m++;}}if(m){V[s*W*W+k]=a/m;ok[s*W*W+k]=1;}}free(o2);free(v2);}
 f=fopen(v[3],"wb");fwrite(V,1,W*W*NS,f);fclose(f);
 // street light map, 2 m texels
 enum{Q=1024};float*E=calloc(Q*Q*3,4);
 for(int l=0;l<n[1];l++){float*p=L+8*l;float lx=p[0],lz=p[1],lh=p[2],R=p[7],I=p[6];float gy=hg(lx,lz);int i0=(lx-R+1024)/2,i1=(lx+R+1024)/2,j0=(lz-R+1024)/2,j1=(lz+R+1024)/2;for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){if(i<0||j<0||i>=Q||j>=Q)continue;float x=-1024+(i+.5f)*2,z=-1024+(j+.5f)*2;float d=hypotf(x-lx,z-lz);if(d>R)continue;float e=I*lh*lh*lh/powf(d*d+lh*lh,1.5f);float fo=1-d/R;e*=fo*(2-fo);int st=d/1.4f;float bl=0;for(int k=1;k<st;k++){float t=(float)k/st;float px=lx+(x-lx)*t,pz=lz+(z-lz)*t;if(top(px,pz)>gy+lh*(1-t)+1.2f){bl=1;break;}}if(bl)continue;for(int k=0;k<3;k++)E[(j*Q+i)*3+k]+=e*p[3+k];}}
 // glow in front of shop windows: x0,z0,x1,z1,nx,nz,intensity,warmth
 for(int s=0;s<n[2];s++){float*p=S+8*s;float x0=p[0],z0=p[1],x1=p[2],z1=p[3];float len=hypotf(x1-x0,z1-z0);int m=len/1.0f+1;for(int a=0;a<=m;a++)for(int b=0;b<9;b++){float t=(float)a/m;float d=.3f+b*1.0f;float x=x0+(x1-x0)*t+p[4]*d,z=z0+(z1-z0)*t+p[5]*d;int i=(x+1024)/2,j=(z+1024)/2;if(i<0||j<0||i>=Q||j>=Q)continue;float e=p[6]*.16f*expf(-d*.33f);float w=p[7];E[(j*Q+i)*3]+=e*(1.f);E[(j*Q+i)*3+1]+=e*(.95f-.25f*w);E[(j*Q+i)*3+2]+=e*(.95f-.60f*w);}}
 // spread light a little under eaves/inside walls so vertical faces pick it up
 for(int it=0;it<2;it++){float*G=malloc(Q*Q*12);memcpy(G,E,Q*Q*12);for(int j=1;j<Q-1;j++)for(int i=1;i<Q-1;i++)for(int k=0;k<3;k++){float a=0,mx=0;for(int q=-1;q<=1;q++)for(int p=-1;p<=1;p++){float e=G[((j+q)*Q+i+p)*3+k];a+=e;if(e>mx)mx=e;}float c0=G[(j*Q+i)*3+k];float bl=c0*.4f+a/9*.6f;if(c0<.01f)bl=mx*.6f;E[(j*Q+i)*3+k]=bl;}free(G);}
 unsigned char*O=malloc(Q*Q*3);for(int k=0;k<Q*Q*3;k++){float e=sqrtf(E[k]/2.2f);O[k]=e>1?255:(unsigned char)(e*255+.5f);}f=fopen(v[4],"wb");fwrite(O,1,Q*Q*3,f);fclose(f);printf("ok %d boxes %d lamps %d shops\n",n[0],n[1],n[2]);return 0;}
