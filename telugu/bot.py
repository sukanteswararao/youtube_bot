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
from stories import HERE, create, validate, metadata, special_story, special_source, standalone, next_visual_title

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
    active=[item for item in [state.get('custom_current'),*state.get('custom_paused',[])] if item]
    if len({item['key'] for item in active})!=len(active):
        raise ValueError('Duplicate active custom story')
    for custom in active:
        story=validate(custom['story'])
        if not re.fullmatch(r'[a-f0-9]{64}',custom['key']) or custom['index'] not in range(len(story['parts'])):
            raise ValueError('Invalid custom story progress')
        if custom['key'] in state.get('specials',[]):
            raise ValueError('Completed custom story is still active')
    filler=state.get('filler_current')
    if filler and (validate(filler['story'])['kind'] not in ('special','factual') or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',filler['key'])):
        raise ValueError('Invalid standalone story progress')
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
    # Stable Studio identity survives future changes to the public handle.
    if len(mine)!=1 or mine[0]['id']!='UCgT5yWxr8vuWoQLSJkF2zEw':
        raise RuntimeError('YouTube authorization is not for @telugukathadeepam')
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


def complete(state, story, i, day, video, media_id, special_key=None, filler_key=None):
    if special_key:
        custom=state.get('custom_current')
        if not custom or custom['key']!=special_key or custom['index']!=i:
            raise RuntimeError('Custom story receipt does not match the active episode')
    if filler_key and (not state.get('filler_current') or state['filler_current']['key']!=filler_key):
        raise RuntimeError('Standalone receipt does not match the active story')
    receipt_key=f'filler:{filler_key}' if filler_key else (f'custom:{special_key}:{i}' if special_key else f"serial:{state['series']}:{i}")
    if any(r['key']==receipt_key for r in state.get('receipts',[])):
        raise RuntimeError('Duplicate publication receipt')
    state['recent']=(state.get('recent',[])+[dict(youtube=video,instagram=media_id)])[-6:]
    state.setdefault('receipts',[]).append(dict(day=day,youtube=video,instagram=media_id,
        key=receipt_key,extra=bool((state.get('pending') or {}).get('extra'))))
    state['last_regular_day']=state.get('last_regular_day',state['last_day']) if state['receipts'][-1]['extra'] else day
    state.update(pending=None,last_day=day,last_video=video,last_reel=media_id)
    if filler_key:
        if story.get('visual_title'):
            state['receipts'][-1]['visual_title']=story['visual_title']
        state.setdefault('filler_titles',[]).append(story['title'])
        if story['kind']=='factual' and story['source'] not in state.setdefault('sources',[]):
            state['sources'].append(story['source'])
        state['filler_current']=None
    elif special_key:
        if i+1<len(story['parts']):
            custom['index']=i+1
            custom['last_part_day']=day
        else:
            state.setdefault('specials',[]).append(special_key)
            paused=state.get('custom_paused',[])
            state['custom_current']=paused.pop() if paused else None
    else:
        state['regular_last_part_day']=day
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
    filler_key=pending.get('filler')
    if filler_key:
        filler=state.get('filler_current')
        if not filler or filler['key']!=filler_key:
            raise RuntimeError('Pending receipt does not match the standalone story')
        story=validate(filler['story'])
        i=0
        key=f'filler:{filler_key}'
    elif special_key:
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
        any(r['key']==key for r in state.get('receipts',[])) or
        (state['last_day'] and (pending['day']<state['last_day'] or
         (pending['day']==state['last_day'] and regular_posted(state,pending['day']) and not (special_key and i==0 and pending.get('extra')))))):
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
    complete(state,story,i,day,video,None,special_key,filler_key)
    print('Recovered verified public YouTube receipt',video,'without uploading again.')


def part_due(day, previous, count, regular_slot=False):
    """Keep two days between parts, including after an immediate first part."""
    if not previous:
        return True
    gap=2 if regular_slot or count>=6 else 1
    return (datetime.fromisoformat(day)-datetime.fromisoformat(previous)).days>=gap


def audience_interests(state,reels,service):
    # Use coarse categories from the official India popularity chart; never
    # download, transcribe or copy other creators' videos. Chart is not Shorts-only.
    topics=audience(state,reels)
    labels={'1':'సినిమా తరహా కథనం','15':'జంతువులు','17':'క్రీడలు','19':'ప్రయాణం','22':'రోజువారీ జీవితం',
            '23':'హాస్యం','24':'వినోదం','26':'సృజనాత్మకత','27':'విద్య','28':'విజ్ఞానం','29':'సామాజిక సేవ'}
    try:
        from collections import Counter
        result=service.videos().list(part='snippet',chart='mostPopular',regionCode='IN',maxResults=25).execute()
        counts=Counter(labels.get(str(item.get('snippet',{}).get('categoryId'))) for item in result.get('items',[]))
        topics += [label for label,_ in counts.most_common() if label][:2]
        print('Regional YouTube topic categories checked; no third-party clips copied.')
    except Exception:
        print('Regional chart unavailable; continuing planned topic rotation.')
    return list(dict.fromkeys(topics))[:4]


def regular_posted(state, day):
    return state.get('last_regular_day',state['last_day'])==day


def regular_date(day):
    # Count IST calendar days across month and year boundaries.
    return (datetime.fromisoformat(day)-datetime(2026,12,31)).days % 2 == 0


