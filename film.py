import skia as s, numpy as np,sys,os,time,subprocess,ctypes as ct
from math import *
from functools import lru_cache
from PIL import Image
V=sys.argv[1]=='v'
W,H=(1080,1920) if V else (1920,1080)
X,Y=W/2,H/2
S=float(sys.argv[2])
w,h=int(W*S),int(H*S)
buf=np.empty((h,w,4),'uint8')
surf=s.Surface.MakeRasterDirect(s.ImageInfo.MakeN32Premul(w,h),buf,w*4)
c=surf.getCanvas();c.scale(S,S)
R=s.Rect.MakeXYWH
F=0xffff7917; white=0xfff8f9fa; black=0xff11151b;grey=0xffbdc4cc
fonts=[s.Typeface.MakeFromFile('/usr/share/fonts/truetype/open-sans/OpenSans-'+a+'.ttf') for a in ('Bold','Regular','ExtraBold','Semibold')]
linear=s.SamplingOptions(s.FilterMode.kLinear)
def sat(x):return min(1,max(0,x))
def e(x):x=sat(x);return x*x*(3-2*x)
def out(x):return 1-(1-sat(x))**4
def alpha(k,a):return (k&0xffffff)|(round(255*sat(a))<<24)
def p(k):return s.Paint(Color=k,AntiAlias=True)
def stroke(k,r=1):return s.Paint(Color=k,AntiAlias=True,Style=s.Paint.kStroke_Style,StrokeWidth=r)
def grad(x,y,u,v,cols,pos=None):return s.Paint(Shader=s.GradientShader.MakeLinear([(x,y),(u,v)],cols,pos),AntiAlias=True)
def line(a,b,d,f,k,r=1):c.drawLine(a,b,d,f,stroke(k,r))
def glow(x,y,r,k,a,ratio=1):
 if a<=0:return
 c.save();c.translate(x,y);c.scale(1,ratio)
 c.drawCircle(0,0,r,s.Paint(Shader=s.GradientShader.MakeRadial((0,0),r,[alpha(k,a),alpha(k,a*.32),alpha(k,0)],[0,.38,1])))
 c.restore()
@lru_cache(None)
def im(n):
 path=f'cache/w{n}.jpg' if isinstance(n,int) else n
 return s.Image.open(path).makeRasterImage()
def pic(n,x,y,b,d,a=1):
 if a>0:c.drawImageRect(im(n),R(x,y,b,d),linear,s.Paint(Alphaf=sat(a)))
lib=ct.CDLL('./speed.so')
ptr=ct.c_void_p
flt=ct.c_float
@lru_cache(None)
def raster(n):return im(n).toarray()
@lru_cache(None)
def backdrop(i):
 pic(f'cache/bg{i}.png',0,0,W,H)
 return buf.copy()
def bg(i=0):np.copyto(buf,backdrop(i))
def original(i):pic(f'cache/bg{i}.png',0,0,W,H)
def text(msg,x,y,size,color=white,font=0,center=False,mw=9999,a=1,metal=False):
 if a<=0:return
 f=s.Font(fonts[font],size);f.setSubpixel(True);f.setHinting(s.FontHinting.kNone)
 width=f.measureText(msg)
 if width>mw:f.setSize(size*mw/width);width=f.measureText(msg)
 if center:x-=width*.5
 y+=f.getSize()*.355
 if metal:
  for i in [8,5,3,1]:c.drawString(msg,x+i*.38,y+i,f,p(alpha(0xff171b21+i*0x060607,a)))
  paint=grad(x,y-size*.8,x+width*.08,y+size*.22,[alpha(m,a) for m in [white,0xff858b92,white,0xffc7cdd7,0xff767c85]])
 else:paint=p(alpha(color,a))
 c.drawString(msg,x,y,f,paint)
