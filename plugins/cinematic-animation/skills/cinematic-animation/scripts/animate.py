"""Native frame callback for custom stories. Requires FFmpeg/ffprobe and RGB frames."""
from pathlib import Path
from story import compile_story
from subprocess import Popen, PIPE, check_output
from fractions import Fraction
import json, os, tempfile

def smooth(t):
    t=max(0.,min(1.,t))
    return t*t*(3-2*t)

def timeline(story):
    plan=compile_story(story)
    for cue in plan['cues']:
        for i in range(cue['start'],cue['stop']):
            yield cue,i,(i-cue['start'])/max(1,cue['frames']-1)

def render(story,draw,size,path):
    """draw(cue, index, normalized_time) returns RGB24 bytes at the requested size."""
    w,h=size
    if not all(type(n) is int and 2<=n<=8192 and not n%2 for n in size):
        raise ValueError('expected even dimensions in [2,8192]')
    plan=compile_story(story)
    fps=plan['fps']
    path=Path(path).resolve()
    if path.exists():raise FileExistsError(path)
    if path.suffix.lower()!='.mp4':raise ValueError('use .mp4')
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        clip=Path(tmp)/'clip.mp4'
        cmd=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}',
             '-framerate',str(fps),'-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv',
             '-an','-c:v','libx264','-threads','3','-crf','16','-pix_fmt','yuv420p',
             '-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1',
             '-movflags','+faststart',str(clip)]
        with Popen(cmd,stdin=PIPE) as proc:
            for cue,i,u in timeline(story):
                data=draw(cue,i,u)
                if len(data)!=w*h*3:raise ValueError(f'bad RGB frame {i}')
                proc.stdin.write(data)
        if proc.returncode:raise RuntimeError('FFmpeg failed')
        info=json.loads(check_output(['ffprobe','-v','error','-select_streams','v:0',
            '-show_entries','stream=width,height,nb_frames,avg_frame_rate','-of','json',str(clip)]))['streams'][0]
        if (info['width'],info['height'],int(info['nb_frames']),Fraction(info['avg_frame_rate']))!=(w,h,plan['frames'],fps):
            raise RuntimeError('encoded stream does not match the plan')
        os.link(clip,path)
        return info
