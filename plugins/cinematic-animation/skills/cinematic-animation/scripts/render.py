#!/usr/bin/env python3
"""Portable, validated, frame-accurate CLI. Python 3.10+; no pip dependencies."""
from __future__ import annotations
import argparse, json, math, os, pathlib, re, shutil, subprocess, sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "assets/web"
ID = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")

class ValidationError(ValueError): pass

def require(cond, where):
    if not cond: raise ValidationError(where)

def number(v, lo, hi, where):
    require(type(v) in (int,float) and math.isfinite(v) and lo <= v <= hi, f"{where}: expected number {lo}..{hi}")
    return v

def integer(v, lo, hi, where):
    require(type(v) is int, f"{where}: expected integer")
    return number(v,lo,hi,where)

def vector(v, lo, hi, where):
    require(isinstance(v,list) and len(v)==3, f"{where}: expected [x,y,z]")
    for k,x in enumerate(v): number(x,lo,hi,f"{where}[{k}]")

def obj(v, required, optional, where):
    require(isinstance(v,dict), f"{where}: expected object")
    require(set(required) <= v.keys(),f"{where}: missing {sorted(set(required)-v.keys())}")
    require(v.keys() <= set(required)|set(optional),f"{where}: unsupported keys {sorted(v.keys()-set(required)-set(optional))}")

def list_of(v, lo, hi, where):
    require(isinstance(v,list) and lo <= len(v) <= hi, f"{where}: expected list length {lo}..{hi}")

def check_id(v, seen, where):
    require(isinstance(v,str) and ID.fullmatch(v) is not None and v not in seen, f"{where}: invalid or duplicate ID")
    seen.add(v)

def get_frames(shot, fps):
    n = shot["duration"] * fps
    require(abs(n-round(n)) < 1e-6 and round(n)>=1, f"{shot['id']}: duration must align with FPS")
    return round(n)

