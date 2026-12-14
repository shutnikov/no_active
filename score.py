import numpy as np
from scipy import signal
from scipy.io.wavfile import write
from math import pi
sr=48000
T=2*pi
def clock(d):return np.arange(int(sr*d))/sr
def hz(m):return 440*2**((m-69)/12)
def bp(noise,low,high):return signal.sosfilt(signal.butter(2,[low,high],btype='bandpass',fs=sr,output='sos'),noise)
def compose(D):
 rng=np.random.default_rng(42)
 mix=np.zeros((sr*D,2))
 wet=np.zeros_like(mix)
 def snd(when,wave,gain,pan=0,send=.18):
  start=round(when*sr);i=max(0,-start);j=min(len(wave),len(mix)-start)
  if i>=j:return
  out=wave[i:j,None]*gain*np.sqrt([1-pan,1+pan])
  mix[start+i:start+j]+=out
  wet[start+i:start+j]+=out*send
 def air(at,d,amp,pan):
  t=clock(d);noise=rng.normal(size=len(t))
  sig=bp(noise,280,2800)*np.exp(-abs(t/d-.57)*10)+bp(noise,2200,9200)*np.exp(-abs(t/d-.54)*28)*.36
  sig+=.18*np.sin(T*(280*t-110/d*t*t))*np.exp(-abs(t/d-.55)*13)
  snd(at-.55*d,sig,amp,pan,.48)
 def hit(at,amp):
  t=clock(2.6);n=rng.normal(size=len(t))
  w=(.96*np.sin(T*(41*t+4.9*(1-np.exp(-43*t))))+.3*np.sin(T*(82*t+1.5*(1-np.exp(-50*t)))))*np.exp(-3.2*t)
  snd(at,w,amp,0,.12)
  sound=bp(n,390,11700)*np.exp(-39*t)*.58
  for k,fr in enumerate([185,281,487,742,1190,2239,3300,4371,7202]):
   sound+=np.sin(T*fr*t+rng.random())*np.exp(-(3+k*.8)*t)*(.16 if k<5 else .055)
  snd(at,sound,amp*.68,.12,.87)
 def kick(at,amp):
  t=clock(.47)
  snd(at,(np.sin(T*(48*t+3.46*(1-np.exp(-51*t))))+.27*np.sin(T*97*t))*np.exp(-10*t),amp,0,.045)
  snd(at,bp(rng.normal(size=len(t)),1200,8200)*np.exp(-390*t),amp*.25)
 def arc(at,d):
  t=clock(d);imp=rng.random(len(t))<.004
  zz=signal.lfilter([1],[1,-.925],rng.normal(size=len(t))*imp)
  w=bp(zz,2300,16000)+bp(rng.normal(size=len(t)),3900,14200)*.085
  snd(at,w*np.minimum(1,(d-t)*3),.47,-.15,.42)
 def pluck(at,m,amp,pan):
  t=clock(1.34);ph=T*hz(m)*t
  w=np.sin(ph+.55*np.sin(2.001*ph)*np.exp(-12*t))+.29*np.sin(ph*2.002)+.13*np.sin(3.008*ph)+.06*np.sin(5.1*ph)
  w*=np.exp(-5*t)*(1-np.exp(-650*t))
  snd(at,w,amp,pan,.62);snd(at+.375,w,amp*.25,-pan,.45);snd(at+.75,w,amp*.12,pan,.38)
 cuts=[5,10,14,18,22,26,30,35,45,53] if D==60 else [5,8,10.5,13,15.5,18,20.5,23]
 for i,at in enumerate([0,1,2,2.65,3.8]+cuts):
  hit(at,.63 if at in (0,2.65,5,10,D-7) else .365)
  air(at,.84 if at>4 else .48,.38,(-1)**i*.4)
 arc(2.65,.96)
 for i in range(6):
  at=(10+i*4+1.75 if D==60 else 8+i*2.5+1)
  air(at,.66,.28,.4);arc(at,.36)
  for j in [0,.124,.25]:
   t=clock(.2)
   snd(at-.75+j,(np.sin(T*785*t)+np.sin(T*1644*t)+np.sin(T*2300*t))*np.exp(-45*t),.05,-.35+2*j,.54)
 if D==60:
  for i in range(5):air(35+2*i,.42,.18,-.4);air(45+1.6*i,.7,.21,.4)
 chords=[[26,45,50,53,64],[22,41,50,53,60],[29,41,48,57,60],[24,43,48,52,62]]
 for b,at in enumerate(range(0,D,2)):
  chord=chords[0 if at>=D-6 else b%4]
  root=chord[0]
  t=clock(3.2)
  env=np.minimum(1,t/.58)*np.minimum(1,(3.2-t)/1.07)*(.79-.21*np.cos(T*t*2))
  for j,m in enumerate(chord[1:]):
   ph=hz(m)*T*t
   for side in (-1,1):
    w=np.sin(ph*(1+.002*side)+j)+.34*np.sin(ph*2.006)+.135*np.sin(ph*3.012)+.09*np.sin(ph*4.01)
    snd(at-.21,w*env,.036,side*.73,.36)
  if at<4 or at>=D-6:continue
  for k in range(8):
   pos=at+k/4
   if pos>D-7:continue
   if k in [0,3,4,6] or (at>=10 and k%2==0):
    t=clock(.38);ph=hz(root)*T*t
    w=np.tanh(1.2*np.sin(ph)+.62*np.sin(2*ph)+.29*np.sin(3*ph)+.12*np.sin(5*ph))
    snd(pos,w*np.exp(-7*t)*(1-np.exp(-66*t)),.255,0,.035)
   if k%4==0 or (k==6 and b%2==0):kick(pos,.53)
   if k in (2,6):
    t=clock(.39)
    snd(pos,(bp(rng.normal(size=len(t)),880,10700)+.34*np.sin(T*194*t))*np.exp(-19*t),.152,-.1,.5)
   if pos>9:
    t=clock(.13)
    snd(pos+.125,bp(rng.normal(size=len(t)),7400,15000)*np.exp(-56*t),rng.uniform(.038,.095),(-1)**k*.32,.16)
   if k in ([0,3,5,7] if b%2==0 else [1,2,4,6]) and pos>=6:
    pluck(pos,chord[[1,2,3,4,3,2,4,3][k]]+12,.086,.43*(-1)**k)
 for i,m in enumerate([62,69,76,77,69,62]):
  pluck(D-7+[0,.75,1,1.5,2.5,3.5][i],m,.156,.27*(-1)**i)
 for ch in [0,1]:
  t=clock(2.9)
  ir=bp(rng.normal(size=len(t)),190,7490)*np.exp(-2.51*t)*np.minimum(1,t*38)
  ir/=np.linalg.norm(ir)
  mix[:,ch]+=signal.fftconvolve(wet[:,ch],ir)[:len(mix)]*.48
 mix=signal.sosfilt(signal.butter(2,29,fs=sr,btype='highpass',output='sos'),mix,axis=0)
 mix=.93*np.tanh(1.38*mix)
 mix[-sr*2:]*=np.linspace(1,0,sr*2)[:,None]
 write(f'cache/score{D}.wav',sr,(mix*32767).astype('int16'))
if __name__=="__main__":
 for D in (60,30):compose(D)
