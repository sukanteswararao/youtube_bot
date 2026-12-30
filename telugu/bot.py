"""Run with --preview, --render or --publish. Only Actions can publish."""
import argparse
import json
import os
import re
from pathlib import Path
import subprocess
from datetime import datetime, timezone, timedelta

from media import preview, render
from social import Reels, audience
from stories import HERE, create, validate, metadata, special_story, special_source

ROOT = HERE.parent
STATE = ROOT/'telugu_state.json'
IST = timezone(timedelta(hours=5, minutes=30))


def initial():
    return dict(series=0, index=0, titles=[], sources=[], current=None,
                last_day=None, last_video=None, pending=None, custom_current=None)


def read_state():
    if not STATE.exists():
        return initial()
    state=json.loads(STATE.read_text(encoding='utf8'))
    if state['index'] not in range(6) or (state['index'] and not state['current']):
        raise ValueError('Invalid story progress')
    custom=state.get('custom_current')
    if custom:
        story=validate(custom['story'])
        if not re.fullmatch(r'[a-f0-9]{64}',custom['key']) or custom['index'] not in range(len(story['parts'])):
            raise ValueError('Invalid custom story progress')
        if custom['key'] in state.get('specials',[]):
            raise ValueError('Completed custom story is still active')
    return state


def checkpoint(state):
    temp = STATE.with_suffix('.tmp')
    temp.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    temp.replace(STATE)
    subprocess.run(['git','add','--',STATE.name],cwd=ROOT,check=True)
    diff=subprocess.run(['git','diff','--cached','--quiet','--',STATE.name],cwd=ROOT)
    if diff.returncode==0:
        return  # Already durably saved; git commit would fail on a no-op.
    if diff.returncode!=1:
        diff.check_returncode()
    for args in [['commit','-m','Telugu serial progress [skip ci]','--',STATE.name],
                 ['push','origin','HEAD:refs/heads/main']]:
        subprocess.run(['git',*args],cwd=ROOT,check=True)


def youtube():
    from googleapiclient.discovery import build
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    # Never unpickle credentials or read the public repository's token.
    creds=Credentials.from_authorized_user_info(json.loads(os.environ['YOUTUBE_TOKEN_JSON']))
    if creds.token_uri!='https://oauth2.googleapis.com/token':
        raise ValueError('Unexpected OAuth endpoint')
    if not creds.valid:
        creds.refresh(Request())
    service=build('youtube','v3',credentials=creds,cache_discovery=False)
    # Verify that the OAuth token belongs to the user's requested channel.
    mine=service.channels().list(part='id',mine=True).execute().get('items',[])
    expected=service.channels().list(part='id',forHandle='@dailystick22').execute().get('items',[])
    if len(mine)!=1 or len(expected)!=1 or mine[0]['id']!=expected[0]['id']:
        raise RuntimeError('YouTube authorization is not for @dailystick22')
    return service


def upload(service, media, snippet):
    from googleapiclient.http import MediaFileUpload
    request=service.videos().insert(part='snippet,status',
        body=dict(snippet=snippet,status=dict(privacyStatus='public',
                  selfDeclaredMadeForKids=False,containsSyntheticMedia=True)),
        media_body=MediaFileUpload(str(media),mimetype='video/mp4',resumable=True,
                                   chunksize=8*1024*1024))
    response=None
    while response is None:
        _,response=request.next_chunk(num_retries=3)
    if not response.get('id'):
        raise RuntimeError('No YouTube receipt')
    print('YouTube video ID',response['id'], 'Visibility',response.get('status',{}).get('privacyStatus'))
    if response.get('status',{}).get('privacyStatus')!='public':
        raise RuntimeError('YouTube did not confirm public visibility; inspect the logged video ID before retrying')
    return response['id']