def validate(data):
    obj(data,["title","width","height","fps","shots"],[], "scene")
    require(isinstance(data["title"],str) and 1<=len(data["title"])<=160, "title length 1..160")
    for key in ("width","height"):
        integer(data[key],64,3840,key); require(data[key]%2==0,f"{key}: must be even")
    fps=integer(data["fps"],1,60,"fps")
    list_of(data["shots"],1,60,"shots")
    seen=set(); total=0
    for i,s in enumerate(data["shots"]):
        p=f"shots[{i}]"
        obj(s,["id","engine","duration","camera","objects","lighting"],[],p)
        check_id(s["id"],seen,p+".id")
        require(s["engine"] in ("blender","three"),p+": engine must be blender or three")
        number(s["duration"],1/fps,180,p+".duration")
        total+=get_frames(s,fps)
        c=s["camera"]; obj(c,["from","to","target","lens"],["targetEnd","fStop","via","ease"],p+".camera")
        for key in ("from","to","target","targetEnd"):
            if key in c: vector(c[key],-10000,10000,p+".camera."+key)
        require(math.dist(c["from"],c["target"])>.01 and math.dist(c["to"],c.get("targetEnd",c["target"]))>.01,p+": camera coincides with target")
        if "via" in c or "ease" in c:
            require(s["engine"]=="blender",p+": camera path requires Blender")
            if "via" in c:vector(c["via"],-10000,10000,p+".camera.via")
            require(type(c.get("ease",False)) is bool,p+": ease must be boolean")
        if "fStop" in c:
            require(s["engine"]=="blender",p+": fStop requires Blender")
            number(c["fStop"],.1,64,p+".fStop")
        number(c["lens"],15,120,p+".lens")
        l=s["lighting"]; obj(l,["world","worldStrength","sunRotation","sunColor","sunStrength","points"],["fog","bloom","sunAngle","exposure","shadowExtent","shadowCenter","samples","softbox","splitTone"],p+".lighting")
        for key in ("world","sunColor"): vector(l[key],0,1,p+"."+key)
        vector(l["sunRotation"],-3600,3600,p+".sunRotation")
        for key,hi in (("worldStrength",5),("sunStrength",20),("fog",.1)):
            if key in l: number(l[key],0,hi,p+"."+key)
        if "sunAngle" in l: number(l["sunAngle"],0,45,p+".lighting.sunAngle")
        if "samples" in l: integer(l["samples"],1,512,p+".lighting.samples")
        if "exposure" in l: number(l["exposure"],-5,5,p+".lighting.exposure")
        if "shadowCenter" in l: vector(l["shadowCenter"],-10000,10000,p+".lighting.shadowCenter")
        if "shadowExtent" in l: number(l["shadowExtent"],.1,1000,p+".lighting.shadowExtent")
        if "bloom" in l: require(type(l["bloom"]) is bool,p+".bloom must be boolean")
        if "softbox" in l or "splitTone" in l:
            require(s["engine"]=="blender",p+": softbox and splitTone require Blender")
        if "softbox" in l:
            k=l["softbox"]
            obj(k,["position","target","size","power","color"],[],p+".softbox")
            for key in ["position","target"]: vector(k[key],-10000,10000,p+".softbox."+key)
            require(math.dist(k["position"],k["target"])>.01,p+": coincident softbox")
            number(k["size"],.01,1000,p+".softbox.size")
            number(k["power"],0,100000,p+".softbox.power")
            vector(k["color"],0,1,p+".softbox.color")
        if "splitTone" in l: number(l["splitTone"],0,1,p+".splitTone")
        list_of(l["points"],0,32,p+".points")
        for j,light in enumerate(l["points"]):
            q=f"{p}.points[{j}]"; obj(light,["position","color","power","radius"],["castShadow"],q)
            if "castShadow" in light: require(type(light["castShadow"]) is bool,q+".castShadow must be boolean")
            vector(light["position"],-10000,10000,q+".position"); vector(light["color"],0,1,q+".color")
            number(light["power"],0,100000,q+".power"); number(light["radius"],.001,100,q+".radius")
        if s["engine"]=="three":
            require(sum(x.get("castShadow",False) for x in l["points"])<=2,p+": choose at most two shadowed point lights for WebGL")
        list_of(s["objects"],1,1000,p+".objects"); ids=set()
        animated=0;blades=0
        for j,o in enumerate(s["objects"]):
            q=f"{p}.objects[{j}]"; obj(o,["id","shape","position","size","material"],["rotation","moveTo","rotateTo","scatter","steam","cycle"],q)
            check_id(o["id"],ids,q+".id")
            require(o["shape"] in ("box","sphere","cylinder","cone","plane"),q+": unsupported shape")
            vector(o["size"],.001,1000,q+".size")
            for k in ("position","moveTo"):
                if k in o: vector(o[k],-10000,10000,q+"."+k)
            for k in ("rotation","rotateTo"):
                if k in o: vector(o[k],-3600,3600,q+"."+k)
            m=o["material"]; obj(m,["color","roughness","metallic"],["bump","noiseScale","emission","variation","transmission","ior","tintSeed"],q+".material")
            if any(k in m for k in ("transmission","ior","tintSeed")) or "scatter" in o or "steam" in o:
                require(s["engine"]=="blender",q+": physical details require Blender")
            for key,lo,hi in [("ior",1,3),("transmission",0,1)]:
                if key in m:number(m[key],lo,hi,q+"."+key)
            if "tintSeed" in m:integer(m["tintSeed"],0,2147483647,q+".tintSeed")
            if "cycle" in o:
                require(s["engine"]=="blender",q+": cycle requires Blender")
                animated+=get_frames(s,fps)
                require(animated<=100000,p+": excessive cycle keyframes")
                d=o["cycle"];obj(d,["amplitude","cycles"],["phase"],q+".cycle")
                vector(d["amplitude"],-1000,1000,q+".amplitude")
                integer(d["cycles"],1,500,q+".cycles")
                number(d.get("phase",0),0,1,q+".phase")
                require(get_frames(s,fps)>=4*d["cycles"],q+": give each cycle at least four frames")
            if "scatter" in o:
                d=o["scatter"]
                obj(d,["count","height","seed"],["wind"],q+".scatter")
                require(o["shape"]=="plane" and "steam" not in o,q+": scatter requires a plane")
                blades+=integer(d["count"],1,2000,q+".count")
                require(blades<=5000,q+": too many clumps")
                integer(d["seed"],0,2147483647,q+".seed")
                number(d["height"],.001,10,q+".height")
                number(d.get("wind",0),0,1,q+".wind")
            if "steam" in o:
                require(o["shape"]=="sphere",q+": use a sphere for bounded steam")
                number(o["steam"],.01,20,q+".steam")
            vector(m["color"],0,1,q+".color")
            for k,lo,hi in (("roughness",0,1),("metallic",0,1),("bump",0,1),("noiseScale",.01,1000),("emission",0,10),("variation",0,1)):
                if k in m: number(m[k],lo,hi,q+"."+k)
    require(total <= 10800 and total/fps <= 180,"timeline exceeds 180 sec or 10800 frames")
    return total

def load(path):
    require(path.stat().st_size <= 5_000_000,"scene file >5 MB")
    return json.loads(path.read_text(encoding="utf-8"))

def executable(name):
    return shutil.which(os.environ.get(name.upper(), name))

def doctor():
    return {"python":sys.version.split()[0],"blender":executable("blender"),"ffmpeg":executable("ffmpeg"),"ffprobe":executable("ffprobe"),"node":executable("node"),"npm":executable("npm"),"web_cli":(WEB/"node_modules/@remotion/cli").is_dir(),"browser":os.environ.get("CHROMIUM") or shutil.which("chromium") or shutil.which("google-chrome")}

def run(args, log=None, **kw):
    cmd=[str(a) for a in args]
    if log is None:
        subprocess.run(cmd,check=True,**kw)
        return
    with log.open("wb") as f:
        result=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,**kw)
    if result.returncode:
        with log.open("rb") as f:
            f.seek(max(0,log.stat().st_size-640))
            tail=f.read().decode("utf8","replace")
        raise ValidationError(f"renderer failed, see {log}\n{tail}")

