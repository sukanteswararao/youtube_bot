"""Telugu voice tracks, amplitude-driven facial animation and vertical MP4."""
import asyncio
import json
import math
import os
import re
import unicodedata
from pathlib import Path
import shutil
import subprocess as sp
import tempfile
import wave

from stories import HERE, pilot, validate

FPS, RATE = 24, 24000
STEP = RATE // FPS
OUT = HERE.parent / "telugu_output"


from channel_rules import check_scene, groups, spoken_lines


def captions(text):
    return groups(text)


def closing(index, count):
    if index == count-1:
        return 'ఈ కథపై మీ అభిప్రాయం కామెంట్ చేయండి.\nమరిన్ని కథల కోసం సబ్‌స్క్రైబ్ చేసి ఫాలో అవ్వండి!'
    ordinal = ('రెండో','మూడో','నాలుగో','ఐదో','ఆరో','ఏడో','ఎనిమిదో','తొమ్మిదో','పదో',
               'పదకొండో','పన్నెండో','పదమూడో','పద్నాలుగో','పదిహేనో','పదహారో',
               'పదిహేడో','పద్దెనిమిదో','పంతొమ్మిదో','ఇరవయ్యో')[index]
    return f'{ordinal} భాగం కావాలంటే కామెంట్ చేయండి!\nమరిన్ని కథల కోసం సబ్‌స్క్రైబ్ చేసి ఫాలో అవ్వండి!'


def timeline(story, index):
    part = story['parts'][index]
    rows = [dict(line=line, caps=captions(line[-1]),
                 frames=round(max(2.4,len(line[-1].split())*.49)*FPS))
            for line in spoken_lines(story,part)]
    # Spoken invitation only. Keep all numbering off screen, including captions.
    end = [rows[-1]['line'][0], 'f', 'face', 'smile', closing(index,len(story['parts']))]
    rows.append(dict(line=end, caps=[dict(text='',end=1)], frames=6*FPS, outro=True))
    lines=[line for p in story['parts'] for line in p['lines']]
    combined=' '.join(line[-1] for line in lines)
    cast_context=dict(farm=any(line[0].startswith('farm') for line in lines),
        f_child=any(word in combined for word in ('చిన్నారి','బాలిక','చిట్టి','పాప')),
        m_child=any(word in combined for word in ('బాలుడు','చిన్నబ్బాయి')),
        m_elder=any(word in combined for word in ('తాత','వృద్ధుడు')),
        f_elder=any(word in combined for word in ('అవ్వ','అమ్మమ్మ','వృద్ధురాలు')))
    return check_scene(dict(title=story['title'], kind=story['kind'], part=index+1,
                name=part['title'], fps=FPS, rows=rows, cast_context=cast_context))


def preview(voices=False):
    import base64
    import hashlib
    s = validate(pilot())
    data = [timeline(s,i) for i in range(6)]
    OUT.mkdir(exist_ok=True)
    for i,ep in enumerate(data):
        cache=OUT/'audio'/str(i)
        for j,row in enumerate(ep['rows']):
            clip=cache/f'{j}.mp3'
            stamp=cache/f'{j}.sig'
            sig=hashlib.sha256(json.dumps(row['line']).encode()).hexdigest()
            valid=clip.is_file() and stamp.is_file() and stamp.read_text()==sig and clip.stat().st_size>2400
            if voices and not valid:
                cache.mkdir(parents=True,exist_ok=True)
                speech(row['line'],clip)
                stamp.write_text(sig)
                valid=True
            if valid:
                row['track']='data:audio/mpeg;base64,'+base64.b64encode(clip.read_bytes()).decode('ascii')
    html = (HERE/'preview.html').read_text(encoding='utf8')
    html = html.replace('/* STAGE */',(HERE/'stage.js').read_text(encoding='utf8'))
    html = html.replace('/* SERIES */',json.dumps(data,ensure_ascii=False))
    OUT.mkdir(exist_ok=True)
    (OUT/'Telugu-Preview.html').write_text(html,encoding='utf8')
    for ep in data:
        (OUT/f"part-{ep['part']}.json").write_text(json.dumps(ep),encoding='utf8')


