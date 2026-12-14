from PIL import Image,ImageEnhance,ImageOps
import numpy as np, qrcode, glob,os
os.makedirs('cache',exist_ok=True)
qrcode.make('https://svar-pro-max.ru/',box_size=24).save('cache/qr.png')
for f in glob.glob('assets/img/works/*'):
 im=Image.open(f).convert('RGB')
 im=ImageOps.autocontrast(im,cutoff=(.65,.18),preserve_tone=True)
 im=ImageEnhance.Color(im).enhance(.77)
 im=ImageEnhance.Sharpness(im).enhance(1.37)
 a=np.array(im,dtype='float32')/255
 a=(a*a*(3-2*a)*.26+.74*a)*[1.02,.985,.94]+(1-a)**3*[.008,.025,.048]
 Image.fromarray((a*255).clip(0,255).astype('uint8')).save('cache/'+os.path.basename(f).replace('webp','jpg'),quality=96)
rng=np.random.default_rng(16)
for k in range(3):
 n=1350
 y,x=np.mgrid[-1:1:complex(n),-1:1:complex(n)]
 v=np.sqrt((x-.25)**2+(y+.65)**2)
 c=np.exp(-v**2*.95)[:,:,None]
 a=([2,3,5]+c*[37,43,52] if k==0 else [174,180,185]+c*[78,74,70] if k==1 else [0,0,1]+c*[16,19,23])
 Image.fromarray((a+rng.normal(0,.95,(n,n,1))).clip(0,255).astype('uint8')).save(f'cache/bg{k}.png')
# brushed ingot, rough anisotropic streaks
from scipy.ndimage import gaussian_filter
y,x=np.mgrid[-1:1:1800j,-1:1:3000j].astype('f')
grain=rng.normal(size=x.shape).astype('f')
g=grain*.016+gaussian_filter(grain,(.3,9))*.23+gaussian_filter(grain,(.4,64))*1.4
env=(.03+.75*np.exp(-((x+.48+y*.23)*3)**2)+.32*np.exp(-((x-.83+y*.3)*6)**2))
a=(env*(.56+.16*y+g)*(.5+.5*np.cos(y*5))+.014)[:,:,None]*[210,226,250]
Image.fromarray(a.clip(0,255).astype('uint8')).save('cache/steel.jpg',quality=97)
