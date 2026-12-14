from pathlib import Path
import subprocess as sp,json
from PIL import Image
import zxingcpp,io
import sys
def verify(path):
 def run(*cmd):return sp.check_output(cmd)
 streams=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',path))['streams']
 video,audio=streams
 v='9x16' in path.name
 d=30 if '30s' in path.name else 60
 assert (video['width'],video['height'])==((2160,3840) if v else (3840,2160))
 assert video['avg_frame_rate']=='60/1' and int(video['nb_frames'])==60*d
 assert abs(float(video['duration'])-d)<.001 and abs(float(audio['duration'])-d)<.03
 assert int(audio['sample_rate'])==48000 and audio['channels']==2
 print(path,video['width'],video['height'],video['nb_frames'],audio['codec_name'],flush=True)
 for t in (d-5,d-.3):
  data=run('ffmpeg','-v','error','-ss',str(t),'-i',path,'-frames:v','1','-vf','scale=iw/2:ih/2','-f','image2pipe','-c:v','png','-')
  frame=Image.open(io.BytesIO(data))
  qr=zxingcpp.read_barcode(frame)
  assert qr and qr.text=='https://svar-pro-max.ru/'
  print(t,qr.text,flush=True)
  frame.thumbnail((800,800));frame.save('cache/'+path.stem+'.jpg')
if __name__=='__main__':
 for path in sorted(Path('EXPORT').glob('*.mp4')):verify(path)
