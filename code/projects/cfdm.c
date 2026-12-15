// 2D Boussinesq flow on a staggered (MAC) grid: semi-Lagrangian advection, exact projection by
// preconditioned conjugate gradient on fluid cells. Solid cells block flow (zero normal velocity).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define NX 240
#define NY 120
#define C(i,j) ((i)+NX*(j))
#define U(i,j) ((i)+(NX+1)*(j))      // u on vertical faces, i=0..NX
#define V(i,j) ((i)+NX*(j))          // v on horizontal faces, j=0..NY
static float u[(NX+1)*NY], v[NX*(NY+1)], un[(NX+1)*NY], vn[NX*(NY+1)];
static float T[NX*NY], Tn[NX*NY], p[NX*NY], rhs[NX*NY], r[NX*NY], z[NX*NY], s[NX*NY], As[NX*NY], diag[NX*NY];
static unsigned char solid[NX*NY];
static float dx = 0.02f, dt = 0.02f, g = 9.81f, beta = 1.0f/273.0f, Tref = 20.0f, kap = 2e-5f, nu = 2e-5f;
static int fl(int i,int j){ return i>=0 && j>=0 && i<NX && j<NY && !solid[C(i,j)]; }
static int uopen(int i,int j){ return fl(i-1,j) && fl(i,j); }   // face between cell i-1 and i
static int vopen(int i,int j){ return fl(i,j-1) && fl(i,j); }
static float sampT(float x, float y){       // x,y in cell units, centres at i+0.5
  x -= 0.5f; y -= 0.5f;
  if (x<0) x=0; if (y<0) y=0; if (x>NX-1.001f) x=NX-1.001f; if (y>NY-1.001f) y=NY-1.001f;
  int i=(int)x, j=(int)y; float a=x-i, b=y-j;
  float w[4]={(1-a)*(1-b), a*(1-b), (1-a)*b, a*b}; int ii[4]={i,i+1,i,i+1}, jj[4]={j,j,j+1,j+1};
  float sum=0, ws=0;
  for (int q=0;q<4;q++) if (!solid[C(ii[q],jj[q])]){ sum += w[q]*T[C(ii[q],jj[q])]; ws += w[q]; }
  return ws>1e-6f ? sum/ws : T[C(i,j)];
}
static float sampU(float *f, float x, float y){  // u stored at (i, j+0.5)
  y -= 0.5f; if (x<0) x=0; if (x>NX-0.001f) x=NX-0.001f; if (y<0) y=0; if (y>NY-1.001f) y=NY-1.001f;
  int i=(int)x, j=(int)y; float a=x-i, b=y-j;
  return (1-a)*(1-b)*f[U(i,j)] + a*(1-b)*f[U(i+1,j)] + (1-a)*b*f[U(i,j+1)] + a*b*f[U(i+1,j+1)];
}
static float sampV(float *f, float x, float y){  // v stored at (i+0.5, j)
  x -= 0.5f; if (x<0) x=0; if (x>NX-1.001f) x=NX-1.001f; if (y<0) y=0; if (y>NY-0.001f) y=NY-0.001f;
  int i=(int)x, j=(int)y; float a=x-i, b=y-j;
  return (1-a)*(1-b)*f[V(i,j)] + a*(1-b)*f[V(i+1,j)] + (1-a)*b*f[V(i,j+1)] + a*b*f[V(i+1,j+1)];
}
static float velU(float x,float y){ return sampU(u,x,y); }
static float velV(float x,float y){ return sampV(v,x,y); }
static void Aop(float *in, float *out){
  for (int j=0;j<NY;j++) for (int i=0;i<NX;i++){ int k=C(i,j); if (solid[k]){ out[k]=0; continue; }
    float d=0, sum=0;
    if (fl(i+1,j)){ d++; sum += in[C(i+1,j)]; } if (fl(i-1,j)){ d++; sum += in[C(i-1,j)]; }
    if (fl(i,j+1)){ d++; sum += in[C(i,j+1)]; } if (fl(i,j-1)){ d++; sum += in[C(i,j-1)]; }
    out[k] = d*in[k] - sum; }
}
static void project(int iters){
  double mean=0; int nf=0;
  for (int j=0;j<NY;j++) for (int i=0;i<NX;i++){ int k=C(i,j); if (solid[k]){ rhs[k]=0; continue; }
    rhs[k] = -((u[U(i+1,j)]-u[U(i,j)]) + (v[V(i,j+1)]-v[V(i,j)])); mean += rhs[k]; nf++; }
  mean /= nf; for (int k=0;k<NX*NY;k++) if (!solid[k]) rhs[k] -= mean;     // closed domain: remove null space
  // PCG (Jacobi preconditioner), warm start from previous p
  Aop(p, As); double rz=0, rr0=0;
  for (int k=0;k<NX*NY;k++){ if (solid[k]){ r[k]=z[k]=s[k]=0; continue; } r[k]=rhs[k]-As[k]; z[k]=diag[k]>0? r[k]/diag[k]:0; s[k]=z[k]; rz+=r[k]*z[k]; rr0+=rhs[k]*rhs[k]; }
  for (int it=0; it<iters; it++){
    Aop(s, As); double sAs=0; for (int k=0;k<NX*NY;k++) sAs += s[k]*As[k];
    if (sAs<=0) break; double al = rz/sAs, rr=0;
    for (int k=0;k<NX*NY;k++){ p[k]+=al*s[k]; r[k]-=al*As[k]; rr+=r[k]*r[k]; }
    if (rr < 1e-10*rr0 + 1e-14) break;
    double rzn=0; for (int k=0;k<NX*NY;k++){ z[k]=diag[k]>0? r[k]/diag[k]:0; rzn+=r[k]*z[k]; }
    double be=rzn/rz; rz=rzn; for (int k=0;k<NX*NY;k++) s[k]=z[k]+be*s[k];
  }
  for (int j=0;j<NY;j++) for (int i=0;i<=NX;i++){ if (uopen(i,j)) u[U(i,j)] -= (p[C(i,j)]-p[C(i-1,j)]); else u[U(i,j)]=0; }
  for (int j=0;j<=NY;j++) for (int i=0;i<NX;i++){ if (vopen(i,j)) v[V(i,j)] -= (p[C(i,j)]-p[C(i,j-1)]); else v[V(i,j)]=0; }
}
int main(int argc, char **argv){
  int mode = atoi(argv[1]); const char *out = argv[2]; float secs = atof(argv[3]);
  // velocities are stored in cells per step-length units: physical m/s = vel*dx/dt
  for (int k=0;k<NX*NY;k++) T[k]=20.0f;
  for (int j=0;j<NY;j++) for (int i=0;i<NX;i++){
    float x=(i+0.5f)*dx, y=(j+0.5f)*dx; int k=C(i,j);
    if (mode==0){            // upright freezer, door open, opening faces right
      if ((x>1.0f&&x<1.08f&&y<1.9f) || (y>1.82f&&y<1.9f&&x>1.0f&&x<1.9f) || (y<0.1f&&x>1.0f&&x<1.9f)) solid[k]=1;
      if (x>1.08f&&x<1.9f&&y>0.1f&&y<1.82f) T[k]=-18.0f;
      for (int q=0;q<3;q++){ float sy=0.5f+q*0.42f; if (x>1.08f&&x<1.7f&&y>sy&&y<sy+0.04f) solid[k]=1; }
    } else {                 // chest freezer, lid open, opening faces up
      if ((x>1.0f&&x<1.08f&&y<0.9f) || (x>2.32f&&x<2.4f&&y<0.9f) || (y<0.1f&&x>1.0f&&x<2.4f)) solid[k]=1;
      if (x>1.08f&&x<2.32f&&y>0.1f&&y<0.9f) T[k]=-18.0f;
    }
  }
  for (int j=0;j<NY;j++) for (int i=0;i<NX;i++){ int k=C(i,j); diag[k]=(float)(fl(i+1,j)+fl(i-1,j)+fl(i,j+1)+fl(i,j-1)); }
  const float bf = g*beta*dt*dt/dx;   // buoyancy increment in grid units per step per kelvin
  FILE *fo = fopen(out,"wb");
  int steps=(int)(secs/dt), every=(int)(1.0f/30/dt+0.5f); if (every<1) every=1;
  for (int n=0;n<steps;n++){
    // buoyancy on v faces
    for (int j=1;j<NY;j++) for (int i=0;i<NX;i++) if (vopen(i,j)) v[V(i,j)] += bf*(0.5f*(T[C(i,j)]+T[C(i,j-1)]) - Tref);
    project(300);
    // advect (semi-Lagrangian, RK2 backtrace)
    for (int j=0;j<NY;j++) for (int i=0;i<=NX;i++){ if (!uopen(i,j)){ un[U(i,j)]=0; continue; }
      float x=i, y=j+0.5f, ax=velU(x,y), ay=velV(x,y); float mx=x-0.5f*ax, my=y-0.5f*ay;
      un[U(i,j)] = sampU(u, x-velU(mx,my), y-velV(mx,my)); }
    for (int j=0;j<=NY;j++) for (int i=0;i<NX;i++){ if (!vopen(i,j)){ vn[V(i,j)]=0; continue; }
      float x=i+0.5f, y=j, ax=velU(x,y), ay=velV(x,y); float mx=x-0.5f*ax, my=y-0.5f*ay;
      vn[V(i,j)] = sampV(v, x-velU(mx,my), y-velV(mx,my)); }
    for (int j=0;j<NY;j++) for (int i=0;i<NX;i++){ int k=C(i,j); if (solid[k]){ Tn[k]=T[k]; continue; }
      float x=i+0.5f, y=j+0.5f, ax=velU(x,y), ay=velV(x,y); float mx=x-0.5f*ax, my=y-0.5f*ay;
      Tn[k] = sampT(x-velU(mx,my), y-velV(mx,my)); }
    memcpy(u,un,sizeof u); memcpy(v,vn,sizeof v); memcpy(T,Tn,sizeof T);
    // light diffusion of T (insulated walls)
    float ck = kap*dt/(dx*dx);
    if (ck>0){ memcpy(Tn,T,sizeof T);
      for (int j=0;j<NY;j++) for (int i=0;i<NX;i++){ int k=C(i,j); if (solid[k]) continue; float sm=0; int c=0;
        int di[4]={1,-1,0,0}, dj[4]={0,0,1,-1};
        for (int q=0;q<4;q++) if (fl(i+di[q],j+dj[q])){ sm+=Tn[C(i+di[q],j+dj[q])]; c++; }
        T[k] = Tn[k] + ck*(sm - c*Tn[k]); } }
    project(300);
    if (n % every == 0){
      for (int k=0;k<NX*NY;k++){ fputc(solid[k]?255:(unsigned char)fminf(254,fmaxf(0,(T[k]+20.0f)*4.0f)), fo); }
      for (int j=0;j<NY;j++) for (int i=0;i<NX;i++){ float uu=0.5f*(u[U(i,j)]+u[U(i+1,j)])*dx/dt; signed char a=(signed char)fmaxf(-127,fminf(127,uu*200)); fputc((unsigned char)a,fo); }
      for (int j=0;j<NY;j++) for (int i=0;i<NX;i++){ float vv=0.5f*(v[V(i,j)]+v[V(i,j+1)])*dx/dt; signed char a=(signed char)fmaxf(-127,fminf(127,vv*200)); fputc((unsigned char)a,fo); }
    }
    if (n % (int)(2.5f/dt) == 0){
      double sm=0; int c=0, cold=0, ctot=0;
      for (int j=0;j<NY;j++) for (int i=0;i<NX;i++){ float x=(i+.5f)*dx,y=(j+.5f)*dx; int k=C(i,j);
        int in = mode==0 ? (x>1.08f&&x<1.9f&&y>0.1f&&y<1.82f) : (x>1.08f&&x<2.32f&&y>0.1f&&y<0.9f);
        if (in&&!solid[k]){ sm+=T[k]; c++; } }
      fprintf(stderr,"t=%5.1fs inside=%6.2f C\n", n*dt, sm/c);
    }
  }
  fclose(fo); return 0;
}
