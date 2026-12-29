"""Vertical motion graphics with per-scene Brazilian Portuguese captions."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math, subprocess as sp, tempfile, wave
from functools import lru_cache

@lru_cache(None)
def font(size):
    return ImageFont.truetype('DejaVuSans-Bold.ttf',size)

def frame(niche, scene, i, total, t):
    accent=['#adff62','#61e6fa','#ffbd65','#ff899e'][i%4]
    im=Image.new('RGB',(720,1280),'#101323')
    d=ImageDraw.Draw(im)
    d.text((60,135),niche.upper(),font=font(23),fill=accent)
    d.text((590,135),f'{i+1:02}',font=font(23))
    for j in range(total):
        x=60+j*590/total
        d.rounded_rectangle((x,99,x+580/total-6,106),3,accent if j<=i else '#373953')
    for k in range(9):
        a=2*math.pi*(k/9+t*.12)
        x=345+86*math.cos(a)
        y=410+86*math.sin(a)
        r=50+24*math.sin(3*a+i+t*3)
        d.ellipse((x-r,y-r,x+r,y+r),outline=accent,width=4)
    d.text((345,410),str(i+1),anchor='mm',font=font(64),fill=accent)
    for size in range(54,23,-2):
        f=font(size)
        lines=['']
        for word in scene.split():
            new=(lines[-1]+' '+word).strip()
            if f.getlength(new)>556: lines.append(word)
            else: lines[-1]=new
        if len(lines)*size*1.26<400 and all(f.getlength(l)<=556 for l in lines): break
    for j,line in enumerate(lines):
        d.text((62,610+j*size*1.26+22*(1-t)**6),line,font=f,fill=accent if j==0 else 'white')
    return im

def render(niche, scenes, output, silent=False):
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder)
        files=[]
        for i,s in enumerate(scenes):
            wav=root/'voice.wav'
            if silent:
                sp.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i','anullsrc=r=22050:cl=mono','-t','2',str(wav)],check=True)
            else:
                sp.run(['espeak-ng','-v','pt-br','-s','159','-w',str(wav),'--stdin'],input=s.encode(),check=True)
            with wave.open(str(wav)) as w:
                count=math.ceil(30*w.getnframes()/w.getframerate())
            files.append(f'clip{i}.mp4')
            with sp.Popen(['ffmpeg','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-i',str(wav),'-c:v','libx264','-threads','3','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-ar','44100',str(root/files[-1])],stdin=sp.PIPE) as proc:
                for j in range(count):
                    proc.stdin.write(frame(niche,s,i,len(scenes),j/count).tobytes())
            if proc.returncode: raise RuntimeError('Falha no vídeo')
        (root/'list').write_text(''.join('file '+f+'\n' for f in files))
        sp.run(['ffmpeg','-loglevel','error','-y','-f','concat','-i',str(root/'list'),'-c','copy','-movflags','+faststart',str(output)],check=True)
