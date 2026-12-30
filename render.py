"""Vertical motion graphics with per-scene Brazilian Portuguese captions."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import base64,io,json,hashlib
import math, subprocess as sp, tempfile, wave
from functools import lru_cache

@lru_cache(None)
def font(size):
    return ImageFont.truetype('DejaVuSans-Bold.ttf',size)

@lru_cache(None)
def background(niche,variant):
    accents=['#faff58','#65e9ff','#ff8469','#d2aeff','#ffbe6b']
    ix=int(hashlib.sha256(niche.encode()).hexdigest()[:4],16)
    accent=accents[(ix+variant)%len(accents)]
    which='finance' if 'financeira' in niche or 'CLT' in niche else 'gamer' if any(k in niche for k in ['Games','Memes','Opinião']) else None
    try:
        if which is None: raise ValueError()
        data=json.loads(Path('visuals.json').read_text())[which]
        portrait=Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB')
        scale=1+0.05*(variant%3)
        im=ImageOps.fit(portrait,(int(720*scale),int(1280*scale)))
        x=(im.width-720)//2; y=int((im.height-1280)*.2)
        im=im.crop((x,y,x+720,y+1280))
        shade=Image.new('RGBA',(720,1280))
        d=ImageDraw.Draw(shade)
        for yy in range(500,1280,6):
            a=int(min(243,max(0,(yy-500)*.62)))
            d.rectangle((0,yy,720,yy+6),fill=(6,5,14,a))
        im=Image.alpha_composite(im.convert('RGBA'),shade).convert('RGB')
    except (ValueError,KeyError,OSError):
        im=Image.new('RGB',(720,1280),'#151020')
        d=ImageDraw.Draw(im)
        for y in range(0,1280,8):
            v=math.sin(y/180+variant)*.5+.5
            d.rectangle((0,y,720,y+8),fill=(int(16+22*v),int(18+5*v),int(39+12*v)))
        d.polygon([(480,0),(720,0),(720,550),(50,550)],fill='#24203a')
        d.rounded_rectangle((58,270,662,595),44,fill='#20192f',outline=accent,width=4)
        tags={'IA e tecnologia':'TECNOLOGIA','Curiosidades e mistérios':'CURIOSIDADE','Histórias e reviravoltas':'HISTÓRIA','Motivação prática':'VIDA REAL','Humor de relacionamento':'HUMOR'}
        tag=tags.get(niche,'GIRO SOLTO')
        fs=72
        while font(fs).getlength(tag)>555:fs-=2
        d.text((360,432),tag,anchor='mm',font=font(fs),fill=accent)
    return im,accent

def frame(niche, scene, i, total, t):
    base,accent=background(niche,i%5);im=base.copy();d=ImageDraw.Draw(im)
    d.rounded_rectangle((40,86,242,135),23,fill='#101019')
    d.text((141,110),'GIRO SOLTO',anchor='mm',font=font(24),fill=accent)
    for size in range(58,28,-2):
        f=font(size);lines=['']
        for word in scene.split():
            new=(lines[-1]+' '+word).strip()
            if f.getlength(new)>620:lines.append(word)
            else:lines[-1]=new
        if len(lines)*size*1.18<=345 and all(f.getlength(l)<=620 for l in lines):break
    y=710+int(18*max(0,1-t*7))
    for j,line in enumerate(lines):
        d.text((45,y+j*size*1.18),line,font=f,fill=accent if j==0 else 'white',stroke_width=2,stroke_fill='#15101f')
    d.text((45,1118),'ROTEIRO ORIGINAL • VOZ SINTÉTICA',font=font(18),fill='#e8e8ed')
    d.rounded_rectangle((45,1164,655,1173),4,fill='#484053')
    d.rounded_rectangle((45,1164,45+610*(i+t)/total,1173),4,fill=accent)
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
