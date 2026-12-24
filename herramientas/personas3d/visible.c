// qué triángulos se alcanzan a ver desde afuera: proyección paralela con profundidad desde muchas direcciones
#include <stdlib.h>
#include <math.h>
#include <string.h>
void visibles(const float *V, int nv, const int *F, int nf, const float *D, int nd, int R, unsigned char *ve){
  float *P = malloc(sizeof(float)*3*nv), *Z = malloc(sizeof(float)*R*R); int *I = malloc(sizeof(int)*R*R);
  for(int d = 0; d < nd; d++){
    const float *w = D + 3*d; float a[3] = {fabsf(w[2]) < .9f ? 0.f : 1.f, 0.f, fabsf(w[2]) < .9f ? 1.f : 0.f}; float u[3] = {a[1]*w[2] - a[2]*w[1], a[2]*w[0] - a[0]*w[2], a[0]*w[1] - a[1]*w[0]}; float n = sqrtf(u[0]*u[0] + u[1]*u[1] + u[2]*u[2]); for(int k = 0; k < 3; k++) u[k] /= n; float v[3] = {w[1]*u[2] - w[2]*u[1], w[2]*u[0] - w[0]*u[2], w[0]*u[1] - w[1]*u[0]};
    float x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for(int i = 0; i < nv; i++){ const float *p = V + 3*i; float x = p[0]*u[0] + p[1]*u[1] + p[2]*u[2], y = p[0]*v[0] + p[1]*v[1] + p[2]*v[2]; P[3*i] = x; P[3*i + 1] = y; P[3*i + 2] = p[0]*w[0] + p[1]*w[1] + p[2]*w[2]; if(x < x0) x0 = x; if(x > x1) x1 = x; if(y < y0) y0 = y; if(y > y1) y1 = y; }
    float s = (R - 3)/fmaxf(x1 - x0, y1 - y0); for(int i = 0; i < R*R; i++){ Z[i] = -1e9; I[i] = -1; }
    for(int i = 0; i < nv; i++){ P[3*i] = (P[3*i] - x0)*s + 1; P[3*i + 1] = (P[3*i + 1] - y0)*s + 1; }
    for(int f = 0; f < nf; f++){
      const float *A = P + 3*F[3*f], *B = P + 3*F[3*f + 1], *C = P + 3*F[3*f + 2]; float ar = (B[0] - A[0])*(C[1] - A[1]) - (B[1] - A[1])*(C[0] - A[0]); if(fabsf(ar) < 1e-9f) continue;
      int xa = (int)floorf(fminf(A[0], fminf(B[0], C[0]))), xb = (int)ceilf(fmaxf(A[0], fmaxf(B[0], C[0]))), ya = (int)floorf(fminf(A[1], fminf(B[1], C[1]))), yb = (int)ceilf(fmaxf(A[1], fmaxf(B[1], C[1]))); if(xa < 0) xa = 0; if(ya < 0) ya = 0; if(xb > R - 1) xb = R - 1; if(yb > R - 1) yb = R - 1;
      for(int y = ya; y <= yb; y++) for(int x = xa; x <= xb; x++){ float b = ((x - A[0])*(C[1] - A[1]) - (y - A[1])*(C[0] - A[0]))/ar, c = ((B[0] - A[0])*(y - A[1]) - (B[1] - A[1])*(x - A[0]))/ar, q = 1 - b - c; if(b < 0 || c < 0 || q < 0) continue; float z = q*A[2] + b*B[2] + c*C[2]; int k = y*R + x; if(z > Z[k]){ Z[k] = z; I[k] = f; } }
    }
    for(int k = 0; k < R*R; k++) if(I[k] >= 0) ve[I[k]] = 1;
  }
  free(P); free(Z); free(I);
}
