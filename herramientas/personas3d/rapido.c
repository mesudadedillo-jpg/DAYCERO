/* ciclos pesados: ruido por punto, relleno de triángulos y caminos de tela. gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
static inline float h3(int i,int j,int k,uint32_t s){uint32_t n=(uint32_t)i*374761393u+(uint32_t)j*668265263u+(uint32_t)k*2147483647u+s*1274126177u;n=(n^(n>>13))*1274126177u;n^=n>>16;return (n&0xffffffu)*(1.0f/16777215.0f);}
static inline float vn(float x,float y,float z,uint32_t s){float fx=floorf(x),fy=floorf(y),fz=floorf(z);int i=(int)fx,j=(int)fy,k=(int)fz;x-=fx;y-=fy;z-=fz;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
 float a=h3(i,j,k,s),b=h3(i+1,j,k,s),c=h3(i,j+1,k,s),d=h3(i+1,j+1,k,s),e=h3(i,j,k+1,s),f=h3(i+1,j,k+1,s),g=h3(i,j+1,k+1,s),h=h3(i+1,j+1,k+1,s);
 float p=a+(b-a)*x,q=c+(d-c)*x,r=e+(f-e)*x,t=g+(h-g)*x;p+=(q-p)*y;r+=(t-r)*y;return p+(r-p)*z;}
void fbm(const float*P,long n,float tx,float ty,float tz,int oct,uint32_t s,float g,float*o){
#pragma omp parallel for schedule(static)
 for(long i=0;i<n;i++){float r=0,a=1,t=0,f=1,x=P[3*i]/tx,y=P[3*i+1]/ty,z=P[3*i+2]/tz;for(int k=0;k<oct;k++){r+=a*vn(x*f+17.3f*k,y*f+9.1f*k,z*f+4.7f*k,s+7u*k);t+=a;a*=g;f*=2;}o[i]=r/t;}}
/* celdas: distancia a la semilla más cercana y a la segunda (poros, cuarteaduras, venas) */
void celdas(const float*P,long n,float t,uint32_t s,float*o1,float*o2){
#pragma omp parallel for schedule(static)
 for(long i=0;i<n;i++){float x=P[3*i]/t,y=P[3*i+1]/t,z=P[3*i+2]/t;int a=(int)floorf(x),b=(int)floorf(y),c=(int)floorf(z);float d1=9,d2=9;for(int u=-1;u<2;u++)for(int v=-1;v<2;v++)for(int w=-1;w<2;w++){float px=a+u+h3(a+u,b+v,c+w,s)-x,py=b+v+h3(a+u,b+v,c+w,s+11)-y,pz=c+w+h3(a+u,b+v,c+w,s+23)-z;float d=px*px+py*py+pz*pz;if(d<d1){d2=d1;d1=d;}else if(d<d2)d2=d;}o1[i]=sqrtf(d1);o2[i]=sqrtf(d2);}}
void rasteriza(const double*A,long nt,int W,int H,double hol,int32_t*idx,float*wa,float*wb,float*mej){
 for(long i=0;i<nt;i++){const double*q=A+6*i;double ax=q[0],ay=q[1],bx=q[2],by=q[3],cx=q[4],cy=q[5];double den=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);if(fabs(den)<1e-9)continue;
  int x0=(int)floor(fmin(ax,fmin(bx,cx))-hol),x1=(int)ceil(fmax(ax,fmax(bx,cx))+hol),y0=(int)floor(fmin(ay,fmin(by,cy))-hol),y1=(int)ceil(fmax(ay,fmax(by,cy))+hol);if(x0<0)x0=0;if(y0<0)y0=0;if(x1>W-1)x1=W-1;if(y1>H-1)y1=H-1;
  double e=hol/fmax(sqrt(fabs(den)),.5);
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){double w1=((x-ax)*(cy-ay)-(y-ay)*(cx-ax))/den,w2=((bx-ax)*(y-ay)-(by-ay)*(x-ax))/den,mn=fmin(1-w1-w2,fmin(w1,w2));if(mn<=-e)continue;double m0=mn<0?mn:0;long k=(long)y*W+x;if(m0>mej[k]){mej[k]=m0;idx[k]=i;wa[k]=w1;wb[k]=w2;}}}}