def complete(state, story, i, day, video, media_id, special_key=None):
    if special_key:
        custom=state.get('custom_current')
        if not custom or custom['key']!=special_key or custom['index']!=i:
            raise RuntimeError('Custom story receipt does not match the active episode')
    state['recent']=(state.get('recent',[])+[dict(youtube=video,instagram=media_id)])[-6:]
    state.setdefault('receipts',[]).append(dict(day=day,youtube=video,instagram=media_id,
        key=f"custom:{special_key}:{i}" if special_key else f"serial:{state['series']}:{i}"))
    state.update(pending=None,last_day=day,last_video=video,last_reel=media_id)
    if special_key:
        if i+1<len(story['parts']):
            custom['index']=i+1
        else:
            state.setdefault('specials',[]).append(special_key)
            state['custom_current']=None
    else:
        state['index']=(i+1)%6
        if i==5:
            state['titles'].append(story['title'])
            if story['kind']=='real':
                state['sources'].append(story['source'])
            state.update(series=state['series']+1,current=None)
    checkpoint(state)


def record_external(state, video_id):
    """Import the next pilot episode after it is confirmed public on YouTube.

    This allows a deliberate transition from an existing Upload-Post queue to
    the native API without uploading any already-published episode again.
    """
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}',video_id):
        raise ValueError('Enter the 11-character YouTube video ID, not a URL')
    if any(r['youtube']==video_id for r in state.get('receipts',[])):
        print('Receipt already recorded.')
        return
    if state['pending'] or state['series']!=0:
        raise RuntimeError('Only import pilot episodes when no direct upload is pending')
    service=youtube()
    mine=service.channels().list(part='id',mine=True).execute()['items'][0]['id']
    items=service.videos().list(part='snippet,status',id=video_id).execute().get('items',[])
    story=validate(state['current'] or create(state))
    i=state['index']
    if len(items)!=1:
        raise RuntimeError('Video not found')
    item=items[0]
    snippet=item['snippet']
    if (snippet['channelId']!=mine or snippet['title']!=metadata(story,i)['title'] or
        item['status']['privacyStatus']!='public'):
        raise RuntimeError('Video must be the next pilot episode, public on the requested channel')
    day=datetime.fromisoformat(snippet['publishedAt'].replace('Z','+00:00')).astimezone(IST).date().isoformat()
    if state['last_day'] and day<state['last_day']:
        raise RuntimeError('Import receipts in chronological episode order')
    state['current']=story
    complete(state,story,i,day,video_id,None)


def recover_youtube_only(state):
    """Finalize a saved, verified YouTube receipt without posting again."""
    pending=state['pending']
    video=pending.get('youtube')
    if (pending.get('targets')!=['youtube'] or not isinstance(video,str) or
        not re.fullmatch(r'[A-Za-z0-9_-]{11}',video) or pending.get('instagram') or pending.get('container')):
        raise RuntimeError('Unconfirmed or multi-platform upload. Reconcile manually before retrying.')
    special_key=pending.get('special')
    if special_key:
        custom=state.get('custom_current')
        if not custom or custom['key']!=special_key:
            raise RuntimeError('Pending receipt does not match the custom story')
        story=validate(custom['story'])
        i=custom['index']
        key=f'custom:{special_key}:{i}'
    else:
        story=validate(state['current'],state['titles'])
        i=state['index']
        key=f"serial:{state['series']}:{i}"
    if (pending.get('key')!=key or pending.get('part')!=i+1 or
        pending.get('title')!=metadata(story,i)['title'] or
        (state['last_day'] and pending['day']<=state['last_day'])):
        raise RuntimeError('Pending receipt does not match the expected next episode')
    service=youtube()
    mine=service.channels().list(part='id',mine=True).execute()['items'][0]['id']
    items=service.videos().list(part='snippet,status',id=video).execute().get('items',[])
    if len(items)!=1:
        raise RuntimeError('Saved YouTube receipt not found; no upload attempted')
    item=items[0]
    snippet=item['snippet']
    day=datetime.fromisoformat(snippet['publishedAt'].replace('Z','+00:00')).astimezone(IST).date().isoformat()
    if (snippet['channelId']!=mine or snippet['title']!=pending['title'] or
        item['status']['privacyStatus']!='public' or day!=pending['day']):
        raise RuntimeError('Saved YouTube receipt did not match; no upload attempted')
    complete(state,story,i,day,video,None,special_key)
    print('Recovered verified public YouTube receipt',video,'without uploading again.')


