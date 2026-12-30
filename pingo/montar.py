import os, subprocess as sp, sys, json
from pathlib import Path
target=int(os.getenv('ALVO','1'))
assert 0<=target<3
frames=Path('frames')
assert all((frames/f'{i:04}.png').exists() for i in range(1,289))
name=['VERMELHA','AZUL','AMARELA'][target]
items=[(0,3,'Vamos contar?',57),(3,5,'UMA',70),(5,7,'DUAS',70),(7,10,'TRÊS!',70),(10,12,'Opa!',62),(12,16.6,'Qual cor sumiu?',55),(16.6,20,'A '+name+'!',58),(20,24,'Três de novo!',58)]
tema=os.getenv('TEMA','memoria')
question,answer={'memoria':('Qual cor sumiu?', 'A '+name+'!'),'pulo':('Qual pulou mais?', 'A '+name+'!'),'tamanho':('Qual é maior?', 'A '+name+'!'),'posicao':('Onde ela pulou?', ['À esquerda!', 'No meio!', 'À direita!'][target]),'cor':('Cadê a '+name.lower()+'?', ['À esquerda!', 'No meio!', 'À direita!'][target])}[tema]
if tema!='memoria':items[4:7]=[(9.99,10.6,'Olhe!',58),(10.6,16.6,question,53),(16.6,20,answer,56)]
filters=['hqdn3d=12:9:5:4','bilateral=sigmaS=2:sigmaR=0.09','scale=720:1280:flags=lanczos','setsar=1']
for start,end,title,sz in items:
    filters.append(f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='{title}':fontcolor=white:borderw=6:bordercolor=0x102953:fontsize={sz}:x=(w-tw)/2:y=226+5*sin(4*t):enable='gte(t,{start})*lt(t,{end})'")
filters.append("drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='TURMA PINGO':fontcolor=0x123666:fontsize=26:x=(w-tw)/2:y=1050")
audio=['-i',sys.argv[1]] if len(sys.argv)>1 else ['-f','lavfi','-i','anullsrc=r=44100:cl=stereo']
sp.run(['ffmpeg','-y','-loglevel','error','-framerate','12','-i','frames/%04d.png',*audio,'-vf',','.join(filters),'-af','afade=t=out:st=23:d=1','-t','24','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','Pingo.mp4'],check=True)
Path('episodio.json').write_text(json.dumps({'snippet':{'title':question+' | Turma Pingo','description':'Animação educativa 3D original. Conte até três, observe as cores e brinque com o Pingo. #Shorts #TurmaDoPingo','defaultLanguage':'pt-BR','categoryId':'27'},'status':{'privacyStatus':'private','selfDeclaredMadeForKids':True}},ensure_ascii=False))
