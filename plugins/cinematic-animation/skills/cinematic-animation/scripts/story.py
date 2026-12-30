#!/usr/bin/env python3
"""Compile an assistant-authored story plan to frame cues and verify sampled motion."""
from argparse import ArgumentParser
from copy import deepcopy
from math import dist, isfinite
from pathlib import Path
import json

def require(condition, message):
    if not condition:
        raise ValueError(message)

def number(x):
    return type(x) in (int, float) and isfinite(x)

def label(s):
    return isinstance(s,str) and bool(s.strip())

def xyz(p):
    return isinstance(p, (list,tuple)) and len(p)==3 and all(map(number,p))

def unique(items):
    obj = {}
    for k,v in items:
        require(k not in obj, f"duplicate key {k}")
        obj[k]=v
    return obj

def compile_story(plan):
    """One ordered beat per span. Each update is a before/after state transition."""
    require(isinstance(plan,dict) and label(plan.get("narrative")), "missing narrative")
    fps, total = plan.get("fps"), plan.get("frames")
    require(type(fps) is int and fps>0 and type(total) is int and total>0, "invalid fps or frames")
    cast=plan.get("entities")
    require(isinstance(cast,dict) and cast, "missing entities")
    states={}
    for k,entity in cast.items():
        require(label(k) and isinstance(entity,dict) and label(entity.get("identity"))
                and label(entity.get("initial")) and label(entity.get("detail")), f"invalid entity {k}")
        states[k]=entity["initial"]
    beats=plan.get("beats")
    require(isinstance(beats,list) and beats, "missing beats")
    cues=[]; start=0; seen=set(); used=set()
    for i,b in enumerate(beats):
        prefix=f"beat {i+1}"
        require(isinstance(b,dict) and all(label(b.get(k)) for k in ("id","action","camera","evidence")),prefix+": incomplete beat")
        require(b["id"] not in seen, prefix+": duplicate id")
        seen.add(b["id"])
        n=b.get("frames")
        require(type(n) is int and n>0, prefix+": invalid frame count")
        active=b.get("subjects")
        require(isinstance(active,list) and active and all(label(k) and k in cast for k in active)
                and len(active)==len(set(active)),prefix+": invalid subjects")
        used.update(active)
        cue=deepcopy(b)
        cue.update(start=start,stop=start+n,before=states.copy())
        changes=b.get("changes",{})
        require(isinstance(changes,dict),prefix+": expected changes object")
        for k,pair in changes.items():
            require(k in active and isinstance(pair,list) and len(pair)==2 and all(map(label,pair)),prefix+f": invalid change {k}")
            require(pair[0]==states[k],prefix+f": {k} expected '{states[k]}', received '{pair[0]}'")
            states[k]=pair[1]
        cue["after"]=states.copy()
        cues.append(cue);start+=n
    require(start==total, f"expected {total} frames, got {start}")
    require(used==set(cast), f"unused subjects {sorted(set(cast)-used)}")
    return dict(narrative=plan["narrative"],entities=cast,fps=fps,frames=total,cues=cues)

def audit(samples,frames,rules):
    """Rules: contact, distance, clearance, value (scalar against target). Intervals are [start,stop)."""
    require(type(frames) is int and frames>0 and isinstance(rules,list) and rules,"invalid audit scope")
    stats={}
    for r in rules:
        require(isinstance(r,dict) and label(r.get("id")) and r["id"] not in stats, "missing or duplicate rule id")
        key=r["id"];kind=r.get("kind")
        require(kind in ("contact","distance","clearance","value"), f"{key}: unknown kind")
        a,b=r.get("start",0),r.get("stop",frames)
        require(type(a) is type(b) is int and 0<=a<b<=frames, f"{key}: invalid interval")
        require(label(r.get("a")) and (kind=="value" or (label(r.get("b")) and r["a"]!=r["b"])), f"{key}: invalid tracks")
        tol=r.get("tol")
        require(number(tol) and tol>=0, f"{key}: invalid tolerance")
        if kind!="contact":
            require(number(r.get("target")) and (kind=="value" or r["target"]>=0), f"{key}: invalid target")
        stats[key]={"samples":0,"max_error":0.0,"first_failure":None}
    count=0
    for row in samples:
        require(count<frames and isinstance(row,dict) and type(row.get("frame")) is int and row["frame"]==count,
                f"expected frame {count}")
        for r in rules:
            if not r.get("start",0)<=count<r.get("stop",frames):continue
            key=r["id"];kind=r["kind"];s=stats[key];a=row.get(r["a"])
            if kind=="value":
                require(number(a),f"frame {count} {key}: missing or invalid scalar")
                error=abs(a-r["target"])
            else:
                b=row.get(r["b"])
                require(xyz(a) and xyz(b),f"frame {count} {key}: missing or invalid coordinate")
                d=dist(a,b)
                error=d if kind=="contact" else (max(0,r["target"]-d) if kind=="clearance" else abs(d-r["target"]))
            require(isfinite(error),f"frame {count} {key}: overflow")
            s["samples"]+=1
            s["max_error"]=max(error,s["max_error"])
            if error>r["tol"] and s["first_failure"] is None:s["first_failure"]=count
        count+=1
    require(count==frames, f"expected {frames} samples, got {count}")
    return dict(ok=all(s["first_failure"] is None for s in stats.values()),frames=count,checks=stats)

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["plan","audit"])
    p.add_argument("file",type=Path)
    args=p.parse_args()
    try:
        data=json.loads(args.file.read_text(encoding="utf8"),object_pairs_hook=unique)
        out=compile_story(data) if args.mode=="plan" else audit(data["samples"],data["frames"],data["rules"])
        print(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False))
        return 0 if out.get("ok",True) else 1
    except (ValueError,KeyError,TypeError,OSError,OverflowError) as e:
        p.error(str(e))

if __name__=="__main__":
    raise SystemExit(main())
