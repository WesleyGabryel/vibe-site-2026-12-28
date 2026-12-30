import os,subprocess as sp,wave
from pathlib import Path
target=int(os.getenv('ALVO','1'))
name=['vermelha','azul','amarela'][target]
pos=['à esquerda','no meio','à direita'][target]
q,a={'memoria':('Qual cor sumiu?','A '+name+'!'),'pulo':('Qual bola pulou mais alto?','A '+name+'!'),'tamanho':('Qual bola ficou maior?','A '+name+'!'),'posicao':('Onde a bola pulou?',pos+'!'),'cor':('Onde está a bola '+name+'?',pos+'!')}[os.environ['TEMA']]
track=bytearray(24*22050*2)
for t,line in [(0.2,'Vamos contar com o Pingo?'),(3.4,'Uma'),(5.4,'Duas'),(7.4,'Três!'),(10.75,q),(16.75,a),(20.4,'Oba! Três de novo!')]:
    sp.run(['espeak-ng','-v','pt-br','-s','145','-p','60','-w','line.wav',line],check=True)
    with wave.open('line.wav') as w:
        assert w.getframerate()==22050 and w.getnchannels()==1
        clip=w.readframes(w.getnframes())
    start=int(t*22050)*2
    track[start:start+len(clip)]=clip
with wave.open('voz.wav','wb') as w:
    w.setparams((1,2,22050,0,'NONE','NONE'))
    w.writeframes(track)
