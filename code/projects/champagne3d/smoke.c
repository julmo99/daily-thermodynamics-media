// 2D compressible-looking CO2 jet: incompressible MAC-free smoke with vorticity confinement, sprayed from a nozzle.
// Output: grayscale density frames (uint8) W x H, one per output step. Usage: ./smoke out.bin frames speed spread seed
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 384
#define H 640
#define N (W*H)
#define I(x,y) ((x)+W*(y))
static float u[N],v[N],u0[N],v0[N],d[N],d0[N],p[N],dv[N],w[N];
static inline float cl(float a,float b,float c){return a<b?b:a>c?c:a;}
static float smp(const float*f,float x,float y){x=cl(x,0,W-1.001f);y=cl(y,0,H-1.001f);int i=(int)x,j=(int)y;float a=x-i,b=y-j;
  return (1-b)*((1-a)*f[I(i,j)]+a*f[I(i+1,j)])+b*((1-a)*f[I(i,j+1)]+a*f[I(i+1,j+1)]);}
static unsigned sd=1; static float rn(void){sd=sd*1664525u+1013904223u;return (sd>>8)/16777216.0f;}
int main(int c,char**a){int F=atoi(a[2]);float sp=atof(a[3]),spr=atof(a[4]);sd=atoi(a[5]);float stop=c>6?atof(a[6]):1e9;
  FILE*f=fopen(a[1],"wb");int cx=W/2;float dt=0.5f;int sub=4;float ph=0;
  for(int n=0;n<F;n++){for(int s=0;s<sub;s++){float t=n+s/(float)sub;float g=t<stop?1:expf(-(t-stop)/14.0f);ph+=0.35f;
    for(int y=0;y<9;y++)for(int x=cx-16;x<=cx+16;x++){float r=(x-cx)/16.0f;float pr=(1-r*r);if(pr<0)continue;
      float jit=0.85f+0.3f*rn();u[I(x,y)]=sp*g*spr*(r+0.25f*sinf(ph*0.7f)+0.2f*(rn()-.5f));v[I(x,y)]=sp*g*jit*(0.6f+0.4f*pr);d[I(x,y)]=fmaxf(d[I(x,y)],g*(0.75f+0.25f*rn()));}
    // vorticity confinement
    for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++)w[I(x,y)]=0.5f*(v[I(x+1,y)]-v[I(x-1,y)]-u[I(x,y+1)]+u[I(x,y-1)]);
    for(int y=2;y<H-2;y++)for(int x=2;x<W-2;x++){float gx=0.5f*(fabsf(w[I(x+1,y)])-fabsf(w[I(x-1,y)])),gy=0.5f*(fabsf(w[I(x,y+1)])-fabsf(w[I(x,y-1)]));
      float l=sqrtf(gx*gx+gy*gy)+1e-5f;gx/=l;gy/=l;float q=w[I(x,y)];u0[I(x,y)]=gy*q;v0[I(x,y)]=-gx*q;}
    for(int k=0;k<N;k++){u[k]+=0.13f*dt*u0[k];v[k]+=0.13f*dt*v0[k]+0.012f*dt*d[k];p[k]*=0.98f;}
    // projection (red-black SOR)
    for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++)dv[I(x,y)]=0.5f*(u[I(x+1,y)]-u[I(x-1,y)]+v[I(x,y+1)]-v[I(x,y-1)]);
    for(int it=0;it<36;it++)for(int rb=0;rb<2;rb++)for(int y=1;y<H-1;y++)for(int x=1+((y+rb)&1);x<W-1;x+=2){int k=I(x,y);
      p[k]+=1.6f*((p[k-1]+p[k+1]+p[k-W]+p[k+W]-dv[k])*0.25f-p[k]);}
    for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){u[I(x,y)]-=0.5f*(p[I(x+1,y)]-p[I(x-1,y)]);v[I(x,y)]-=0.5f*(p[I(x,y+1)]-p[I(x,y-1)]);}
    for(int k=0;k<N;k++){u[k]=cl(u[k],-9,9);v[k]=cl(v[k],-6,11);}memcpy(u0,u,sizeof u);memcpy(v0,v,sizeof v);memcpy(d0,d,sizeof d);
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=I(x,y);float mx=x-0.5f*dt*u0[k],my=y-0.5f*dt*v0[k];float X=x-dt*smp(u0,mx,my),Y=y-dt*smp(v0,mx,my);
      u[k]=0.9985f*smp(u0,X,Y);v[k]=0.9985f*smp(v0,X,Y);d[k]=0.9955f*smp(d0,X,Y);}
    for(int x=0;x<W;x++){d[I(x,H-1)]=0;}for(int y=0;y<H;y++){d[I(0,y)]=d[I(W-1,y)]=0;for(int q=0;q<14;q++){float m=q/14.0f;u[I(q,y)]*=m;u[I(W-1-q,y)]*=m;v[I(q,y)]*=m;v[I(W-1-q,y)]*=m;}}for(int x=0;x<W;x++)for(int q=0;q<20;q++){v[I(x,H-1-q)]*=0.6f+0.02f*q;d[I(x,H-1-q)]*=0.9f+0.005f*q;}
  } for(int y=H-1;y>=0;y--)for(int x=0;x<W;x++)fputc((int)(255*cl(d[I(x,y)],0,1)),f);}
  fclose(f);return 0;}
