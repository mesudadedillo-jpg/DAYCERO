// Hebras de cabello: cada hebra es una polilínea con radio, profundidad y tono. Gana la de más arriba en cada punto.
#include <math.h>
#include <string.h>
void hebras(const float *X, const float *R, const float *Z, const float *T, int ns, int np, int W, int H, float *L, float *NX, float *D){
  for(int s=0;s<ns;s++) for(int i=0;i<np-1;i++){
    const float *a=X+(s*np+i)*2,*b=a+2; float ra=R[s*np+i],rb=R[s*np+i+1]; if(ra<=0&&rb<=0) continue;
    float za=Z[s*np+i],zb=Z[s*np+i+1],ta=T[s*np+i],tb=T[s*np+i+1],dx=b[0]-a[0],dy=b[1]-a[1],l2=dx*dx+dy*dy; if(l2<1e-6f) continue; float il=1.f/sqrtf(l2),rm=(ra>rb?ra:rb)+1.f;
    int x0=(int)floorf(fminf(a[0],b[0])-rm),x1=(int)ceilf(fmaxf(a[0],b[0])+rm),y0=(int)floorf(fminf(a[1],b[1])-.5f),y1=(int)ceilf(fmaxf(a[1],b[1])+.5f);
    if(x0<0)x0=0; if(y0<0)y0=0; if(x1>=W)x1=W-1; if(y1>=H)y1=H-1;
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){
      float px=x-a[0],py=y-a[1],t=(px*dx+py*dy)/l2; if(t<-.02f||t>1.02f) continue; float r=ra+(rb-ra)*t; if(r<=.05f) continue; float u=(px*dy-py*dx)*il/r; if(u<-1||u>1) continue;
      float c=sqrtf(1-u*u),z=za+(zb-za)*t+.06f*c; int k=y*W+x; if(z<=D[k]) continue; D[k]=z; L[k]=(ta+(tb-ta)*t)*(.62f+.38f*c); NX[k]=u; } } }
