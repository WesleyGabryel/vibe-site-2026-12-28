import os, json, math, statistics, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from render import render

NICHES=['Achadinhos','IA e tecnologia','Educação financeira','Curiosidades e mistérios',
        'História','Psicologia','Academia','Histórias bíblicas','Terror','Motivação']
NETWORKS=('instagram','youtube','tiktok')
ROOT=Path('studio')
BASE='https://api.zernio.com/v2/'
TZ=timezone(timedelta(hours=-4))

def request(url,token,body=None,key=None):
    headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'}
    if key: headers['Idempotency-Key']=key
    data=json.dumps(body).encode() if body is not None else None
    with urlopen(Request(url,data,headers),timeout=100) as r:
        raw=r.read()
        try: return json.loads(raw.decode('utf-8-sig'))
        except ValueError:
            print('Resposta inesperada:',r.status,r.headers.get_content_type(),len(raw),'bytes')
            raise

def api(path,body=None,key=None):
    return request(BASE+path,os.environ['ZERNIO_KEY'],body,key)

def accounts():
    result=api('accounts?limit=50')
    if result.get('pagination',{}).get('hasMore'): raise ValueError('Use chave de perfil dedicado')
    rows=result.get('data',result.get('accounts',[]))
    targets={}
    for p in NETWORKS:
        matches=[a for a in rows if a['platform']==p and a.get('isActive',True)]
        if len(matches)!=1: raise ValueError('Conecte exatamente uma conta de '+p)
        targets[p]=matches[0]
    if len({a['profileId'] for a in targets.values()})!=1:
        raise ValueError('Use o mesmo perfil Zernio')
    return targets

def sync(history,targets,today):
    lookup={e['post']:e for e in history if e.get('post')}
    if not lookup: return
    params=dict(profileId=targets['instagram']['profileId'],limit=50,
                fromDate=str(today-timedelta(days=45)),syncStatus='synced')
    for _ in range(10):
        page=api('metrics/posts?'+urlencode(params))
        for row in page['data']:
            entry=lookup.get(row.get('postId'))
            p=row['platform']
            if not entry or p not in targets or row['accountId']!=targets[p]['id']: continue
            age=(today-datetime.fromisoformat(row['publishedAt'].replace('Z','+00:00')).astimezone(TZ).date()).days
            if not 2<=age<=7 or p in entry['stats']: continue
            m=row['metrics']
            v=next((m.get(k) for k in ('views','plays','impressions','reach') if m.get(k) is not None),None)
            if v is None: continue
            engagement=sum((m.get(k) or 0)*w for k,w in [('likes',1),('comments',2),('shares',3)])
            entry['stats'][p]=math.log1p(v)*(1+min(.5,engagement/(v+50)))
        cursor=page.get('pagination',{}).get('nextCursor')
        if not cursor: break
        params['cursor']=cursor

def choose(history):
    recent=history[-40:]
    baseline={p:statistics.mean([e['stats'][p] for e in recent if p in e['stats']] or [0]) for p in NETWORKS}
    values={n:[] for n in NICHES}
    for e in recent:
        if e['stats']:
            values[e['topic']].append(statistics.mean((1+s)/(1+baseline[p]) for p,s in e['stats'].items()))
    scores={n:(sum(xs)+2)/(len(xs)+2) for n,xs in values.items()}
    last={n:max((i for i,e in enumerate(history) if e['topic']==n),default=-1) for n in NICHES}
    if -1 in last.values() or len(history)%4==0 or not any(values.values()):
        return min(last,key=last.get),scores
    eligible=[n for n in NICHES if n!=history[-1]['topic']]
    return max(eligible,key=lambda n:(scores[n],-last[n])),scores

