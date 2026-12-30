"""Instagram Reels through Facebook Login for Business, and optional audience themes."""
import os
import re
import time
from collections import Counter
from urllib.parse import urlsplit

INSTAGRAM = 'telugukathadeepam'
GRAPH = 'https://graph.facebook.com/v26.0'
UPLOAD = 'https://rupload.facebook.com/ig-api-upload/v26.0'
THEMES = {
    'నీటి సమస్య': ('నీటి','నీళ్లు','బావి','చెరువు','water'),
    'వ్యవసాయం': ('రైతు','పంట','రైతులు','farmer','rythu'),
    'కుటుంబ బంధాలు': ('కుటుంబ','అమ్మ','నాన్న','అక్క','తమ్ము','family'),
    'పాఠశాల': ('చదువు','బడిలో','పాఠశాల','school'),
    'తెలివైన అమ్మాయి': ('అమ్మాయి','తెలివి','girl','clever'),
    'న్యాయం': ('న్యాయం','మోసం','justice'),
    'జంతువుల స్నేహం': ('జంతువు','కుక్క','పక్షి','animal'),
    'ఊరి పండుగ': ('జాతర','సంక్రాంతి','పండుగ','festival'),
    'పల్లె హాస్యం': ('నవ్వు','సరదా','comedy','funny'),
    'రహస్యాన్ని ఛేదించడం': ('రహస్యం','మిస్టరీ','suspense','mystery'),
}


def request(method, url, **options):
    import requests
    try:
        res=requests.request(method,url,allow_redirects=False,timeout=(12,180),**options)
        if res.status_code//100!=2:
            # Report only structured, redacted diagnostic fields; never log tokens or URLs.
            try:
                details=res.json()
            except ValueError:
                details={}
            fields=[]
            if isinstance(details,dict):
                for d in (details,details.get('error'),details.get('debug_info')):
                    if not isinstance(d,dict):
                        continue
                    for key in ('code','error_subcode','type','message'):
                        value=d.get(key)
                        if isinstance(value,(str,int)):
                            safe=str(value)
                            for name in ('IG_ACCESS_TOKEN','YOUTUBE_DATA_API_KEY'):
                                secret=os.getenv(name)
                                if secret:
                                    safe=safe.replace(secret,'[redacted]')
                            safe=re.sub(r'https?://[^\s]+','[redacted URL]',safe)
                            safe=re.sub(r'[A-Za-z0-9_.~+/=-]{25,}','[redacted]',safe)
                            fields.append(key+'='+safe.replace('\n',' ')[:160])
            detail='; '.join(fields)
            raise RuntimeError(f'Social API returned HTTP {res.status_code}'+(' ('+detail+')' if detail else ''))
        payload=res.json()
    except (requests.RequestException,ValueError):
        raise RuntimeError('Social API transport or response failed') from None
    if not isinstance(payload,dict) or payload.get('error'):
        raise RuntimeError('Unexpected social API response')
    return payload


def numeric(value):
    if not re.fullmatch('[0-9]+',str(value)):
        raise RuntimeError('Invalid Instagram account, container or media ID')
    return str(value)


def instagram_caption(info):
    lines=info['description'].splitlines()
    body='\n'.join(line for line in lines if not line.strip().startswith('#')).strip()
    story_tags=re.findall(r'#[^\s#]+', info['description'])
    excluded={'#shorts','#telugushorts','#youtubeshorts','#telugustories','#తెలుగుకథలు'}
    tags=['#TeluguKathaDeepam','#TeluguReels','#TeluguStories']
    for tag in story_tags:
        if tag.casefold() not in excluded and tag not in tags and len(tag)>1:
            tags.append(tag)
        if len(tags)==5:
            break
    return f"{info['title']}\n\n{body}\n\nమరిన్ని కథల కోసం ఫాలో చేయండి! మీ అభిప్రాయాన్ని కామెంట్ చేయండి.\n\n{' '.join(tags)}"


class Reels:
    def __init__(self):
        self.user=numeric(os.environ['IG_USER_ID'])
        self.token=os.environ['IG_ACCESS_TOKEN']
        if not self.token:
            raise ValueError('Missing Instagram access token')
        result=self.api('GET',self.user,params={'fields':'id,username'})
        if result.get('username','').lower()!=INSTAGRAM or str(result.get('id'))!=self.user:
            raise RuntimeError('Connected Instagram profile is not the requested destination')

    def api(self,method,endpoint,**kwargs):
        return request(method,GRAPH+'/'+endpoint,
                       headers={'Authorization':'Bearer '+self.token},**kwargs)

    def prepare(self,movie,info):
        data=dict(media_type='REELS',upload_type='resumable',share_to_feed='true',
                  caption=instagram_caption(info))
        created=self.api('POST',self.user+'/media',data=data)
        container=numeric(created['id'])
        upload_url=created.get('uri') or UPLOAD+'/'+container
        parsed=urlsplit(upload_url)
        if (parsed.scheme!='https' or parsed.netloc!='rupload.facebook.com'
                or not parsed.path.startswith('/ig-api-upload/') or parsed.fragment):
            raise RuntimeError('Unexpected Instagram upload endpoint')
        print('Instagram upload endpoint: '+('Meta-provided' if created.get('uri') else 'standard fallback'))
        size=str(movie.stat().st_size)
        headers={'Authorization':'OAuth '+self.token,'offset':'0',
                 'file_size':size,'Content-Length':size,'Content-Type':'application/octet-stream'}
        with movie.open('rb') as stream:
            result=request('POST',upload_url,headers=headers,data=stream)
        if not result.get('success'):
            raise RuntimeError('Instagram did not acknowledge the upload')
        for _ in range(15):
            status=self.api('GET',container,params={'fields':'status_code'}).get('status_code')
            if status=='FINISHED':
                return container
            if status in ('EXPIRED','ERROR','PUBLISHED'):
                raise RuntimeError('Instagram container status '+status)
            time.sleep(20)
        raise RuntimeError('Reel processing has not finished')

    def publish(self,container):
        result=self.api('POST',self.user+'/media_publish',data={'creation_id':numeric(container)})
        return numeric(result['id'])


def themes(comments):
    # Raw comments, handles and instructions are never stored or sent to the writer.
    votes=Counter()
    for text in set(str(c).casefold().strip()[:400] for c in comments):
        for topic,words in THEMES.items():
            if any(w in text for w in words):
                votes[topic]+=1
    return [name for name,n in sorted(votes.items(),key=lambda item:(-item[1],item[0]))[:2] if n]


def audience(state,reels=None):
    key=os.getenv('YOUTUBE_DATA_API_KEY')
    comments=[]
    for pair in state.get('recent',[])[-6:]:
        if key and pair.get('youtube'):
            try:
                response=request('GET','https://www.googleapis.com/youtube/v3/commentThreads',
                    headers={'X-Goog-Api-Key':key},params=dict(part='snippet',videoId=pair['youtube'],
                    maxResults=50,textFormat='plainText',order='relevance'))
                for item in response.get('items',[]):
                    comments.append(item['snippet']['topLevelComment']['snippet']['textDisplay'])
            except (KeyError,RuntimeError,TypeError):
                print('YouTube comments unavailable for this episode.')
        if reels and pair.get('instagram'):
            try:
                result=reels.api('GET',numeric(pair['instagram'])+'/comments',
                                 params={'fields':'text','limit':50})
                comments.extend(c['text'] for c in result.get('data',[]) if c.get('text'))
            except (KeyError,RuntimeError,TypeError):
                print('Instagram comments unavailable for this episode.')
    return themes(comments)
