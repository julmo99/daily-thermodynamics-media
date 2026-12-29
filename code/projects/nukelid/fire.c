// 2D smoke+temperature solver. gcc -O3 -march=native -ffast-math -DW=384 -DH=640 fire.c -lm
// usage: ./fire out.bin frames mode speed spread seed halfwidth tau Tdecay   mode 0: jet up, 1: ground burst left/right (out channels: smoke, heat)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#ifndef W
#define W 384
#define H 640
#endif
#define N (W*H)
#define I(x,y) ((x)+W*(y))
static float u[N],v[N],u0[N],v0[N],d[N],d0[N],T[N],T0[N],p[N],dv[N],w[N];
static inline float cl(float a,float b,float c){return a<b?b:a>c?c:a;}
static float smp(const float*f,float x,float y){x=cl(x,0,W-1.001f);y=cl(y,0,H-1.001f);int i=(int)x,j=(int)y;float a=x-i,b=y-j;
  return (1-b)*((1-a)*f[I(i,j)]+a*f[I(i+1,j)])+b*((1-a)*f[I(i,j+1)]+a*f[I(i+1,j+1)]);}
static inline float clampq(float q){return q>1?1:q;}
static unsigned sd=1; static float rn(void){sd=sd*1664525u+1013904223u;return (sd>>8)/16777216.0f;}
int main(int c,char**a){int F=atoi(a[2]),mode=atoi(a[3]);float sp=atof(a[4]),spr=atof(a[5]);sd=atoi(a[6]);int nw=atoi(a[7]);float tau=atof(a[8]),Td=atof(a[9]);
  FILE*f=fopen(a[1],"wb");int cx=W/2;float dt=0.5f;int sub=4;float ph=0;
  for(int n=0;n<F;n++){for(int s=0;s<sub;s++){float t=n+s/(float)sub;float g=expf(-t/tau);ph+=0.35f;
    if(mode==0)for(int y=0;y<9;y++)for(int x=cx-nw;x<=cx+nw;x++){float r=(x-cx)/(float)nw,pr=1-r*r;if(pr<0)continue;float j=0.8f+0.4f*rn();
      u[I(x,y)]=sp*g*spr*(r+0.3f*sinf(ph*0.7f)+0.3f*(rn()-.5f));v[I(x,y)]=sp*g*j*(0.55f+0.45f*pr);d[I(x,y)]=fmaxf(d[I(x,y)],0.55f+0.45f*rn());T[I(x,y)]=fmaxf(T[I(x,y)],(0.35f+0.65f*g)*(0.8f+0.2f*rn()));}
    else if(mode==2){float fr=nw+sp*24*(1-expf(-t/tau));float gg=expf(-t/(tau*.9f));for(int k=0;k<2;k++){int sg=k?1:-1;for(int x_=nw;x_<fr;x_++){int x=cx+sg*x_;if(x<3||x>W-4)continue;float e=(float)(x_-nw)/(fr-nw+1);float nz=sinf(x*.21f+sd%7)*sinf(x*.083f+ph*.2f)*.5f+.5f;
      float q=gg*(.35f+.65f*e)*(.35f+.65f*nz);int hh=4+(int)(10*q);for(int y=1;y<hh;y++){u[I(x,y)]=u[I(x,y)]*.75f+.25f*sg*sp*.75f*gg*(.4f+e);v[I(x,y)]=v[I(x,y)]*.7f+.3f*sp*spr*q*(.5f+rn());d[I(x,y)]=fmaxf(d[I(x,y)],clampq(q*1.5f)*(.6f+.4f*rn()));}}}}
    else for(int k=0;k<2;k++){int sg=k?1:-1;for(int y=1;y<14;y++)for(int q=0;q<9;q++){int x=cx+sg*(nw+q);float j=0.7f+0.6f*rn();if(g<.03f)continue;
      u[I(x,y)]=sg*sp*g*j;v[I(x,y)]=sp*g*spr*(y/14.0f)*(rn()+.3f);d[I(x,y)]=fmaxf(d[I(x,y)],g*(0.5f+0.5f*rn()));T[I(x,y)]=fmaxf(T[I(x,y)],g*(0.75f+0.25f*rn()));}}
    for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++)w[I(x,y)]=0.5f*(v[I(x+1,y)]-v[I(x-1,y)]-u[I(x,y+1)]+u[I(x,y-1)]);
    for(int y=2;y<H-2;y++)for(int x=2;x<W-2;x++){float gx=0.5f*(fabsf(w[I(x+1,y)])-fabsf(w[I(x-1,y)])),gy=0.5f*(fabsf(w[I(x,y+1)])-fabsf(w[I(x,y-1)]));
      float l=sqrtf(gx*gx+gy*gy)+1e-5f;gx/=l;gy/=l;float q=w[I(x,y)];u0[I(x,y)]=gy*q;v0[I(x,y)]=-gx*q;}
    for(int k=0;k<N;k++){u[k]+=0.17f*dt*u0[k];v[k]+=0.17f*dt*v0[k]+dt*(0.10f*T[k]-0.004f*d[k]);p[k]*=0.98f;}
    for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++)dv[I(x,y)]=0.5f*(u[I(x+1,y)]-u[I(x-1,y)]+v[I(x,y+1)]-v[I(x,y-1)])-0.02f*T[I(x,y)];
    for(int it=0;it<36;it++)for(int rb=0;rb<2;rb++)for(int y=1;y<H-1;y++)for(int x=1+((y+rb)&1);x<W-1;x+=2){int k=I(x,y);
      p[k]+=1.6f*((p[k-1]+p[k+1]+(y>1?p[k-W]:p[k])+p[k+W]-dv[k])*0.25f-p[k]);}
    for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){u[I(x,y)]-=0.5f*(p[I(x+1,y)]-p[I(x-1,y)]);v[I(x,y)]-=0.5f*(p[I(x,y+1)]-p[I(x,y-1)]);}
    for(int k=0;k<N;k++){u[k]=cl(u[k],-13,13);v[k]=cl(v[k],-7,14);}memcpy(u0,u,sizeof u);memcpy(v0,v,sizeof v);memcpy(d0,d,sizeof d);memcpy(T0,T,sizeof T);
    #pragma omp parallel for
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=I(x,y);float mx=x-0.5f*dt*u0[k],my=y-0.5f*dt*v0[k];float X=x-dt*smp(u0,mx,my),Y=y-dt*smp(v0,mx,my);
      u[k]=0.9975f*smp(u0,X,Y);v[k]=0.9975f*smp(v0,X,Y);d[k]=0.9975f*smp(d0,X,Y);T[k]=Td*smp(T0,X,Y);T[k]-=0.0012f;if(T[k]<0)T[k]=0;}
    for(int x=0;x<W;x++){v[I(x,0)]=fmaxf(v[I(x,0)],0);if(mode==1)v[I(x,0)]=0;d[I(x,H-1)]=0;}
    for(int y=0;y<H;y++)for(int q=0;q<14;q++){float m=q/14.0f;u[I(q,y)]*=m;u[I(W-1-q,y)]*=m;d[I(q,y)]*=.9f+.1f*m;d[I(W-1-q,y)]*=.9f+.1f*m;}
    for(int x=0;x<W;x++)for(int q=0;q<20;q++){v[I(x,H-1-q)]*=0.6f+0.02f*q;d[I(x,H-1-q)]*=0.9f+0.005f*q;T[I(x,H-1-q)]*=0.9f+0.005f*q;}
  } for(int y=H-1;y>=0;y--)for(int x=0;x<W;x++)fputc((int)(255*cl(d[I(x,y)],0,1)),f);for(int y=H-1;y>=0;y--)for(int x=0;x<W;x++)fputc((int)(255*cl(T[I(x,y)],0,1)),f);}
  fclose(f);return 0;}
