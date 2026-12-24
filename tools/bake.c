// Light baker: soft direct light + 2 diffuse bounces + emissive surfaces, two light groups (A steady, F flame).
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC bake.c -o ../build/bake.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
typedef struct {float x,y,z;} v3;
static inline v3 V(float a,float b,float c){v3 r={a,b,c};return r;}
static inline v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);} static inline v3 mul(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);}
static inline float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline v3 cross(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static inline v3 norm(v3 a){return mul(a,1.f/sqrtf(dot(a,a)+1e-20f));}
#define AT(p,i) V((p)[3*(i)],(p)[3*(i)+1],(p)[3*(i)+2])
typedef struct {float lo[3];int a;float hi[3];int n;} Node;            // n>0 leaf: a=first tri, n=count; else a=left child (right=a+1)
typedef struct {v3 p,e1,e2;int id;} Tri;
static Node*N_;static Tri*T_;static int nn,nt;static const float*UV;static const int*FI;static const int*MI;
// material: mode 0 opaque 1 cutout 2 skip(blend/add) ; tex 64x64 rgba float ; emissive ; twosided
static const int*Mm;static const float*Mt;static const float*Me;static int R=64;
static const float*Lp;static int nl;static float sky[3];                // light: x y z r  cr cg cb group
static int*order;static float*cen,*blo,*bhi;
static void build(int ni,int a,int b,int depth){
  Node*n=&N_[ni];for(int k=0;k<3;k++){n->lo[k]=1e30f;n->hi[k]=-1e30f;}float cl[3]={1e30f,1e30f,1e30f},ch[3]={-1e30f,-1e30f,-1e30f};
  for(int i=a;i<b;i++){int t=order[i];for(int k=0;k<3;k++){n->lo[k]=fminf(n->lo[k],blo[3*t+k]);n->hi[k]=fmaxf(n->hi[k],bhi[3*t+k]);cl[k]=fminf(cl[k],cen[3*t+k]);ch[k]=fmaxf(ch[k],cen[3*t+k]);}}
  if(b-a<=4||depth>58){n->a=a;n->n=b-a;return;}
  float best=1e30f;int bk=-1,bs=0;enum{B=14};
  for(int k=0;k<3;k++){float w=ch[k]-cl[k];if(w<1e-7f)continue;int c[B]={0};float L[B][3],H[B][3];for(int j=0;j<B;j++)for(int q=0;q<3;q++){L[j][q]=1e30f;H[j][q]=-1e30f;}
    for(int i=a;i<b;i++){int t=order[i];int j=(int)((cen[3*t+k]-cl[k])/w*B);if(j>=B)j=B-1;c[j]++;for(int q=0;q<3;q++){L[j][q]=fminf(L[j][q],blo[3*t+q]);H[j][q]=fmaxf(H[j][q],bhi[3*t+q]);}}
    float ar[B];int cr[B];float l[3]={1e30f,1e30f,1e30f},h[3]={-1e30f,-1e30f,-1e30f};int s=0;for(int j=B-1;j>0;j--){s+=c[j];for(int q=0;q<3;q++){l[q]=fminf(l[q],L[j][q]);h[q]=fmaxf(h[q],H[j][q]);}float x=h[0]-l[0],y=h[1]-l[1],z=h[2]-l[2];ar[j]=s?x*y+y*z+z*x:0;cr[j]=s;}
    for(int q=0;q<3;q++){l[q]=1e30f;h[q]=-1e30f;}s=0;for(int j=0;j<B-1;j++){s+=c[j];for(int q=0;q<3;q++){l[q]=fminf(l[q],L[j][q]);h[q]=fmaxf(h[q],H[j][q]);}if(!s||!cr[j+1])continue;float x=h[0]-l[0],y=h[1]-l[1],z=h[2]-l[2];float co=(x*y+y*z+z*x)*s+ar[j+1]*cr[j+1];if(co<best){best=co;bk=k;bs=j;}}}
  int m;if(bk<0){m=(a+b)/2;}else{float w=ch[bk]-cl[bk];int i=a,j=b-1;while(i<=j){int q=(int)((cen[3*order[i]+bk]-cl[bk])/w*B);if(q>=B)q=B-1;if(q<=bs)i++;else{int t=order[i];order[i]=order[j];order[j]=t;j--;}}m=i;if(m==a||m==b)m=(a+b)/2;}
  int c;
  #pragma omp atomic capture
  {c=nn;nn+=2;}
  n->a=c;n->n=0;
  #pragma omp task if(b-a>20000)
  build(c,a,m,depth+1);
  build(c+1,m,b,depth+1);
  #pragma omp taskwait
}
static inline void texat(int m,float u,float v,float*c){u-=floorf(u);v-=floorf(v);int x=(int)(u*R)&(R-1),y=(int)((1-v)*R)&(R-1);const float*t=Mt+((size_t)m*R*R+y*R+x)*4;c[0]=t[0];c[1]=t[1];c[2]=t[2];c[3]=t[3];}
typedef struct {float t,u,v;int tri;} Hit;
static int trace(v3 o,v3 d,float tmax,int any,Hit*h){
  float ix=1/(fabsf(d.x)<1e-9f?1e-9f:d.x),iy=1/(fabsf(d.y)<1e-9f?1e-9f:d.y),iz=1/(fabsf(d.z)<1e-9f?1e-9f:d.z);int st[128],sp=0,cur=0,hit=0;h->t=tmax;h->tri=-1;
  for(;;){Node*n=&N_[cur];
    if(n->n){for(int i=n->a;i<n->a+n->n;i++){Tri*T=&T_[i];v3 p=cross(d,T->e2);float det=dot(T->e1,p);if(fabsf(det)<1e-14f)continue;float inv=1/det;v3 s=sub(o,T->p);float u=dot(s,p)*inv;if(u<0||u>1)continue;v3 q=cross(s,T->e1);float v=dot(d,q)*inv;if(v<0||u+v>1)continue;float t=dot(T->e2,q)*inv;if(t<1e-4f||t>=h->t)continue;
        int m=MI[T->id];if(Mm[m]==1){const int*f=FI+3*T->id;float w=1-u-v,uu=w*UV[2*f[0]]+u*UV[2*f[1]]+v*UV[2*f[2]],vv=w*UV[2*f[0]+1]+u*UV[2*f[1]+1]+v*UV[2*f[2]+1],c[4];texat(m,uu,vv,c);if(c[3]<.5f)continue;}
        h->t=t;h->u=u;h->v=v;h->tri=T->id;hit=1;if(any)return 1;}
      if(!sp)return hit;cur=st[--sp];continue;}
    float tn[2];for(int c=0;c<2;c++){Node*q=&N_[n->a+c];float a=(q->lo[0]-o.x)*ix,b=(q->hi[0]-o.x)*ix,t0=fminf(a,b),t1=fmaxf(a,b);a=(q->lo[1]-o.y)*iy;b=(q->hi[1]-o.y)*iy;t0=fmaxf(t0,fminf(a,b));t1=fminf(t1,fmaxf(a,b));a=(q->lo[2]-o.z)*iz;b=(q->hi[2]-o.z)*iz;t0=fmaxf(t0,fminf(a,b));t1=fminf(t1,fmaxf(a,b));tn[c]=(t1>=fmaxf(t0,0)&&t0<h->t)?t0:1e30f;}
    int f=tn[0]<=tn[1]?0:1;if(tn[f]>1e29f){if(!sp)return hit;cur=st[--sp];continue;}if(tn[1-f]<1e29f)st[sp++]=n->a+1-f;cur=n->a+f;}
}
// lights per 2 m cell
static int*cs,*cl_;static float g0[3];static int gd[3];
#define CELL 2.0f
#define MAXL 24
static void grid(const float*P,int n){for(int k=0;k<3;k++){float a=1e30f,b=-1e30f;for(int i=0;i<n;i++){a=fminf(a,P[3*i+k]);b=fmaxf(b,P[3*i+k]);}g0[k]=a-6;gd[k]=(int)((b-a+12)/CELL)+1;if(gd[k]>140)gd[k]=140;}
  long nc=(long)gd[0]*gd[1]*gd[2];cs=calloc(nc,4);cl_=malloc(nc*MAXL*4);
  #pragma omp parallel for schedule(dynamic,64)
  for(long c=0;c<nc;c++){float x=g0[0]+(c%gd[0]+.5f)*CELL,y=g0[1]+((c/gd[0])%gd[1]+.5f)*CELL,z=g0[2]+(c/gd[0]/gd[1]+.5f)*CELL;float bw[MAXL];int k=0;
    for(int l=0;l<nl;l++){const float*L=Lp+8*l;float dx=L[0]-x,dy=L[1]-y,dz=L[2]-z,d=sqrtf(dx*dx+dy*dy+dz*dz)-1.7f;d=fmaxf(d,.3f);float w=(L[4]+L[5]+L[6])/(d*d);if(w<.003f)continue;int j=k<MAXL?k++:MAXL-1;if(j==MAXL-1&&k==MAXL&&bw[j]>=w&&cs[c]==MAXL)continue;while(j>0&&bw[j-1]<w){bw[j]=bw[j-1];cl_[c*MAXL+j]=cl_[c*MAXL+j-1];j--;}bw[j]=w;cl_[c*MAXL+j]=l;cs[c]=k;}}}
static inline long cell(v3 p){int a=(int)((p.x-g0[0])/CELL),b=(int)((p.y-g0[1])/CELL),c=(int)((p.z-g0[2])/CELL);a=a<0?0:a>=gd[0]?gd[0]-1:a;b=b<0?0:b>=gd[1]?gd[1]-1:b;c=c<0?0:c>=gd[2]?gd[2]-1:c;return (long)(c*gd[1]+b)*gd[0]+a;}
static inline float rnd(uint32_t*s){*s^=*s<<13;*s^=*s>>17;*s^=*s<<5;return (*s>>8)*(1.f/16777216.f);}
static inline v3 onl(const float*L,uint32_t*s){float z=2*rnd(s)-1,a=6.2831853f*rnd(s),r=sqrtf(1-z*z);return V(L[0]+L[3]*r*cosf(a),L[1]+L[3]*z,L[2]+L[3]*r*sinf(a));}
static inline void nee(v3 p,v3 n,uint32_t*s,float*A,float*F){long c=cell(p);int k=cs[c];if(!k)return;float w[MAXL],W=0;for(int i=0;i<k;i++){const float*L=Lp+8*cl_[c*MAXL+i];v3 d=sub(V(L[0],L[1],L[2]),p);float d2=dot(d,d),co=dot(n,d);if(co<=0){w[i]=0;continue;}w[i]=(L[4]+L[5]+L[6])*co/(d2*sqrtf(d2)+1e-4f);W+=w[i];}
  if(W<=1e-7f)return;float r=rnd(s)*W;int i=0;while(i<k-1&&r>=w[i]){r-=w[i];i++;}if(w[i]<=0)return;const float*L=Lp+8*cl_[c*MAXL+i];v3 q=onl(L,s),d=sub(q,p);float d2=dot(d,d),dl=sqrtf(d2);d=mul(d,1/dl);float co=dot(n,d);if(co<=0)return;Hit h;if(trace(add(p,mul(n,.004f)),d,dl-.02f-L[3],1,&h))return;float e=co/fmaxf(d2,.01f)*W/w[i];float*O=L[7]>.5f?F:A;O[0]+=L[4]*e;O[1]+=L[5]*e;O[2]+=L[6]*e;}
int setup(const float*P,int nv,const int*F,int nf,const float*uv,const int*mi,const int*mm,const float*mt,const float*me,const float*lp,int nL,const float*sk){
  UV=uv;FI=F;MI=mi;Mm=mm;Mt=mt;Me=me;Lp=lp;nl=nL;memcpy(sky,sk,12);order=malloc(nf*4);cen=malloc(nf*12);blo=malloc(nf*12);bhi=malloc(nf*12);nt=0;
  for(int i=0;i<nf;i++){if(mm[mi[i]]==2)continue;order[nt++]=i;for(int k=0;k<3;k++){float a=P[3*F[3*i]+k],b=P[3*F[3*i+1]+k],c=P[3*F[3*i+2]+k];blo[3*i+k]=fminf(a,fminf(b,c));bhi[3*i+k]=fmaxf(a,fmaxf(b,c));cen[3*i+k]=.5f*(blo[3*i+k]+bhi[3*i+k]);}}
  N_=malloc(sizeof(Node)*(2*(size_t)nt+2));nn=1;
  #pragma omp parallel
  #pragma omp single
  build(0,0,nt,0);
  T_=malloc(sizeof(Tri)*nt);for(int i=0;i<nt;i++){int t=order[i];v3 a=AT(P,F[3*t]);T_[i].p=a;T_[i].e1=sub(AT(P,F[3*t+1]),a);T_[i].e2=sub(AT(P,F[3*t+2]),a);T_[i].id=t;}
  free(order);free(cen);free(blo);free(bhi);grid(P,nv);return nn;}
static void gather(v3 p,v3 n,int sh,int si,uint32_t s0,float*A,float*F,float*bad){
  uint32_t s=s0*2654435761u+12345u;if(!s)s=1;for(int i=0;i<3;i++)rnd(&s);
  v3 o=add(p,mul(n,.012f));long c=cell(p);
  for(int i=0;i<cs[c];i++){const float*L=Lp+8*cl_[c*MAXL+i];v3 d0=sub(V(L[0],L[1],L[2]),p);float dd=dot(d0,d0),up=(L[4]+L[5]+L[6])*(dot(n,d0)+L[3])/(dd*sqrtf(dd)+1e-4f);if(up<.0015f)continue;int k=up>.05f?sh:(sh+3)/4;float acc=0;
    for(int j=0;j<k;j++){v3 q=onl(L,&s),d=sub(q,o);float d2=dot(d,d),dl=sqrtf(d2);d=mul(d,1/dl);float co=dot(n,d);if(co<=0)continue;Hit h;if(trace(o,d,dl-.02f-L[3],1,&h))continue;acc+=co/fmaxf(d2,.004f);}
    acc/=k;float*O=L[7]>.5f?F:A;O[0]+=L[4]*acc;O[1]+=L[5]*acc;O[2]+=L[6]*acc;}
  v3 t=norm(fabsf(n.y)<.9f?cross(n,V(0,1,0)):cross(n,V(1,0,0))),b=cross(n,t);float r0=rnd(&s),r1=rnd(&s);int nb=0;float iA[3]={0},iF[3]={0};
  for(int i=0;i<si;i++){float a=(i+.5f)*.754877666f+r0,q=(i+.5f)/si+r1;a-=floorf(a);q-=floorf(q);float r=sqrtf(q),ph=6.2831853f*a;v3 d=add(add(mul(t,r*cosf(ph)),mul(b,r*sinf(ph))),mul(n,sqrtf(1-q)));v3 x=o;float th[3]={1,1,1};
    for(int bn=0;bn<2;bn++){Hit h;if(!trace(x,d,200,0,&h)){for(int k=0;k<3;k++)iA[k]+=th[k]*sky[k];break;}
      const Tri*T=0;const int*f=FI+3*h.tri;int m=MI[h.tri];float w=1-h.u-h.v,uu=w*UV[2*f[0]]+h.u*UV[2*f[1]]+h.v*UV[2*f[2]],vv=w*UV[2*f[0]+1]+h.u*UV[2*f[1]+1]+h.v*UV[2*f[2]+1],c4[4];texat(m,uu,vv,c4);
      if(Me[m]<-.5f){for(int k=0;k<3;k++)iA[k]+=th[k]*sky[k];break;}
      extern float*GN;v3 gn=AT(GN,h.tri);int back=dot(gn,d)>0;if(back){if(bn==0&&h.t<.5f&&Mm[m]==0)nb++;gn=mul(gn,-1);}
      if(Me[m]>0)for(int k=0;k<3;k++)iA[k]+=th[k]*c4[k]*Me[m];
      x=add(add(x,mul(d,h.t)),mul(gn,.004f));float a3[3]={0},f3[3]={0};nee(x,gn,&s,a3,f3);for(int k=0;k<3;k++){th[k]*=c4[k];iA[k]+=th[k]*a3[k];iF[k]+=th[k]*f3[k];}
      if(bn==1)break;float q2=rnd(&s),a2=6.2831853f*rnd(&s),r2=sqrtf(q2);v3 t2=norm(fabsf(gn.y)<.9f?cross(gn,V(0,1,0)):cross(gn,V(1,0,0))),b2=cross(gn,t2);d=add(add(mul(t2,r2*cosf(a2)),mul(b2,r2*sinf(a2))),mul(gn,sqrtf(1-q2)));}}
  for(int k=0;k<3;k++){A[k]+=iA[k]/si;F[k]+=iF[k]/si;}*bad=(float)nb/si;}
float*GN;
void normals(const float*P,const int*F,int nf){GN=malloc(nf*12);for(int i=0;i<nf;i++){v3 a=AT(P,F[3*i]);v3 n=norm(cross(sub(AT(P,F[3*i+1]),a),sub(AT(P,F[3*i+2]),a)));GN[3*i]=n.x;GN[3*i+1]=n.y;GN[3*i+2]=n.z;}}
void run(const float*P,const float*Nn,const uint8_t*two,int n,int sh,int si,float*A,float*F,float*bad){
  #pragma omp parallel for schedule(dynamic,256)
  for(int i=0;i<n;i++){v3 nn_=AT(Nn,i);if(dot(nn_,nn_)<.1f){bad[i]=1;continue;}float a[3]={0},f[3]={0};gather(AT(P,i),nn_,sh,si,i+1,a,f,bad+i);
    if(two&&two[i]){float a2[3]={0},f2[3]={0},b;gather(AT(P,i),mul(nn_,-1),sh,si,i+77777,a2,f2,&b);for(int k=0;k<3;k++){a[k]=.62f*(a[k]+a2[k]);f[k]=.62f*(f[k]+f2[k]);}bad[i]=0;}
    for(int k=0;k<3;k++){A[3*i+k]=a[k];F[3*i+k]=f[k];}}}
void raster(const float*P,const float*Nn,const float*uv2,const int*F,int nf,int W,int H,float*OP,float*ON){ // texel -> position, normal
  float*best=malloc((size_t)W*H*4);for(long i=0;i<(long)W*H;i++)best[i]=-1e9f;
  for(int i=0;i<nf;i++){const int*f=F+3*i;float x0=uv2[2*f[0]]*W,y0=uv2[2*f[0]+1]*H,x1=uv2[2*f[1]]*W,y1=uv2[2*f[1]+1]*H,x2=uv2[2*f[2]]*W,y2=uv2[2*f[2]+1]*H;float ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(ar)<1e-9f)continue;
    int a=(int)floorf(fminf(x0,fminf(x1,x2))-1.2f),b=(int)ceilf(fmaxf(x0,fmaxf(x1,x2))+1.2f),c=(int)floorf(fminf(y0,fminf(y1,y2))-1.2f),d=(int)ceilf(fmaxf(y0,fmaxf(y1,y2))+1.2f);if(a<0)a=0;if(c<0)c=0;if(b>W-1)b=W-1;if(d>H-1)d=H-1;
    float l0=sqrtf((x2-x1)*(x2-x1)+(y2-y1)*(y2-y1)),l1=sqrtf((x2-x0)*(x2-x0)+(y2-y0)*(y2-y0)),l2=sqrtf((x1-x0)*(x1-x0)+(y1-y0)*(y1-y0)),aa=fabsf(ar);
    for(int y=c;y<=d;y++)for(int x=a;x<=b;x++){float px=x+.5f,py=y+.5f;float w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/ar,w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/ar,w0=1-w1-w2;float e=fminf(w0*aa/(l0+1e-9f),fminf(w1*aa/(l1+1e-9f),w2*aa/(l2+1e-9f)));if(e<-1.01f)continue;e=fminf(e,0);long q=(long)y*W+x;if(e<=best[q])continue;best[q]=e;
      w0=fmaxf(w0,0);w1=fmaxf(w1,0);w2=fmaxf(w2,0);float s=1/(w0+w1+w2);w0*=s;w1*=s;w2*=s;for(int k=0;k<3;k++){OP[3*q+k]=w0*P[3*f[0]+k]+w1*P[3*f[1]+k]+w2*P[3*f[2]+k];ON[3*q+k]=w0*Nn[3*f[0]+k]+w1*Nn[3*f[1]+k]+w2*Nn[3*f[2]+k];}
      v3 m=norm(AT(ON,q));ON[3*q]=m.x;ON[3*q+1]=m.y;ON[3*q+2]=m.z;}}free(best);}