def verify(path,w,h,fps,frames,need_audio=False):
    meta=json.loads(subprocess.check_output([executable("ffprobe"),"-v","error","-show_streams","-show_format","-of","json",str(path)]))
    video=next((s for s in meta["streams"] if s["codec_type"]=="video"),None)
    require(video is not None,"no video stream")
    audio=any(s["codec_type"]=="audio" for s in meta["streams"])
    require((video["width"],video["height"])==(w,h),"wrong size")
    require(Fraction(video["avg_frame_rate"])==fps,"wrong fps")
    require(video["codec_name"]=="h264" and video["pix_fmt"]=="yuv420p","wrong codec/pixel format")
    require(int(video.get("nb_frames",0))==frames,"wrong frame count")
    if need_audio: require(audio,"missing audio track")
    return {"width":w,"height":h,"fps":fps,"frames":frames,"duration":frames/fps,"codec":"h264","audio":audio,"bytes":path.stat().st_size}

def render(scene_path,out,preview,audio):
    data=load(scene_path); total=validate(data); fps=data["fps"]; w,h=data["width"],data["height"]
    if preview:
        scale=min(1,480/max(w,h)); w=max(64,int(w*scale)//2*2); h=max(64,int(h*scale)//2*2)
    d=doctor()
    require(d["ffmpeg"] and d["ffprobe"],"FFmpeg and ffprobe required")
    if any(s["engine"]=="blender" for s in data["shots"]): require(d["blender"],"Blender missing; install or set BLENDER")
    if any(s["engine"]=="three" for s in data["shots"]): require(d["node"] and d["npm"] and d["web_cli"],"Three/Remotion dependencies missing: npm install in assets/web")
    if audio:
        require(audio.is_file(),"audio file missing")
        seconds=float(subprocess.check_output([d["ffprobe"],"-v","error","-show_entries","format=duration","-of","csv=p=0",str(audio.resolve())]))
        require(seconds<=total/fps+.001,"audio exceeds timeline, extend shots or supply a fitted track")
    out=out.resolve()
    require(not out.exists(),"output directory already exists; choose a new name")
    out.mkdir(parents=True)
    (out/"scene.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
    seq=out/"frames"; seq.mkdir(); offset=0
    for i,s in enumerate(data["shots"]):
        n=get_frames(s,fps)
        folder=out/f"shot-{i:03d}"; folder.mkdir()
        cfg=folder/"shot.json"
        payload={"width":w,"height":h,"fps":fps,"frames":n,"preview":preview,"shot":s}
        cfg.write_text(json.dumps(payload),encoding="utf-8")
        if s["engine"]=="blender":
            run([d["blender"],"-b","-t",str(min(4,os.cpu_count() or 1)),"--python-exit-code","1","--python",ROOT/"scripts/blender_scene.py","--",cfg,folder],log=folder/"render.log")
        else:
            run([d["node"],WEB/"render.mjs",cfg,folder],cwd=WEB,log=folder/"render.log")
        files=sorted(folder.glob("frame-*.png"),key=lambda f:int(f.stem.removeprefix("frame-")))
        require(len(files)==n,f"{s['id']}: expected {n} frames, got {len(files)}")
        for f in files:
            require(f.stat().st_size>100,f"empty frame: {f.name}")
            shutil.copyfile(f,seq/f"{offset:06d}.png"); offset+=1
    target=out/"video.mp4"
    cmd=[d["ffmpeg"],"-hide_banner","-loglevel","error","-n","-framerate",str(fps),"-i",seq/"%06d.png"]
    if audio: cmd += ["-i",audio,"-map","0:v:0","-map","1:a:0","-af","apad","-c:a","aac","-b:a","192k"]
    else: cmd += ["-an"]
    # Starter renderers output display-referred sRGB PNG frames. Preserve
    # their transfer and explicitly encode Rec.709-matrix limited-range YUV.
    cmd += ["-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709",
            "-color_primaries","bt709","-color_trc","iec61966-2-1","-colorspace","bt709","-color_range","tv",
            "-t",str(total/fps),"-c:v","libx264","-crf","18" if not preview else "23","-pix_fmt","yuv420p","-movflags","+faststart+write_colr",target]
    run(cmd)
    report=verify(target,w,h,fps,total,bool(audio))
    report.update({"preview":preview,"engines":[s["engine"] for s in data["shots"]],"visual_review":"required","color_encoding":"Rec.709 matrix/primaries, sRGB transfer, limited range"})
    (out/"qa.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    brief=dict(report,engines=sorted(set(report["engines"])),shots=len(data["shots"]))
    print(json.dumps(brief)); return report

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("doctor")
    v=sub.add_parser("validate"); v.add_argument("scene",type=Path)
    r=sub.add_parser("render"); r.add_argument("scene",type=Path); r.add_argument("--out",required=True,type=Path); r.add_argument("--preview",action="store_true"); r.add_argument("--audio",type=Path)
    a=p.parse_args()
    try:
        if a.command=="doctor": print(json.dumps(doctor(),indent=2))
        elif a.command=="validate": print(json.dumps({"valid":True,"frames":validate(load(a.scene))}))
        else: render(a.scene,a.out,a.preview,a.audio)
    except (ValidationError, OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); return 1
    return 0

if __name__=="__main__": sys.exit(main())
