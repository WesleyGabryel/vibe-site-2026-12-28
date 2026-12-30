import os, json, math, statistics, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
from render import render

NICHES=["Humor CLT e cotidiano","Educação financeira","Games e cultura gamer","Memes e internet","Opinião sobre tendências","IA e tecnologia","Curiosidades e mistérios","Humor de relacionamento","Histórias e reviravoltas","Motivação prática"]
NETWORKS=('instagram','tiktok')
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
        matches=[a for a in rows if a['platform']==p and a.get('isActive',True)
                 and str(a.get('username','')).lstrip('@').casefold()=='girosoltooficial']
        if not matches and p=='tiktok':
            print('TikTok ainda não confirmado; publicar só no Instagram.')
            continue
        if len(matches)!=1: raise ValueError('Conecte exatamente uma conta @girosoltooficial de '+p)
        a=matches[0].copy()
        a['id']=a.get('id') or a.get('_id')
        if not a['id']: raise ValueError('Conta sem ID')
        if isinstance(a.get('profileId'),dict): a['profileId']=a['profileId'].get('id') or a['profileId'].get('_id')
        targets[p]=a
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

def choose(history,exclude=()):
    history=[e for e in history if e['topic'] in NICHES]
    recent=history[-40:]
    baseline={p:statistics.mean([e['stats'][p] for e in recent if p in e['stats']] or [0]) for p in NETWORKS}
    values={n:[] for n in NICHES}
    for e in recent:
        if set(e['stats']).intersection(NETWORKS):
            values[e['topic']].append(statistics.mean((1+s)/(1+baseline[p]) for p,s in e['stats'].items() if p in NETWORKS))
    scores={n:(sum(xs)+2)/(len(xs)+2) for n,xs in values.items()}
    last={n:max((i for i,e in enumerate(history) if e['topic']==n),default=-1) for n in NICHES}
    if -1 in last.values() or len(history)%4==0 or not any(values.values()):
        return min((n for n in NICHES if n not in exclude),key=last.get),scores
    eligible=[n for n in NICHES if n not in exclude and n!=history[-1]['topic']] or [n for n in NICHES if n not in exclude]
    return max(eligible,key=lambda n:(scores[n],-last[n])),scores

def write_script(topic,history,day):
    scripts=json.loads(Path('roteiros.json').read_text())
    if len(scripts)!=len(NICHES): raise ValueError('Banco incompleto')
    scenes=scripts[NICHES.index(topic)]
    if not (isinstance(scenes,list) and 6<=len(scenes)<=9 and
            all(isinstance(s,str) and 3<len(s)<=105 and max(map(len,s.split()),default=99)<24 for s in scenes)):
        raise ValueError('Cenas inválidas')
    if any(e['title']==scenes[0] for e in history):
        raise ValueError('Aguardando roteiro novo')
    return scenes[0],scenes

def deliver(path,targets,title,mode,day):
    data=path.read_bytes()
    upload=api('media/uploads',dict(filename=path.name,contentType='video/mp4',size=len(data)))
    if not upload['uploadUrl'].startswith('https://'): raise ValueError('URL inválida')
    with urlopen(Request(upload['uploadUrl'],data,{'Content-Type':'video/mp4'},method='PUT'),timeout=180): pass
    ready=api('media/uploads/'+upload['id']+'/complete',{})
    if ready.get('status')!='completed': raise ValueError('Upload incompleto')
    options={'instagram':{},'tiktok':dict(draft=True)}
    body=dict(content=title+' • Corte original com narração sintética. #GiroSolto #'+(''.join(title.split()[:2]).isalnum() and ''.join(title.split()[:2]) or 'Humor'),mediaItems=[dict(type='video',url=ready['url'])],
              platforms=[dict(platform=p,accountId=targets[p]['id'],platformOptions=options[p]) for p in targets])
    body['isDraft' if mode=='revisao' else 'publishNow']=True
    key=str(uuid.uuid5(uuid.NAMESPACE_URL,'studio10/'+targets['instagram']['id']+'/'+day))
    post=api('posts',body,key)
    return post.get('id') or post.get('_id') or post['post'].get('id') or post['post']['_id']

def main():
    ROOT.mkdir(exist_ok=True)
    file=ROOT/'history.json'
    history=json.loads(file.read_text()) if file.exists() else []
    today=datetime.now(TZ).date()
    day=str(today)
    mode=os.getenv('MODO','previa')
    if mode not in ('previa','revisao','publicar','validar'): raise ValueError('Modo inválido')
    if mode=='validar':
        targets=accounts()
        print('Contas autorizadas: '+', '.join(sorted(targets)))
        return
    count=int(os.getenv('QUANTIDADE','5'))
    if not 1<=count<=5: raise ValueError('Quantidade deve ser de 1 a 5')
    # Separate preview runs from the real publishing experiment.
    if mode!='previa':
        history=[e for e in history if e.get('post')]
    finished=[e for e in history if e['day']==day]
    if len(finished)>=count:
        print('Edição de hoje já processada.')
        return
    if mode!='previa':
        targets=accounts()
        try:
            sync(history,targets,today)
        except HTTPError as error:
            if error.code not in (402,403,404,429): raise
            print('::warning::Métricas indisponíveis neste plano; usando o histórico existente.')
    for slot in range(len(finished),count):
        used={e['topic'] for e in history if e['day']==day}
        candidates=set(NICHES)-used
        while candidates:
            topic,scores=choose(history,set(NICHES)-candidates)
            try:
                title,scenes=write_script(topic,history,day)
                break
            except (OSError,ValueError,KeyError,TypeError,IndexError):
                candidates.remove(topic)
        else:
            print('::warning::Não há mais roteiros inéditos; não republicando vídeos.')
            break
        path=ROOT/(day+'-'+str(slot+1)+'.mp4')
        (ROOT/(day+'-'+str(slot+1)+'.txt')).write_text('\n\n'.join([topic,title]+scenes))
        render(topic,scenes,path)
        record=dict(day=day,slot=slot+1,topic=topic,title=title,stats={})
        if mode!='previa':
            record['post']=deliver(path,targets,title,mode,day+'-'+str(slot+1))
        history.append(record)
        temp=file.with_suffix('.tmp')
        temp.write_text(json.dumps(history[-180:],ensure_ascii=False))
        temp.replace(file)
        print('Edição gerada:',topic,mode)
        if os.getenv('GITHUB_STEP_SUMMARY'):
            with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:
                print('### Giro Solto · '+day+' · '+topic+' · '+mode,file=f)
                print('| Nicho | Índice |\n|---|---:|',file=f)
                for n in sorted(scores,key=scores.get,reverse=True):
                    measured=sum(1 for e in history[-40:] if e['topic']==n and e['stats'])
                    print('|',n,'|',round(scores[n],3) if measured else 'Sem dados','|',file=f)

if __name__=='__main__': main()