def publish(state, day, special_only=False):
    if state['pending']:
        recover_youtube_only(state)
    if state['last_day'] and day<=state['last_day']:
        print('Already published today; any new custom story remains queued for the next day.')
        return
    custom=state.get('custom_current')
    # Keep a series consecutive. A new submission waits until the normal
    # serial finishes; an active custom serial also finishes before another.
    regular_active=bool(state['index'])
    special=None if custom or regular_active else special_source(state)
    if special_only and not custom and not special:
        if regular_active:
            print('Current serial is in progress. New stories wait until its final episode.')
            return
        print('No new custom story queued.')
        return
    mode=os.getenv('POST_TARGETS','youtube,instagram')
    if mode not in ('youtube','youtube,instagram'):
        raise ValueError('Invalid POST_TARGETS')
    reels=Reels() if mode=='youtube,instagram' else None
    service=youtube()
    if custom or special:
        if not custom:
            # Freeze the whole story in the ledger, so later days cannot
            # regenerate a different plot or character cast.
            custom=dict(key=special[0],story=special_story(special[1]),index=0)
            state['custom_current']=custom
            checkpoint(state)
        story=validate(custom['story'])
        i=custom['index']
        special_key=custom['key']
    else:
        if not state['current']:
            state['current']=create(dict(state,themes=audience(state,reels)))
            checkpoint(state)
        story=validate(state['current'],state['titles'])
        i=state['index']
        special_key=None
    info=metadata(story,i)
    movie=render(story,i)
    # Process privately, then reserve both public operations.
    container=reels.prepare(movie,info) if reels else None
    state['pending']=dict(day=day,part=i+1,title=info['title'],container=container,
                          youtube=None,instagram=None,targets=mode.split(','),
                          key=f"custom:{special_key}:{i}" if special_key else f"serial:{state['series']}:{i}",
                          special=special_key)
    checkpoint(state)
    video=upload(service,movie,info)
    state['pending']['youtube']=video
    checkpoint(state)
    media_id=reels.publish(container) if reels else None
    state['pending']['instagram']=media_id
    checkpoint(state)
    complete(state,story,i,day,video,media_id,special_key)


def main():
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group(required=True)
    for key in ['preview','render','publish']:
        mode.add_argument('--'+key,action='store_true')
    mode.add_argument('--render-example', choices=('village_farmer','title_theme'), help='Render a bundled original story or title/theme brief without publishing or changing the queue')
    mode.add_argument('--record-external',metavar='YOUTUBE_VIDEO_ID')
    mode.add_argument('--verify-youtube',action='store_true',help='Check the authorized channel without uploading')
    parser.add_argument('--special-only',action='store_true')
    args=parser.parse_args()
    if args.preview:
        return preview(voices=os.environ.get('GITHUB_ACTIONS')!='true')
    if args.render_example:
        if args.render_example=='title_theme':
            story=special_story((HERE/'examples'/'title_theme.txt').read_text(encoding='utf8'))
            output=ROOT/'telugu_output'
            output.mkdir(exist_ok=True)
            (output/'generated-story.json').write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
            print('Generated and validated',len(story['parts']),'connected Telugu episodes from title and theme.')
        else:
            story=validate(json.loads((HERE/'examples'/f'{args.render_example}.json').read_text(encoding='utf8')))
        return render(story,0)
    state=read_state()
    if args.render:
        custom=state.get('custom_current')
        if custom:
            return render(validate(custom['story']),custom['index'])
        special=special_source(state)
        if special:
            return render(special_story(special[1]),0)
        return render(validate(state['current'] or create(state)),state['index'])
    if os.getenv('GITHUB_ACTIONS')!='true' or os.getenv('GITHUB_REF')!='refs/heads/main':
        raise RuntimeError('Use the main branch Actions workflow for publishing')
    if args.verify_youtube:
        youtube()
        print('YouTube authorization verified for @dailystick22. No upload attempted.')
        return
    if args.record_external:
        return record_external(state,args.record_external)
    publish(state,datetime.now(IST).date().isoformat(),special_only=args.special_only)


if __name__=='__main__':
    main()
