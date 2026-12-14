#include <cmath>
#include <algorithm>
#include <cstdint>
using namespace std;
using P=uint32_t;
inline P mix(P a,P b,int p){
 constexpr P m=0xff00ff;
 P u=(a&m)*(256-p)+(b&m)*p;
 P v=((a>>8)&255)*(256-p)+((b>>8)&255)*p;
 return 0xff000000|((u>>8)&m)|(v&65280);
}
extern "C" void project(P* dst,int w,int h,P* src,int sx,int sy,float* m,int l,int t,int r,int b,float* box){
 float x0=box[0],y0=box[1],width=box[2],height=box[3],cut=box[4];
 for(int y=t;y<b;y++){
  float u=m[1]*y+m[2],v=m[4]*y+m[5],z=m[7]*y+m[8];
  for(int x=l;x<r;x++){
   float inv=1.f/(z+m[6]*x),a=inv*(u+m[0]*x),d=inv*(v+m[3]*x);
   if(abs(a)>width||abs(d)>height||a+.26f*(d+height)>cut)continue;
   float xx=clamp((a-x0)*box[5],0.f,sx-1.001f),yy=clamp((d-y0)*box[6],0.f,sy-1.001f);
   int i=int(xx),j=int(yy),fx=(xx-i)*256,fy=(yy-j)*256;
   P *p=src+j*sx+i;
   dst[y*w+x]=mix(mix(p[0],p[1],fx),mix(p[sx],p[sx+1],fx),fy);
  }
 }
}
extern "C" void fins(P *dst,int w,int h,float x,float y,float radius,float t,int n){
 struct Layer{float x,y,a,b,k;};
 Layer ls[64];
 float spin=(-24+8*sin(t))*.01745329f;
 for(int i=0;i<n;i++){
  float q=float(i)/n,ang=spin+(t*.94+q*2.85)*.37,dx=(q-.5)*1.24,dy=.17*sin(4*q+t);
  ls[i]={dx*cos(spin)-dy*sin(spin),dy*cos(spin)+dx*sin(spin),cos(ang),sin(ang),.5f*cos(q*6+2*t)};
 }
 float k[]={0,.16,.28,.42,.45,.51,.75,.91,1};
 P colors[]={0xff080a0f,0xff4b5057,0xff16191e,0xff82878f,0xfff9fafc,0xff4a5056,0xff11151b,0xff090a0d,0xff979da1};
 P lut[2049];
 for(int i=0,j=0;i<=2048;i++){
  float v=i/2048.f;
  while(v>k[j+1])j++;
  lut[i]=mix(colors[j],colors[j+1],int(256*(v-k[j])/(k[j+1]-k[j])));
 }
 for(int j=max(0,int(y-1.64*radius));j<min(h,int(y+1.64*radius));j++){
  int last=n-1;
  for(int i=max(0,int(x-1.6*radius));i<min(w,int(x+1.6*radius));i++){
   float a=(i-x)/radius,b=(j-y)/radius;
   for(int l=n-1;l>=0;l--){
    auto &s=ls[l];float dx=a-s.x,dy=b-s.y;
    float u=dx*s.a+dy*s.b,v=dy*s.a-dx*s.b;
    float ax=abs(u)-.27f,ay=abs(v)-.78f;
    if(max(ax,ay)>.001f)continue;
    float dist=max(ax,ay);
    if(min(ax,ay)>-.075f)dist=hypotf(ax+.075f,ay+.075f)-.075f;
    if(dist>.001f)continue;
    int index=clamp(int(2048*((u+.35f)*.72f+(v-s.k+.72f)*1.36f)/2.368f),0,2048);
    P col=lut[index];
    bool fire=l==n-1||l==n-6;
    if(dist>-.012f)col=mix(col,fire?0xffff8118:0xffced6da,clamp(int(160+radius*(dist+(fire?.0035f:.001f))*250),0,256));
    dst[j*w+i]=col;break;
   }
  }
 }
}
