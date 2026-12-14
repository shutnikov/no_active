from subprocess import run,check_output
from pathlib import Path
import json
out=Path('EXPORT')
out.mkdir(exist_ok=True)
def cmd(*args):
 run(['ffmpeg','-loglevel','error','-y',*map(str,args)],check=True)
def mux(src,path,n):
 cmd('-i',src,'-i',f'cache/score{n}.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-af','volume=-0.65dB','-b:a','320k','-movflags','+faststart',path)
def cut(src):
 segments=[(0,8)]+[(10.75+4*i,2.5) for i in range(6)]+[(53,7)]
 with open('cache/edl.txt','w') as f:
  for i,(start,d) in enumerate(segments):
   name=f'shot{i}.mp4'
   cmd('-ss',start,'-i',src,'-frames:v',int(60*d),'-c:v','copy','-an','cache/'+name)
   f.write(f'file {name}\n')
 cmd('-f','concat','-safe','0','-i','cache/edl.txt','-c:v','copy','cache/short.mp4')
 mux('cache/short.mp4',out/'SvarProMax_30s_16x9.mp4',30)
if __name__=='__main__':
 mux('cache/h.mp4',out/'SvarProMax_60s_16x9.mp4',60)
 cut('cache/h.mp4')
 mux('cache/v.mp4',out/'SvarProMax_60s_9x16.mp4',60)
