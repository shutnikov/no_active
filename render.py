import film as f
from film import *
from pathlib import Path
mode=sys.argv[1]
test=S<1
fps=12 if test else 60
L=1 if test else 2
ww,hh=w*L,h*L
assert ww%2==hh%2==0
yuv=ct.CDLL('libyuv.so.0')
dst=np.empty((hh,ww,4),np.uint8)
target=s.Surface.MakeRasterDirect(s.ImageInfo.MakeN32Premul(ww,hh),dst,ww*4)
screen=target.getCanvas()
screen.scale(L*S,L*S)
outbuf=np.empty(ww*hh*3//2,np.uint8)
P=outbuf.ctypes.data
def queue(fn):
 def wrap(*a,**kw):calls.append((fn,a,kw))
 return wrap
def high():
 if L==2:yuv.ARGBScale(ptr(buf.ctypes.data),4*w,w,h,ptr(dst.ctypes.data),4*ww,ww,hh,2)
 else:np.copyto(dst,buf)
 f.c=screen
 for fn,a,kw in calls:fn(*a,**kw)
 f.c=c
 yuv.ARGBToI420(ptr(dst.ctypes.data),ww*4,ptr(P),ww,ptr(P+ww*hh),ww//2,ptr(P+ww*hh*5//4),ww//2,ww,hh)
def draw(t):
 global calls
 calls=[]
 # Paint type and contact art after resampling the motion plate.
 f.calls=calls
 f.text=queue(text)
 f.logo=queue(logo)
 f.pic=lambda n,*a,**kw:(queue(pic) if n in ('cache/qr.png','assets/mark.png') and f.c is c else pic)(n,*a,**kw)
 f.frame(t)
 high()
def render():
 path=f'cache/{mode}'+('test' if test else '')+'.mp4'
 cmd=f'ffmpeg -v error -y -f rawvideo -pix_fmt yuv420p -s {ww}x{hh} -r {fps} -i - -c:v libx264 -preset ultrafast -crf 15 -threads 3 -force_key_frames '+','.join(map(str,[0,5,50,53]+[x+y for x in range(10,31,4) for y in (.75,3.25)]))+' '+path
 pipe=subprocess.Popen(cmd.split(),stdin=subprocess.PIPE)
 start=time.time()
 for j in range(60*fps):
  t=j/fps
  if t<54.3:draw(t)
  pipe.stdin.write(outbuf)
  if j%fps==0:print(mode,t,round(time.time()-start,1),flush=True)
 pipe.stdin.close();assert pipe.wait()==0
if __name__=='__main__':render()