def publish(state, day, special_only=False, regular_slot=False):
    if state['pending']:
        recover_youtube_only(state)
    custom=state.get('custom_current')
    # Migrate dates from a legacy ledger before a new custom or filler can
    # change last_day. Previous episodes must retain their original cadence.
    if state['index'] and 'regular_last_part_day' not in state:
        state['regular_last_part_day']=next((r['day'] for r in reversed(state.get('receipts',[]))
            if r['key']==f"serial:{state['series']}:{state['index']-1}"),state['last_day'])
    if custom and custom['index'] and 'last_part_day' not in custom:
        custom['last_part_day']=next((r['day'] for r in reversed(state.get('receipts',[]))
            if r['key']==f"custom:{custom['key']}:{custom['index']-1}"),state['last_day'])
    # A committed new submission can get an immediate first episode, even on
    # a day already published. Existing serials are frozen and resumed later.
    special=special_source(state) if special_only or not custom else None
    # Retry a saved first episode after a pre-publication failure. The receipt
    # guard prevents duplicate uploads when today's scheduled Short exists.
    retry_custom=bool(special_only and not special and custom and custom['index']==0
        and not any(r['key']==f"custom:{custom['key']}:0" for r in state.get('receipts',[])))
    if special_only and not special and not retry_custom:
        print('No new custom story queued.')
        return
    if state['last_day'] and day<state['last_day']:
        raise RuntimeError('Cannot publish out of calendar order')
    extra=bool(special_only and (special or retry_custom))
    if not extra and (regular_posted(state,day) or (not regular_slot and state['last_day']==day)):
        print('Already published today; no second scheduled or manual daily upload.')
        return
    mode=os.getenv('POST_TARGETS','youtube,instagram')
    if mode not in ('youtube','youtube,instagram'):
        raise ValueError('Invalid POST_TARGETS')
    reels=Reels() if mode=='youtube,instagram' else None
    service=youtube()
    if special:
        fresh=dict(key=special[0],story=special_story(special[1]),index=0)
        if custom:
            state.setdefault('custom_paused',[]).append(custom)
        custom=fresh
        state['custom_current']=fresh
        checkpoint(state)
    special_key=filler_key=None
    # A saved script always wins over a fresh draw, including on a later retry.
    filler=state.get('filler_current')
    visual_title=next_visual_title(state) if regular_slot and not custom and not filler else None
    if custom and part_due(day,custom.get('last_part_day') or (state['last_day'] if custom['index'] else None),len(custom['story']['parts']),regular_slot):
        story=validate(custom['story'])
        i=custom['index']
        special_key=custom['key']
    elif filler or visual_title or custom or (state['index'] and not part_due(day,state.get('regular_last_part_day',state['last_day']),len(state['current']['parts']))):
        # Fill the gap with a separate complete original story, not a repeat
        # or an early episode. Save its script before any publication.
        if not filler:
            if visual_title:
                script=standalone(state,day,visual_title=visual_title)
            else:
                script=standalone(dict(state,themes=audience_interests(state,reels,service)),day)
            filler=dict(key=day,story=script)
            state['filler_current']=filler
            checkpoint(state)
        story=validate(filler['story'])
        i=0
        filler_key=filler['key']
    else:
        if not state['current']:
            state['current']=create(dict(state,themes=audience_interests(state,reels,service)))
            checkpoint(state)
        story=validate(state['current'],state['titles'])
        i=state['index']
    from channel_rules import review_metadata
    info=review_metadata(metadata(story,i), story['kind'] in ('factual','real'))
    movie=render(story,i)
    # Process privately, then reserve both public operations.
    container=reels.prepare(movie,info) if reels else None
    key=f'filler:{filler_key}' if filler_key else (f'custom:{special_key}:{i}' if special_key else f"serial:{state['series']}:{i}")
    state['pending']=dict(day=day,part=i+1,title=info['title'],container=container,
                          youtube=None,instagram=None,targets=mode.split(','),
                          key=key,special=special_key,filler=filler_key,extra=extra)
    checkpoint(state)
    video=upload(service,movie,info)
    state['pending']['youtube']=video
    checkpoint(state)
    media_id=reels.publish(container) if reels else None
    state['pending']['instagram']=media_id
    checkpoint(state)
    complete(state,story,i,day,video,media_id,special_key,filler_key)


def main():
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group(required=True)
    for key in ['preview','render','publish']:
        mode.add_argument('--'+key,action='store_true')
    mode.add_argument('--render-example', choices=('village_farmer','title_theme'), help='Render a bundled original story or title/theme brief without publishing or changing the queue')
    mode.add_argument('--record-external',metavar='YOUTUBE_VIDEO_ID')
    mode.add_argument('--verify-youtube',action='store_true',help='Check the authorized channel without uploading')
    mode.add_argument('--verify-instagram',action='store_true',help='Check the authorized professional Instagram account without publishing')
    parser.add_argument('--special-only',action='store_true')
    args=parser.parse_args()
    if (args.preview or args.render or args.render_example) and os.getenv('GITHUB_ACTIONS')!='true':
        raise RuntimeError('Cloud-only media generation: open the GitHub Actions workflow instead.')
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
        print('YouTube authorization verified for @telugukathadeepam. No upload attempted.')
        return
    if args.verify_instagram:
        reels=Reels()
        quota=reels.api('GET',reels.user+'/content_publishing_limit',params={'fields':'quota_usage,config'})
        if not quota.get('data'):
            raise RuntimeError('Instagram publishing quota could not be verified')
        print('Instagram @telugukathadeepam authorization and publishing quota verified. No upload attempted.')
        for item in quota['data']:
            print('Publishing quota usage:',item.get('quota_usage'),'Limit:',item.get('config',{}).get('quota_total'))
        return
    if args.record_external:
        return record_external(state,args.record_external)
    now=datetime.now(IST)
    day=now.date().isoformat()
    if not args.special_only and (not regular_date(day) or (now.hour,now.minute)<(18,30)):
        print('Outside the publishing window. Regular uploads run every other day at 18:30 IST.')
        return
    publish(state,day,special_only=args.special_only,regular_slot=not args.special_only)


if __name__=='__main__':
    main()
