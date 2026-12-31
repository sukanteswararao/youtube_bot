"""One approved extra. Does not advance any serial or regular calendar."""
import json
import os
import subprocess as sp
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import bot
import media
from channel_rules import check_scene, review_metadata
from social import Reels

HERE=Path(__file__).resolve().parent
STAGE=HERE/'egg_stage.cjs'
OUT=HERE.parent/'telugu_output'/'egg-release'
MOVIE=OUT/'egg.mp4'
RECEIPT=HERE/'egg_20261231.json'
DUE=datetime(2026,12,31,18,30,tzinfo=bot.IST)
TITLE='మునిగిన గుడ్డు ఉప్పు నీళ్లలో ఎలా తేలింది?'
INFO=review_metadata(dict(title=TITLE,description=(
    'ఒకే గుడ్డు రెండు గ్లాసుల్లో రెండు రకాలుగా ప్రవర్తించింది. కారణం నీళ్ల సాంద్రత!\n\n'
    'మామూలు నీళ్లలో మునిగిన గుడ్డు, తగినంత ఉప్పు కరిగించిన నీళ్లలో ఎందుకు తేలుతుందో ఈ చిన్న ప్రయోగంలో చూడండి. '
    'మీరు కూడా ఈ ప్రయోగం చేసి చూశారా? కామెంట్‌లో చెప్పండి.\n\n'
    '#Shorts #TeluguFacts #ScienceInTelugu #ఉప్పునీళ్లు #ScienceExperiment'),
    tags=['Telugu science','egg floating in salt water','తెలుగు ప్రయోగాలు','సాంద్రత','buoyancy'],
    categoryId='27',defaultLanguage='te',defaultAudioLanguage='te'),True)


def episode():
    raw=sp.check_output(['node','-e', "const a=require(process.argv[1]);console.log(JSON.stringify([a.scriptLines,a.phrases]))",str(STAGE)])
    lines,cues=json.loads(raw)
    edges=[0,2,4,6,8,10,12,15,17,19]
    actions=['drop','float','compare','pour','stir','dissolve','push','reveal','ask']
    rows=[]
    if len(lines)!=9 or len(cues)!=19:
        raise ValueError('Incomplete egg sequence')
    for i,text in enumerate(lines):
        start=cues[edges[i]][0]
        end=cues[edges[i+1]][0] if i<8 else 31.6
        caps=[dict(text=cues[j][1].replace('*',''),end=((cues[j+1][0] if j+1<len(cues) else end)-start)/(end-start))
              for j in range(edges[i],edges[i+1])]
        if not 5<=len(text.split())<=8:
            raise ValueError('Unexpected clause length')
        rows.append(dict(line=['lab','n','detail' if i in (5,6) else 'wide','curious',text],
                         action=actions[i],caps=caps,start=start,end=end))
    return check_scene(dict(kind='factual',rows=rows))


def render():
    OUT.mkdir(parents=True,exist_ok=True)
    ep=episode()
    media.audio(ep,OUT)
    check_scene(ep)
    frames=sum(row['frames'] for row in ep['rows'])
    plan=OUT/'plan.json'
    plan.write_text(json.dumps(ep), encoding='utf8')
    with sp.Popen(['node',str(STAGE),str(plan)],stdout=sp.PIPE) as source:
        try:
            sp.run(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate',str(media.FPS),
                '-vcodec','mjpeg','-i','pipe:0','-i',str(OUT/'voice.wav'),'-c:v','libx264',
                '-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-af','loudnorm=I=-16:TP=-1.5:LRA=9',
                '-c:a','aac','-ar','48000','-b:a','160k','-movflags','+faststart',str(MOVIE)],
                stdin=source.stdout,check=True)
        finally:
            source.stdout.close()
        if source.wait()!=0:
            raise RuntimeError('Incomplete animation')
    media.verify(media.probe_file(MOVIE),frames)
    import numpy as np
    raw=sp.check_output(['ffmpeg','-v','error','-i',str(MOVIE),'-ac','1','-ar',str(media.RATE),'-f','f32le','-'])
    samples=np.frombuffer(raw,dtype='<f4')
    offset=0
    for row in ep['rows']:
        end=offset+row['frames']*media.STEP
        if not .005 < np.sqrt(np.mean(samples[offset:end]**2)) < .55:
            raise ValueError('Decoded audio failed speech check')
        offset=end
    print('Egg Short ready: 9 verified voice sections and 19 caption groups.',frames,'frames')