def speech(row, path):
    speaker, text = row[1], unicodedata.normalize('NFC',row[-1]).strip()
    # Never strip marks, vowel length, conjuncts or aspiration; only normalize
    # whitespace and suspense punctuation. Reject accidental Romanized speech.
    if not re.fullmatch(r'[ఁ-౿\s\u200c\u200d.,!?…“”‘’\-–—]+',text) or re.search(r'[0-9౦-౯]',text):
        raise ValueError('Narration must use native Telugu letters and spoken numbers')
    text=text.replace('…','...')
    if not text.endswith(('.', '?', '!')):
        text+='.'
    key = os.getenv('ELEVEN_API_KEY')
    if key and os.getenv('TELUGU_VOICE_ENGINE')=='elevenlabs':
        import requests
        defaults = dict(f='EXAVITQu4vr4xnSDxMaL',m='pNInz6obpgDQGcFmaJgB',n='JBFqnCBsd6RMkjVDRZzb')
        voice = os.getenv('VOICE_'+speaker.upper()) or defaults[speaker]
        try:
            response = requests.post('https://api.elevenlabs.io/v1/text-to-speech/'+voice,
                headers={'xi-api-key':key,'Accept':'audio/mpeg'},timeout=75,
                json=dict(text=text,model_id='eleven_v3',language_code='te'))
            response.raise_for_status()
            if response.content and 'audio' in response.headers.get('Content-Type',''):
                path.write_bytes(response.content)
                return
        except requests.RequestException:
            pass
        print('Voice service unavailable. Using Telugu neural speech.')
    import edge_tts
    name = 'te-IN-ShrutiNeural' if speaker=='f' else 'te-IN-MohanNeural'
    pitch = {'f':'+2Hz','m':'-4Hz','n':'+1Hz'}[speaker]
    import time
    for attempt in range(3):
        try:
            talk = edge_tts.Communicate(text, name, pitch=pitch,
                rate={'m':'-4%','f':'-3%','n':'-2%'}[speaker])
            asyncio.run(talk.save(str(path)))
            if path.stat().st_size < 2400:
                raise ValueError('No usable voice track')
            return
        except Exception:
            if attempt==2:
                raise
            time.sleep(2**attempt)


def chant(samples, i, part):
    """Tune the voiced syllables of new verse in the unattended runner."""
    import numpy as np
    import pyworld as pw
    raw = np.ascontiguousarray(samples,dtype=np.float64)
    pitch,t = pw.dio(raw,RATE)
    pitch = pw.stonemask(raw,pitch,t,RATE)
    spectrum = pw.cheaptrick(raw,pitch,t,RATE)
    noise = pw.d4c(raw,pitch,t,RATE)
    mask = pitch>0
    if mask.sum()<15:
        raise ValueError('Unvoiced song line')
    root = 196 if np.median(pitch[mask])>165 else 130.81
    # Generate a fresh call and response contour on a pentatonic scale.
    scale = [0,2,4,7,9,12]
    rng = np.random.default_rng(119*part+i)
    notes = [int(rng.integers(1,5)) for _ in range(6)]+[1 if i%2 else 3,0]
    x = np.linspace(0,8,len(t),endpoint=False)
    contour = np.array([scale[notes[int(j)]] for j in x])
    contour = np.convolve(contour,np.ones(13)/13,mode='same')
    pitch[mask] = root*2**((contour[mask]+.16*np.sin(31*t[mask]))/12)
    return pw.synthesize(pitch,spectrum,noise,RATE)


