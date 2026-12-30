"""Official YouTube uploader: only Turma do Pingo; no credentials in files/logs."""
import os, json, sys, hashlib
from pathlib import Path
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError

CHANNEL='UCQKOIkxdbj-xZjy54-t0vwQ'
API='https://www.googleapis.com/youtube/v3/'
def call(url, token=None, body=None, headers=None, method=None):
    h=dict(headers or {})
    if token: h['Authorization']='Bearer '+token
    return urlopen(Request(url,data=body,headers=h,method=method),timeout=180)
def get(path, token, params):
    with call(API+path+'?'+urlencode(params),token) as r:
        return json.load(r)
def main():
    names=('YOUTUBE_CLIENT_ID','YOUTUBE_CLIENT_SECRET','YOUTUBE_REFRESH_TOKEN')
    values=[os.getenv(n,'') for n in names]
    if not any(values):
        print('YouTube OAuth ainda não configurado; episódio mantido nos artefatos.')
        return
    if not all(values): raise RuntimeError('Credenciais OAuth incompletas')
    data=urlencode(dict(client_id=values[0],client_secret=values[1],refresh_token=values[2],grant_type='refresh_token')).encode()
    with call('https://oauth2.googleapis.com/token',body=data,headers={'Content-Type':'application/x-www-form-urlencoded'}) as r:
        token=json.load(r)['access_token']
    ch=get('channels',token,dict(part='id,contentDetails',mine='true'))['items']
    if len(ch)!=1 or ch[0]['id']!=CHANNEL:raise RuntimeError('Conta incorreta: upload cancelado')
    uploads=ch[0]['contentDetails']['relatedPlaylists']['uploads']
    ids=[x['contentDetails']['videoId'] for x in get('playlistItems',token,dict(part='contentDetails',playlistId=uploads,maxResults=50))['items']]
    tag='pingo-'+str(datetime.now(timezone(timedelta(hours=-4))).date())+'-'+os.environ['TEMA']
    if ids:
        videos=get('videos',token,dict(part='snippet,status',id=','.join(ids)))['items']
        for v in videos:
            if tag in v.get('snippet',{}).get('tags',[]):
                print('Episódio já existe (sem duplicar):',v['id'],v['status']['privacyStatus'])
                return
    meta=json.loads(Path('episodio.json').read_text())
    meta['snippet']['tags']=['Turma Pingo','animação infantil','cores','3D',tag]
    meta['status'].update(privacyStatus='public' if os.getenv('YOUTUBE_PUBLICAR')=='SIM' else 'private',selfDeclaredMadeForKids=True)
    size=Path('Pingo.mp4').stat().st_size
    data=json.dumps(meta,ensure_ascii=False).encode('utf-8')
    with call('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',token,data,{'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Length':str(size),'X-Upload-Content-Type':'video/mp4'}) as r:
        uri=r.headers['Location']
    u=urlparse(uri)
    if u.scheme!='https' or u.hostname!='www.googleapis.com':raise RuntimeError('Destino de upload inválido')
    with call(uri,token,Path('Pingo.mp4').read_bytes(),{'Content-Type':'video/mp4','Content-Length':str(size)},'PUT') as r:
        receipt=json.load(r)
    if receipt['snippet']['channelId']!=CHANNEL:raise RuntimeError('Canal inesperado')
    status=receipt['status']['privacyStatus']
    print('Recebido pelo YouTube:',receipt['id'],status)
    with open(os.getenv('GITHUB_STEP_SUMMARY','youtube-status.txt'),'a') as f:
        f.write('YouTube: https://www.youtube.com/shorts/'+receipt['id']+' · visibilidade '+status+' (acompanhar processamento).\\n')
    if status!=meta['status']['privacyStatus']:raise RuntimeError('A plataforma não aplicou a visibilidade solicitada')

if __name__=='__main__':
    try:
        main()
    except HTTPError as e:
        print('YouTube API HTTP',e.code,file=sys.stderr)
        sys.exit(1)
