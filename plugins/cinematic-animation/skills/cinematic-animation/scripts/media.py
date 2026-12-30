#!/usr/bin/env python3
"""Narration timing, SRT subtitles, final mux and lightweight decoded-frame QA."""
from argparse import ArgumentParser
from fractions import Fraction
from pathlib import Path
import json,math,re,shutil,subprocess as sp,tempfile
from story import require,compile_story

def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path.resolve())]))

def stream(meta,kind):
    s=next((x for x in meta['streams'] if x['codec_type']==kind and not x.get('disposition',{}).get('attached_pic')),None)
    require(s is not None,'missing '+kind)
    return s

def seconds(meta,s):
    x=float(s.get('duration',meta['format'].get('duration',0)))
    require(math.isfinite(x) and x>0,'invalid media duration')
    return x

def srt(text):
    def stamp(x):
        h,m,s,ms=map(int,re.split('[:,.]',x))
        require(m<60 and s<60,'bad timestamp')
        return ((h*60+m)*60+s)*1000+ms
    result=[];prior=0
    pat=r'(\d{1,3}:\d\d:\d\d[,.]\d{3})'
    for i,block in enumerate(re.split(r'\n[ \t]*\n+',text.lstrip('\ufeff').replace('\r','').strip()),1):
        lines=block.splitlines()
        if lines and lines[0].strip().isdigit():lines=lines[1:]
        require(len(lines)>=2,'missing cue or text at '+str(i))
        m=re.fullmatch(pat+r'\s*-->\s*'+pat,lines[0].strip())
        require(m,'bad time at cue '+str(i))
        a,b=map(stamp,m.groups())
        require(prior<=a<b,'unordered or overlapping cue '+str(i))
        prior=b
        result.append((a,b,'\n'.join(lines[1:])))
    return result

def cues(path,fps,duration=None):
    require(0<fps<=240,'invalid frame rate')
    result=[]
    for i,(a,b,words) in enumerate(srt(path.read_text(encoding='utf-8-sig')),1):
        start=round(a*fps/1000);stop=round(b*fps/1000)
        require(stop>start,f'cue {i} shorter than a frame')
        if duration is not None:
            require(b<=duration*1000+1,f'cue {i} exceeds duration')
        result.append(dict(id=i,start=start,stop=stop,text=words))
    return result

def timing(audio,sub,fps):
    require(0<fps<=240,'fps out of range')
    m=probe(audio);a=stream(m,'audio');duration=seconds(m,a)
    return dict(seconds=duration,fps=fps,frames=math.ceil(duration*fps-1e-7),
                cues=cues(sub,fps,duration) if sub else [])

def alignment(story,times):
    plan=compile_story(story)
    require(plan["fps"]==times["fps"],"timing FPS mismatch")
    require(plan["frames"]>=times["frames"],"picture ends before narration")
    index={c["id"]:c for c in times["cues"]}
    used=set()
    for beat in plan["cues"]:
        for key in beat.get("subtitles",[]):
            require(type(key) is int and key in index,"unknown cue")
            c=index[key]
            require(max(beat["start"],c["start"])<min(beat["stop"],c["stop"]),beat["id"]+": no overlap with cue "+str(key))
            used.add(key)
    missed=sorted(set(index)-used)
    return dict(ok=not missed,matched=len(used),unassigned=len(missed),first_missing=missed[:6],tail_frames=plan["frames"]-times["frames"])

def info(path):
    m=probe(path);v=stream(m,'video')
    fps=Fraction(v['avg_frame_rate']);dur=seconds(m,v)
    require(0<fps<=240,'invalid fps')
    return m,v,fps,dur

def finish(video,target,audio=None,sub=None,burn=False):
    require(target.suffix.lower()=='.mp4' and not target.exists(),'give a fresh .mp4 filename')
    require(audio or sub,'supply audio or subtitle track')
    require(not burn or sub,'burn requires SRT')
    m,v,fps,dur=info(video)
    if audio:
        a=probe(audio);length=seconds(a,stream(a,'audio'))
        require(length<=dur+.001,'narration is longer than video, extend the visual timeline')
    if sub:cues(sub,fps,dur)
    with tempfile.TemporaryDirectory(dir=target.resolve().parent) as tmp:
        work=Path(tmp);path=work/'final.mp4'
        cmd=['ffmpeg','-v','error','-nostdin','-n','-i',str(video.resolve())]
        if audio:cmd+=['-i',str(audio.resolve())]
        if sub:
            shutil.copyfile(sub,work/'captions.srt')
            if not burn:cmd+=['-i','captions.srt']
        cmd+=['-map','0:v:0','-map','1:a:0' if audio else '0:a:0?']
        if sub and not burn:cmd+=['-map',('2' if audio else '1')+':s:0','-c:s','mov_text']
        if burn:
            style="FontName=DejaVu Sans,FontSize=14,Outline=1,Shadow=0,MarginV=40,MarginL=22,MarginR=22,Alignment=2"
            cmd+=['-vf',"subtitles=captions.srt:force_style='"+style+"'",'-c:v','libx264','-pix_fmt','yuv420p','-crf','17']
        else:cmd+=['-c:v','copy']
        if audio:cmd+=['-af','asetpts=PTS-STARTPTS,apad','-t',str(dur),'-c:a','aac','-b:a','192k']
        else:cmd+=['-c:a','copy']
        sp.run(cmd+['-movflags','+faststart',str(path)],check=True,cwd=work)
        m2,v2,f2,d2=info(path)
        require(f2==fps and abs(d2-dur)<.001 and v.get('nb_frames')==v2.get('nb_frames'),'unexpected picture timing change')
        if audio:require(abs(seconds(m2,stream(m2,'audio'))-d2)<.06,'audio duration mismatch')
        if sub and not burn:stream(m2,'subtitle')
        with target.open('xb') as f, path.open('rb') as src:shutil.copyfileobj(src,f)
    return dict(output=target.name,seconds=d2,subtitles='burned' if burn else ('mov_text' if sub else 'none'))