def title(lines,x,y,size,mw,t,center=False,dark=False):
 for j,msg in enumerate(lines):
  r=out((t-j*.085)/.62)
  text(msg,x,y+size*(1.04*(j-(len(lines)-1)/2)+.55*(1-r)),size,black if dark else white,0,center,mw,r)
def logo(x,y,b,a=1):
 d=b*.18783
 pic('assets/mark.png',x-b/2,y-d/2,b,d,a)
rng=np.random.default_rng(42)
N=3200
ang=rng.uniform(-pi,pi,N);vel=rng.uniform(100,1900,N)
vx,vy=vel*np.cos(ang),vel*np.sin(ang)-285
delay=rng.random(N)*.38
mask=np.array(Image.open('assets/mark.png'))[:,:,3]
ly,lx=np.where(mask>185);idx=rng.integers(len(lx),size=N)
tx,ty=(lx[idx]-1500)/3000,(ly[idx]-282)/3000
def sparks(t,x,y,b=0):
 u=t-delay
 if t<0 or t>1.85:return
 r=e((t-.37)/.85) if b else 0
 xx=x+vx*u*(1-r)+b*tx*r; yy=y+(vy*u+600*u*u)*(1-r)+b*ty*r
 ok=(u>0)&(xx>0)&(xx<W)&(yy>0)&(yy<H)
 a=1-e((t-(1.14 if b else .45))/.54)
 for j in range(4):
  m=ok&(np.arange(N)%4==j)
  dx=(vx[m]*(1-r)+20)*.012;dy=(vy[m]+1200*u[m])*(1-r)*.012
  pts=np.stack([xx[m],yy[m],xx[m]+dx,yy[m]+dy],1).reshape(-1,2).tolist()
  if not pts:continue
  for k,o,l in [(0xffff4600,.23,5+j),(0xffff860e,1,1+j*.63),(0xffffedac,.85,.5+j*.23)]:
   c.drawPoints(s.Canvas.kLines_PointMode,list(map(tuple,pts)),stroke(alpha(k,a),l))
 z=exp(-t*7)
 glow(x,y,820,0xffff6000,z);glow(x,y,1430,white,z,.045);glow(x,y,380,white,z*2)
def intro(t):
 bg(2)
 c.save();c.translate(X,Y);c.rotate(-24+4*t)
 for i in (range(-3,4) if t<2.96 else []):
  y=i*472+140*t-230
  pic('cache/steel.jpg',-1880+255*t-i*120,y,3420,470,1-e((t-2.5)/.63))
  c.drawRect(R(-1600,y,3200,5),grad(-1300+t*510,y,300+t*510,y,[0xff121315,0xff626971,white,0xff31343a,black]))
 c.restore()
 c.drawColor(alpha(0xff010204,.35+.65*e((t-2.48)/.7)))
 if t<3:
  i=min(2,int(t));u=t-i;msg=['МЕТАЛЛ.','КАЧЕСТВО.','МАСТЕРСТВО.'][i]
  q=1+.44*(1-out(u/.39))-.05*u
  text(msg,X,Y,188*q,white,2,True,W*.82*q,out(u/.24)*(1-e((u-.8)/.2)),True)
  glow((u*1.6-.25)*W,Y+72,380,F,.76,.012)
 if t>2.65:
  b=W*(.86 if V else .63)*(1+.09*(1-e((t-3.7)/1.3)))
  sparks(t-2.65,X,Y,b)
  logo(X,Y,b,e((t-3.62)/.42))
  glow(X+(t-4.3)*W,Y-.065*b,220,F,.48,.035)