def require_main():
    if (os.getenv('GITHUB_ACTIONS')!='true' or os.getenv('GITHUB_EVENT_NAME')!='workflow_dispatch'
            or os.getenv('GITHUB_REF')!='refs/heads/main' or os.getenv('GITHUB_REPOSITORY')!='sukanteswararao/youtube_bot'
            or os.getenv('DIRECT_PUBLISH_ENABLED')!='true' or os.getenv('POST_TARGETS')!='youtube,instagram'):
        raise RuntimeError('Main branch and both authorized targets required')


def save(data):
    RECEIPT.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    for args in (['add','--',str(RECEIPT)],['commit','-m','Track egg experiment release [skip ci]','--',str(RECEIPT)],
                 ['pull','--rebase','origin','main'],['push','origin','HEAD:main']):
        sp.run(['git',*args],cwd=HERE.parent,check=True)


def now():
    return datetime.now(bot.IST)


def schedule():
    require_main()
    if RECEIPT.exists() or not DUE-timedelta(hours=6)<now()<DUE-timedelta(minutes=5):
        raise RuntimeError('Already reserved or outside the approved date and preparation window')
    if not MOVIE.is_file() or MOVIE.stat().st_size<100000:
        raise ValueError('No completed render')
    yt=bot.youtube()
    ig=Reels()
    for item in ig.api('GET',ig.user+'/media',params={'fields':'caption','limit':20}).get('data',[]):
        if (item.get('caption') or '').startswith(TITLE):
            raise RuntimeError('Egg Reel already exists')
    container=ig.prepare(MOVIE,INFO)
    from googleapiclient.http import MediaFileUpload
    when=DUE.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    state=dict(due=when,container=container,phase='reserved')
    save(state)
    if now()>=DUE-timedelta(minutes=2):
        raise RuntimeError('Insufficient lead time')
    status=dict(privacyStatus='private',publishAt=when,selfDeclaredMadeForKids=False,containsSyntheticMedia=True)
    req=yt.videos().insert(part='snippet,status',body=dict(snippet=INFO,status=status),
        media_body=MediaFileUpload(str(MOVIE),mimetype='video/mp4',chunksize=8*1024*1024,resumable=True))
    response=None
    while response is None:
        _,response=req.next_chunk(num_retries=3)
    state.update(youtube=response['id'],phase='youtube_received')
    save(state)
    current=yt.videos().list(part='status',id=response['id']).execute()['items'][0]['status']
    if current.get('privacyStatus')!='private' or datetime.fromisoformat(current.get('publishAt','').replace('Z','+00:00'))!=DUE:
        raise RuntimeError('Verify YouTube schedule manually before resuming')
    state.update(phase='scheduled')
    save(state)
    print('YouTube scheduled:',response['id'],when,'Instagram container ready',flush=True)


def release():
    require_main()
    state=json.loads(RECEIPT.read_text(encoding='utf8'))
    if state['phase']!='scheduled' or not state.get('youtube') or state.get('instagram'):
        raise RuntimeError('Not awaiting Instagram')
    ig=Reels()
    status=ig.api('GET',state['container'],params={'fields':'status_code'})['status_code']
    if status!='FINISHED':
        raise RuntimeError('Check existing container before retrying')
    delay=(DUE-now()).total_seconds()
    if delay>120 or delay < -300:
        raise RuntimeError('Outside the release window')
    time.sleep(max(0,delay))
    if not DUE<=now()<DUE+timedelta(minutes=5):
        raise RuntimeError('Outside target slot')
    state.update(instagram=ig.publish(state['container']),phase='published')
    save(state)
    print('Instagram media ID',state['instagram'])


if __name__=='__main__':
    {'render':render,'schedule':schedule,'release':release}[sys.argv[1]]()