def audio(ep, directory, recorded=None):
    import numpy as np
    pieces=[]
    for i,r in enumerate(ep['rows']):
        mp3=directory/f'{i}.mp3'
        if recorded is None:
            speech(r['line'],mp3)
        else:
            mp3=recorded/f'{i}.mp3'
        raw=sp.check_output(['ffmpeg','-v','error','-i',str(mp3),'-ac','1','-ar',str(RATE),
                             '-f','f32le','pipe:1'])
        samples=np.frombuffer(raw,dtype='<f4').astype(float)
        if len(samples)<RATE*.4 or np.max(np.abs(samples))<.01:
            raise ValueError('Missing or silent Telugu speech')
        # Keep consonants and pauses. Remove only quiet padding from the service.
        audible=np.flatnonzero(np.abs(samples)>.004)
        samples=samples[max(0,audible[0]-1920):audible[-1]+3600]
        if np.count_nonzero(np.abs(samples)>.006)<RATE*.12:
            raise ValueError('Insufficient speech')
        if ep['kind']=='song' and not r.get('outro'):
            samples=chant(samples,i,ep['part'])
        samples *= min(6, .12 / max(.0001,np.sqrt(np.mean(samples**2))))
        frames=math.ceil(len(samples)/STEP)+4
        samples=np.pad(samples,(0,frames*STEP-len(samples)))
        rms=np.sqrt(np.mean(samples.reshape(-1,STEP)**2,axis=1))
        r.update(frames=frames,levels=np.minimum(1,rms*5).round(3).tolist())
        # Place caption changes at a nearby speech pause.
        previous=0
        for k,cap in enumerate(r['caps'][:-1]):
            center=int(cap['end']*(frames-4))
            lo=max(previous+1,center-5)
            hi=min(frames-(len(r['caps'])-k-1)+1, max(lo+1,center+6))
            previous=lo+int(np.argmin(rms[lo:hi]))
            cap['end']=previous/frames
        if r['line'][2]=='bell':
            t=np.arange(len(samples))/RATE
            for start in (.03,.49,.95) if i==0 else (.05,):
                x=np.maximum(0,t-start)
                samples+=.019*np.exp(-3*x)*(np.sin(4400*x)+.65*np.sin(9030*x))
        pieces.append(samples)
    track=np.concatenate(pieces)
    if not 7 <= len(track)/RATE <= 150:
        raise ValueError('Unexpected episode duration')
    with wave.open(str(directory/'voice.wav'),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','NONE'))
        w.writeframes((np.tanh(track)*31000).astype('<i2').tobytes())


def verify(probe, frames):
    v = next(s for s in probe['streams'] if s['codec_type']=='video')
    a = next(s for s in probe['streams'] if s['codec_type']=='audio')
    if (v['width'],v['height'],v['codec_name'],a['codec_name'])!=(1080,1920,'h264','aac'):
        raise ValueError('Unexpected MP4 format')
    if any(abs(float(track['duration'])-frames/FPS)>.15 for track in [v,a]):
        raise ValueError('Incomplete frames or audio')


def probe_file(video):
    if shutil.which('ffprobe'):
        return json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(video)]))
    import av
    with av.open(str(video)) as container:
        return dict(streams=[dict(codec_type=t.type,codec_name=t.codec_context.name,
                     width=getattr(t,'width',None),height=getattr(t,'height',None),
                     duration=float(t.duration*t.time_base)) for t in container.streams])


def render(story, index, recorded=None, output='short.mp4'):
    for binary in ('node','ffmpeg'):
        if not shutil.which(binary):
            raise RuntimeError('Missing '+binary)
    OUT.mkdir(exist_ok=True)
    ep=timeline(story,index)
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        folder=Path(tmp)
        config=folder/'scene.json'
        video=folder/'short.mp4'
        config.write_text(json.dumps(ep),encoding='utf8')
        sp.run(['node',str(HERE/'render.cjs'),str(config),str(OUT/'cover.png')],check=True)
        audio(ep,folder,recorded)
        check_scene(ep)
        config.write_text(json.dumps(ep),encoding='utf8')
        env={k:v for k,v in os.environ.items() if k not in
             ('GEMINI_API_KEY','ELEVEN_API_KEY','TOKEN_PICKLE_BASE64','YOUTUBE_TOKEN_JSON',
              'IG_ACCESS_TOKEN','YOUTUBE_DATA_API_KEY')}
        with sp.Popen(['node',str(HERE/'render.cjs'),str(config)],stdout=sp.PIPE,env=env) as proc:
            try:
                sp.run(['ffmpeg','-v','error','-f','image2pipe','-framerate',str(FPS),
                        '-vcodec','mjpeg','-i','pipe:0','-i',str(folder/'voice.wav'),
                        '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
                        '-af','loudnorm=I=-16:TP=-1.5:LRA=9','-c:a','aac','-ar','48000',
                        '-b:a','160k','-movflags','+faststart',str(video)],
                       stdin=proc.stdout,check=True,timeout=1200,env=env)
            finally:
                proc.stdout.close()
            if proc.wait()!=0:
                raise RuntimeError('Animation failed')
        probe=probe_file(video)
        verify(probe,sum(r['frames'] for r in ep['rows']))
        # Check the decoded final AAC track as well as the raw take.
        import numpy as np
        decoded=sp.check_output(['ffmpeg','-v','error','-i',str(video),'-map','0:a:0',
                                 '-ac','1','-ar',str(RATE),'-f','f32le','pipe:1'])
        pcm=np.frombuffer(decoded,dtype='<f4')
        pos=0
        for row in ep['rows']:
            end=pos+row['frames']*STEP
            section=pcm[pos:end]
            if not len(section) or not .005 < np.sqrt(np.mean(section**2)) < .55:
                raise ValueError('Empty or unusable dialogue in encoded video')
            pos=end
        if recorded:
            (recorded/'timeline.json').write_text(json.dumps(ep),encoding='utf8')
        final=OUT/output
        video.replace(final)
        return final