# geometry in millimetre-like scene units
def model(i):
 parts=[]
 def beam(a,b,w=26,h=None,hot=False):
  v=np.subtract(b,a).astype(float);v/=np.linalg.norm(v)
  u=np.cross(v,[0,0,1] if abs(v[2])<.95 else [0,1,0]);u/=np.linalg.norm(u)
  l=np.cross(u,v)
  parts.append((np.array([pt+u*j*w/2+l*k*(h or w)/2 for pt in (a,b) for j,k in ((1,1),(1,-1),(-1,-1),(-1,1))]),hot))
 if i==0:
  for x in [-320,320]:
   for z in [-190,190]:beam((x,210,z),(x,-134,z),27)
   beam((x,-137,-216),(x,-137,216))
  for z in [-214,214]:beam((-374,-150,z),(374,-150,z),39)
  for x in range(-360,361,60):beam((x,-178,-225),(x,-178,225),16,54,x==360)
 elif i==1:
  for z in [-100,100]:
   for j in [-1,1]:beam((0,-175,z),(400*j,35,z),29)
   beam((-410,99,z),(410,99,z),31)
   for x in range(-400,401,100):
    beam((x,99,z),(x,-175+abs(x)*.525,z),14)
    if x<400:beam((x,92,z),(x+100,-122.5+abs(x)*.525 if x>=0 else -175+abs(x+100)*.525,z),13,13,x==0)
  for x in (-400,0,400):beam((x,99,-100),(x,99,100))
 elif i==2:
  for z in (-143,143):
   beam((-320,244,z),(330,-95,z),52)
   for x in (-285,0,285):beam((x,70-x*.52,z),(x,-111-x*.52,z),13)
   beam((-330,61,z),(345,-290,z),15,17,True)
  for j in range(10):
   x=j*68-305;y=36-x*.52;beam((x-36,y,0),(x+36,y,0),19,339)
 elif i==3:
  for j in [-1,1]:
   for x in (9,367):beam((x*j,-202,0),(x*j,202,0),23,38)
   for y in range(-185,195,34):beam((16*j,y,0),(364*j,y,0),28,16)
   beam((402*j,-230,0),(402*j,235,0),42,53)
   beam((32*j,-40,-24),(32*j,42,-24),9,15,True)
 elif i==4:
  for y in [-190,190]:beam((-359,y,0),(359,y,0),18)
  for x in [-337,-112,112,337]:beam((x,-188,0),(x,188,0),13)
  for x in [-224,0,224]:
   for j in [-1,1]:
    def curl(q):return [x+j*(4+(1-q)*95*cos(7*q)),j*(105+(1-q)*81*sin(7*q)),0]
    beam((x-99*j,-105*j,0),curl(0),11)
    for k in range(24):beam(curl(k/24),curl((k+1)/24),11,14,x==0)
 else:
  for z in [-153,153]:
   for x in (-287,287):
    beam((x,-240,z),(x,240,z),64,7)
    for a in (-31,31):beam((x+a,-240,z),(x+a,240,z),9,62)
    beam((x-51,241,z),(x+51,241,z),12,105)
   for y in (-206,-12):beam((-287,y,z),(287,y,z),52,44)
  for x in range(-285,286,57):beam((x,-179,-160),(x,-179,160),19,31,x==285)
 return np.array([a for a,b in parts]),np.repeat([b for a,b in parts],6)