def verify(path,loop=False,limit=8,need_audio=False,expected=None,aspect=None):
    require(0<=limit<=255,'invalid loop threshold')
    m,v,fps,dur=info(path)
    a=next((s for s in m["streams"] if s['codec_type']=='audio'),None)
    errors=[];warnings=[]
    if need_audio and not a:errors.append('missing audio')
    if a:
        delta=abs(seconds(m,a)-dur)
        if delta>max(.055,1/float(fps)):warnings.append(f'audio duration delta {delta:.3f}s')
        if abs(float(a.get('start_time',0))-float(v.get('start_time',0)))>.05:warnings.append('audio offset')
    if aspect and Fraction(v['width'],v['height'])!=Fraction(aspect.replace(':','/')):errors.append('aspect mismatch')
    size=64*36*3
    cmd=['ffmpeg','-v','error','-xerror','-nostdin','-i',str(path.resolve()),'-map','0:v:0','-vf','scale=64:36:flags=area','-vsync','0','-pix_fmt','rgb24','-f','rawvideo','-']
    count=dark=run=longest=0;first=last=None
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        while True:
            f=proc.stdout.read(size)
            if not f:break
            require(len(f)==size,'partial decoded frame')
            if first is None:first=f
            if max(f)<9:dark+=1
            run=run+1 if f==last else 1
            longest=max(run,longest);last=f;count+=1
    require(proc.returncode==0 and count>0,'decode failed')
    if expected is not None and count!=expected:errors.append('wrong frame count')
    if 'nb_frames' in v and count!=int(v['nb_frames']):errors.append('incomplete decode')
    if dark:warnings.append(f'{dark} near-black frames')
    if longest>=float(fps)*.5 and longest>1:warnings.append(f'{longest} identical frames, check intentional holds')
    if dark==count:errors.append('all frames dark')
    gap=sum(abs(x-y) for x,y in zip(first,last))/size
    if loop and gap>limit:errors.append('visual seam above threshold')
    return dict(ok=not errors,size=[v['width'],v['height']],codec=v['codec_name'],frames=count,fps=str(fps),seconds=dur,audio=bool(a),
                seamRGB=round(gap,3) if loop else None,errors=errors,warnings=warnings)

def main():
    p=ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
    t=sub.add_parser('timing');t.add_argument('audio',type=Path);t.add_argument('--fps',type=int,default=24)
    t.add_argument('--srt',type=Path);t.add_argument('--out',type=Path)
    b=sub.add_parser('align');b.add_argument('story',type=Path);b.add_argument('times',type=Path)
    f=sub.add_parser('finish');f.add_argument('video',type=Path);f.add_argument('target',type=Path)
    f.add_argument('--audio',type=Path);f.add_argument('--srt',type=Path);f.add_argument('--burn',action='store_true')
    q=sub.add_parser('check');q.add_argument('video',type=Path);q.add_argument('--loop',action='store_true')
    q.add_argument('--limit',type=float,default=8);q.add_argument('--need-audio',action='store_true')
    q.add_argument('--frames',type=int);q.add_argument('--aspect')
    a=p.parse_args()
    try:
        if a.action=='timing':
            result=timing(a.audio,a.srt,a.fps)
            if a.out:
                with a.out.open('x',encoding='utf8') as h:json.dump(result,h,ensure_ascii=False,indent=2)
            result['cues']=len(result['cues'])
        elif a.action=='align':result=alignment(json.loads(a.story.read_text(encoding="utf8")),json.loads(a.times.read_text(encoding="utf8")))
        elif a.action=='finish':result=finish(a.video,a.target,a.audio,a.srt,a.burn)
        else:result=verify(a.video,a.loop,a.limit,a.need_audio,a.frames,a.aspect)
        print(json.dumps(result,ensure_ascii=False))
        return int(not result.get('ok',True))
    except (ValueError,TypeError,KeyError,OSError,ZeroDivisionError,sp.CalledProcessError) as e:p.error(str(e))
if __name__=='__main__':raise SystemExit(main())