def write_script(topic,history,day):
    previous=[e['title'] for e in history if e['topic']==topic][-30:]
    prompt=f"""Crie um vídeo vertical original em português brasileiro para adultos.
Tema {topic}. Edição {day}. Evite estes títulos e assuntos: {previous}.
Uma pergunta forte, um exemplo concreto, uma explicação útil e um final memorável.
Não invente dados ou experiências, ofertas, preços ou promessas. Sem recomendações
médicas, de investimento ou diagnósticos. Terror deve começar com 'Ficção'.
História bíblica deve indicar o livro e capítulo. Sem emojis, URLs ou marcas.
Responda em JSON com title (até 80 caracteres) e scenes (6 a 9 frases narráveis,
uma por cena de até 100 caracteres, total de 60 a 95 palavras)."""
    for i in range(3):
        response=request('https://models.github.ai/inference/chat/completions',os.environ['MODELS_TOKEN'],
            dict(model=os.getenv('MODEL','openai/gpt-4.1-mini'),messages=[dict(role='user',content=prompt)],
                 response_format={'type':'json_object'},max_tokens=900))
        try:
            data=json.loads(response['choices'][0]['message']['content'])
            title,scenes=data['title'],data['scenes']
            if (isinstance(title,str) and 3<len(title)<=90 and title not in previous
                and isinstance(scenes,list) and 6<=len(scenes)<=9
                and all(isinstance(s,str) and 3<len(s)<=105 and max(map(len,s.split()),default=99)<24 for s in scenes)):
                return title,scenes
        except (ValueError,TypeError,KeyError,IndexError): pass
        prompt+=' Revise os limites e o formato JSON.'
    raise ValueError('Roteiro inválido. Envio cancelado.')

def deliver(path,targets,title,mode,day):
    data=path.read_bytes()
    upload=api('media/uploads',dict(filename=path.name,contentType='video/mp4',size=len(data)))
    if not upload['uploadUrl'].startswith('https://'): raise ValueError('URL inválida')
    with urlopen(Request(upload['uploadUrl'],data,{'Content-Type':'video/mp4'},method='PUT'),timeout=180): pass
    ready=api('media/uploads/'+upload['id']+'/complete',{})
    if ready.get('status')!='completed': raise ValueError('Upload incompleto')
    options={'youtube':dict(title=title,visibility='public',madeForKids=False),
             'instagram':{},'tiktok':dict(draft=True)}
    body=dict(content=title+' • Roteiro e voz com IA',mediaItems=[dict(type='video',url=ready['url'])],
              platforms=[dict(platform=p,accountId=targets[p]['id'],platformOptions=options[p]) for p in NETWORKS])
    body['isDraft' if mode=='revisao' else 'publishNow']=True
    key=str(uuid.uuid5(uuid.NAMESPACE_URL,'studio10/'+targets['instagram']['id']+'/'+day))
    post=api('posts',body,key)
    return post['id']

def main():
    ROOT.mkdir(exist_ok=True)
    file=ROOT/'history.json'
    history=json.loads(file.read_text()) if file.exists() else []
    today=datetime.now(TZ).date()
    day=str(today)
    mode=os.getenv('MODO','previa')
    if mode not in ('previa','revisao','publicar'): raise ValueError('Modo inválido')
    # Separate preview runs from the real publishing experiment.
    if mode!='previa':
        history=[e for e in history if e.get('post')]
    if any(e['day']==day for e in history):
        print('Edição de hoje já processada.')
        return
    if mode!='previa':
        targets=accounts()
        sync(history,targets,today)
    topic,scores=choose(history)
    try:
        title,scenes=write_script(topic,history,day)
    except (OSError,ValueError,KeyError,TypeError,IndexError) as error:
        from pilotos import PILOTOS
        print('::warning::Usando roteiro de reserva.',type(error).__name__)
        scenes=PILOTOS[NICHES.index(topic)].split('|')
        title=scenes[0]
        if any(e['title']==title for e in history):
            raise RuntimeError('Reserva já usada. Verifique o GitHub Models.') from error
    path=ROOT/(day+'.mp4')
    (ROOT/'roteiro.txt').write_text('\n\n'.join([topic,title]+scenes))
    render(topic,scenes,path)
    record=dict(day=day,topic=topic,title=title,stats={})
    if mode!='previa':
        record['post']=deliver(path,targets,title,mode,day)
    history.append(record)
    temp=file.with_suffix('.tmp')
    temp.write_text(json.dumps(history[-120:],ensure_ascii=False))
    temp.replace(file)
    print('Edição gerada:',topic,mode)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:
            print('## Estúdio 10 ·',day,'·',topic,'\n\nModo',mode,'\n\n|Nicho|Vídeos medidos nos últimos 40|Índice|\n|---|---:|---:|',file=f)
            for n in sorted(scores,key=scores.get,reverse=True):
                count=sum(1 for e in history[:-1][-40:] if e['topic']==n and e['stats'])
                print('|',n,'|',count,'|',round(scores[n],3) if count else '—','|',file=f)

if __name__=='__main__': main()