models=list(map(model,range(6)))
faces=np.array([[0,1,2,3],[7,6,5,4],[4,5,1,0],[5,6,2,1],[6,7,3,2],[7,4,0,3]])
def drawmodel(i,t,x,y,z):
 v,hot=models[i]
 yaw=(-1 if i%2 else 1)*(.77-.23*t+1.1*(1-out(t/.97)))
 pitch=-.32-.19*cos(t*1.8+i) if i!=4 else .1
 a,b=cos(yaw),sin(yaw);d,f=cos(pitch),sin(pitch)
 rot=np.array([[a,b*f,b*d],[0,d,-f],[-b,a*f,a*d]])
 u=np.clip(1-(t-np.linspace(0,.52,len(v)))/.78,0,1)**3
 off=v.mean(1)*np.array([1.3,1.9,1.7]);off[:,1]+=np.where(np.arange(len(v))%2,215,-215)
 pts=(v+(off*u[:,None])[:,None,:])@rot
 q=pts[:,faces].reshape(-1,4,3)
 normals=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);normals/=np.linalg.norm(normals,axis=1)[:,None]
 uv=q[:,:,:2]*z/(1+q[:,:,2:]/1800)+[x,y]
 m=(uv[:,1,0]-uv[:,0,0])*(uv[:,2,1]-uv[:,0,1])-(uv[:,1,1]-uv[:,0,1])*(uv[:,2,0]-uv[:,0,0])
 depth=q[:,:,2].mean(1)
 for j in np.argsort(-depth):
  if m[j]<=0:continue
  path=s.Path().addPoly(list(map(tuple,uv[j].tolist())),True)
  if t<.24+(j//6)/len(v)*.36:
   c.drawPath(path,stroke(alpha(F,.8),1.6));continue
  n=normals[j];r=(.55*n[0]-.84*n[1]+.28*n[2])
  light=int(38+106*abs(r)**4+52*sin(5*r+t*2)**6)
  xx,yy=uv[j].mean(0);ref=x+sin(t*3+i)*420
  def col(l):
   l=min(248,int(l));return 0xff000000|(l<<16)|((l+3)<<8)|(l+7)
  paint=grad(ref-318,yy-125,ref+318,yy+125,[col(light*.42),col(light),col(light*1.6),col(light*.6),col(light*.27)] if not hot[j] else [0xffab3200,F,0xffffce82,F,0xffa23100])
  c.drawPath(path,paint);c.drawPath(path,stroke(alpha(white,.42),.94))
def plate(n,x,y,b,d,yaw,roll,t,reveal=1):
 if reveal<=0:return
 c.save();c.translate(x,y);c.rotate(roll)
 shape=[(-b/2,-d/2),(b/2,-d/2),(b/2,d/2),(-b/2,d/2)]
 m=s.Matrix();m.setPolyToPoly(shape,[(a*cos(yaw)/(1+a*sin(yaw)/2200),k/(1+a*sin(yaw)/2200)) for a,k in shape]);c.concat(m)
 if reveal<1:
  u=-b*.5+(b+.26*d)*reveal
  c.clipPath(s.Path().addPoly([(-b/2,-d/2),(u,-d/2),(u-.26*d,d/2),(-b/2,d/2)],True),True)
 r=R(-b/2,-d/2,b,d)
 c.drawRect(R(-b/2-5,-d/2+6,b+10,d+12),grad(-b/2,0,b/2,0,[0xff515961,black,0xff787f86,black]))
 c.drawRect(R(-b/2-3,-d/2-3,b+6,d+6),grad(-b/2,-d/2,b/2,d/2,[white,black,grey,white,black]))
 c.clipRect(r)
 img=im(n);scale=max(b/img.width(),d/img.height())*(1.025+.055*sin(t*1.6)**2)
 iw,ih=img.width()*scale,img.height()*scale
 inv=s.Matrix()
 matrix=c.getTotalMatrix();matrix.invert(inv)
 bounds=matrix.mapRect(r)
 u=-b*.5+(b+.26*d)*reveal
 lib.project(ptr(buf.ctypes.data),w,h,ptr(raster(n).ctypes.data),img.width(),img.height(),(flt*9)(*inv.get9()),max(0,int(bounds.left())),max(0,int(bounds.top())),min(w,ceil(bounds.right())),min(h,ceil(bounds.bottom())),(flt*7)(-iw/2+(iw-b)*.19*sin(t),-ih/2,b*.5,d*.5,u,img.width()/iw,img.height()/ih))
 k=b*(.8-t*.65)
 c.drawRect(r,grad(k,-d/2,k+b*.6,-d*.24,[0x00ffffff,0x32ffffff,0x04ffffff,0x00ffffff]))
 if reveal<1:c.drawRect(r,grad(u-38,-d/2,u,-d/2+9.88,[0x00ff8000,F,white]))
 c.restore()
def sculpture(t,x,y,r,n=22):
 lib.fins(ptr(buf.ctypes.data),w,h,flt(x*S),flt(y*S),flt(r*S),flt(t),n)
def brand(t):
 bg(2)
 sculpture(t,X if V else 1580,1290 if V else 525,510 if V else 665)
 if not V:c.drawRect(R(0,0,1310,H),grad(0,0,1310,0,[0xff040508,0xff06070a,0x00000000],[0,.78,1]))
 x=85 if V else 125;y=340 if V else 365
 mw=915 if V else 1010
 text('СварПроМакс',x,y+65*(1-out(t/.68)),146,white,0,False,mw,out(t/.6),True)
 title(['Сварочные работы','и металлоконструкции'],x,y+196,70,mw,t-.5)
 text('Москва и Московская область',x,y+360,45,F,3,False,mw,out((t-1.42)/.55))
 line(x,y-142,x+112*out(t/.6),y-142,F,7)
names=[['Навесы','и козырьки'],['Металлокаркасы','и фермы'],['Лестницы','и крыльца'],['Заборы, ворота','и ограждения'],['Художественная','ковка'],['Промышленные','и монтажные','работы']]
works=[(17,11),(36,15),(42,45),(58,44),(55,53),(61,21)]
def service(i,t):
 light=i in (0,2,4);bg(1 if light else 0)
 k=black if light else white
 x,y=(X,1160) if V else (1360,533)
 z=1.04+.028*t+.35*(1-out(t/.82))
 if t<2.34:
  c.save()
  if t>1.63:
   edge=x-565+1200*e((t-1.70)/.65)
   c.clipRect(R(edge,0,1800,H))
  glow(x,y+310,525,0xff02040a,.48,.139)
  drawmodel(i,t,x,y,z);c.restore()
 r=e((t-1.52)/.76)
 if r>0:
  a,b=works[i];u=t-1.55
  if V:
   plate(b,X+220,1270-85*r,480,725,-.23+.07*u,5,u,r)
   plate(a,X-85,1010+75*r,815 if i!=4 else 655,654 if i!=4 else 833,.35-.125*u,-4+u,u,e((u-.1)/.8))
  else:
   plate(b,1690+90*(1-r)-23*u,565,478,719,-.5+.09*u,5-u,u,r)
   plate(a,1340-37*u,504+18*sin(t),846 if i!=4 else 618,644 if i!=4 else 821,.47-.155*u,-4+u,u,e((u-.14)/.79))
 x0=80 if V else 114;y0=420 if V else 533
 mw=930 if V else 710;size=113 if V else 94
 text('0'+str(i+1),x0,y0-207,47,F if not light else 0xffc24700,0,a=out(t/.5))
 line(x0+94,y0-205,x0+94+130*out(t/.6),y0-205,alpha(k,.5),1.5)
 title(names[i],x0,y0,size,mw,t,False,light)
 if V:text('С В А Р П Р О М А К С',x0,1695,29,k,3)
 else:text('С В А Р П Р О М А К С',x0,967,22,k,3)
def benefit(t):
 i=int(t/2);u=t%2
 bg(2)
 x=X if V else 1410;y=1290 if V else 538
 sculpture(t*.72,x,y,438 if V else 485)
 if not V:c.drawRect(R(0,0,1210,H),grad(0,0,1210,0,[0xff040609,0xff06080b,0x0006080b],[0,.78,1]))
 x0=86 if V else 116;y0=470 if V else 530
 lines=[['Собственный','производственный','цех'],['Индивидуальные','решения'],['По вашим эскизам','и размерам'],['Изготовление,','доставка и монтаж'],['Москва','и Московская область']][i]
 text('С В А Р П Р О М А К С',x0,y0-226,27,F,0)
 title(lines,x0,y0,99,862,u)
 line(x0,y0+228,x0+760,y0+228,0xff35383c,2)
 line(x0,y0+228,x0+760*t/10,y0+228,F,4)
def process(t):
 bg(1)
 seq=[14,11,45,36,55,58,17,14,42]
 z=t/1.6;i=int(z)
 yy=810 if V else 432
 for j in sorted(range(len(seq)),key=lambda a:-abs(a-1-z)):
  d=j-1-z+.5
  if abs(d)>2:continue
  q=1/(1+.24*d*d)
  plate(seq[j],X+d*(835 if V else 925),yy+55*d*d,820*q,(927 if V else 584)*q,-.7*tanh(d),-3*d,t)
 x=85 if V else 120;y=1470 if V else 870
 title(['Ваши идеи.','Наше исполнение.'] if V else ['Ваши идеи. Наше исполнение.'],x,y,80,900 if V else 1180,t,False,True)
 label=['Обсуждение проекта','Замер и расчёт','Изготовление','Покраска','Доставка и монтаж'][i]
 xx=x if V else 1370;yy=y+200 if V else y
 text('0'+str(i+1),xx,yy,40,0xffc44900)
 text(label,xx+76,yy+22*(1-out((z-i)*4)),45,black,3,False,791 if V else 370,out((z-i)*5))
 line(x,y+300 if V else y+102,x+(W-2*x)*t/8,y+300 if V else y+102,0xffe9650a,4)
def final(t):
 bg(2)
 glow(W*.83,0,920,0xff93441b,.22+.06*sin(t*1.75))
 x=X if V else 670
 logo(x,(245 if V else 218)+44*(1-out(t/.7)),880 if V else 950,out(t/.64))
 def item(msg,y,sz,clr,delay,font=3):
  a=out((t-delay)/.54)
  text(msg,x,y+(1-a)*36,sz,clr,font,True,915 if V else 1150,a)
 item('Прочность в каждом шве.',438 if V else 389,53,white,.14)
 item('+7 (991) 963-26-35',641 if V else 554,98,white,.23,0)
 item('svar-pro-max.ru',778 if V else 676,74,F,.32,0)
 item('Москва и Московская область',915 if V else 792,45,grey,.38,1)
 item('Позвоните — обсудим ваш проект',1670 if V else 943,49,white,.5)
 qx=X if V else 1531;qy=1215 if V else 457;b=396
 pic('cache/qr.png',qx-b/2,qy-b/2,b,b,out((t-.36)/.49))
 for j,msg in enumerate(['vk.ru/svarpromax','t.me/svarpromakc']):
  text(msg,qx,qy+259+j*58,40,white,3,True,523,out((t-.47)/.5))
def frame(t):
 c.save()
 if t<5:intro(t)
 elif t<10:brand(t-5)
 elif t<35:
  i=min(5,int((t-10)//4));service(i,t-10-i*4)
 elif t<45:benefit(t-35)
 elif t<53:process(t-45)
 else:final(t-53)
 for a in [5,10,14,18,22,26,30,35,45,53]:
  if abs(t-a)<.325:
   if "calls" in globals(): calls.append((wipe,(t,a),{}))
   else:wipe(t,a)
 c.restore()
def wipe(t,a):
   u=(t-a)/.325;v=(1-abs(u))**2
   c.save();c.translate(X+u*W*2.28,Y);c.rotate(18)
   c.drawRect(R(-W*.89,-1500,W*1.78,3000),grad(-W*.89,0,W*.89,0,[0x00000000,black,0xff0a0b0d,0xff535865,0xffc5c6c7,black,0xff08090a,0x00000000],[0,.11,.39,.45,.49,.5,.92,1]))
   line(0,-1500,0,1500,F,7)
   c.restore()
def preview():
 for j,t in enumerate([.58,2.4,3.8,4.4,7.1,11.3,13,15.3,17,19.3,21,23.3,25,27.3,29,31.3,33,36,38,40,42,44,46,49,52,56]):
  frame(t);Image.fromarray(buf[:,:,2::-1]).save(f'cache/{sys.argv[1]}{j:02}.jpg',quality=92)
if __name__=='__main__':preview()
