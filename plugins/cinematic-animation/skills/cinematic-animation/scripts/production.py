#!/usr/bin/env python3
"""Check continuity, timeline variety and pinned assets. Create immutable local releases."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter
from story import compile_story, require, label, unique
from hashlib import sha256
import json, re, shutil, zipfile, tempfile

def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"),object_pairs_hook=unique)

def digest(path):
    h=sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def local(base,rel):
    require(label(rel) and not rel.startswith(('/','~')) and not any(c in rel for c in (':',chr(92),chr(0))),"use relative asset paths")
    p=base.resolve()
    for s in rel.split('/'):
        require(s not in ('','.','..') and not s.lower().startswith(('.git','.env','.ssh')) and s.lower() not in ('credentials.json','token.json') and not s.lower().endswith(('.pem','.key')),f"invalid path {rel}")
        p/=s
        require(not p.is_symlink(),f"symlink {rel}")
    require(p.is_file(),f"missing file {rel}")
    return p

def stage(source,target,files):
    """Import only named relative files from an available folder or synced drive."""
    require(files and len(set(n.casefold() for n in files))==len(files),"unique filenames required")
    paths={rel:local(source,rel) for rel in files}
    require(not target.exists(),"choose a fresh import directory")
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as t:
        folder=Path(t)/"import"
        for rel,p in paths.items():
            out=folder/rel;out.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(p,out)
            require(digest(p)==digest(out),f"copy mismatch {rel}")
        folder.rename(target)
    return dict(imported=len(paths),destination=str(target))

def manifest(plan,base):
    specs=plan.get('assets',{})
    require(isinstance(specs,dict),"assets must map IDs to paths")
    return {k:{"path":v,"sha256":digest(local(base,v))} for k,v in specs.items()}

def review(plan,base,locked=None):
    data=compile_story(plan)
    assets=manifest(plan,base)
    if locked is not None:require(locked==assets,"assets changed since approval")
    profiles={}
    for k,e in data["entities"].items():
        if "variants" in e:
            vs=e["variants"]
            require(isinstance(vs,dict) and vs and all(label(v) and label(x) and x in assets for v,x in vs.items()),k+": unregistered reference")
            profiles[k]=vs
    warnings=[];prior={};last={};run={};cameras=Counter()
    for cue in data['cues']:
        name=cue['id'];cast=cue.get('cast',{})
        require(isinstance(cast,dict) and set(cast)==set(cue['subjects']).intersection(profiles),name+": cast must cover all and only visible profiled subjects")
        for k,v in cast.items():
            require(label(v) and v in profiles[k],name+": unknown variant "+k)
            if k in prior and prior[k]!=v:
                require(label(cue.get('transition')),name+": explain variant change for "+k)
            prior[k]=v
        for key in ['framing','focus','location','motion']:
            value=cue.get(key)
            if value is None:
                if key in ('framing','focus'):warnings.append(f"{name}: missing {key}")
                last.pop(key,None);run.pop(key,None)
                continue
            require(label(value),name+": empty "+key)
            value=value.strip().casefold()
            if key=='framing':cameras[value]+=1
            run[key]=run.get(key,0)+1 if value==last.get(key) else 1
            last[key]=value
            if run[key]>=3 and key!='location' and not label(cue.get("hold")):
                warnings.append(f"{name}: {key} repeats {run[key]} times")
        if plan.get('environment') and not label(cue.get('motion')) and not label(cue.get('hold')):
            warnings.append(name+": no supporting action or motivated stillness")
    return dict(frames=data['frames'],shots=len(data['cues']),profiles=len(profiles),assets=len(assets),
                locked=locked is not None,framing=dict(cameras),warnings=warnings)

def publish(base,output,slug,files):
    require(isinstance(files,list) and files and len(set(x.casefold() for x in files))==len(files),'supply unique relative filenames')
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}',slug),'invalid project name')
    paths={f:local(base,f) for f in files}
    hashes={f:digest(p) for f,p in paths.items()}
    parent=output/slug
    require(not parent.is_symlink(),'invalid destination')
    parent.mkdir(exist_ok=True,parents=True)
    def versions():
        return sorted([p for p in parent.iterdir() if re.fullmatch(r'v[0-9]{3,}',p.name) and p.is_dir() and not p.is_symlink()],key=lambda p:int(p.name[1:]))
    prev=versions()
    num=int(prev[-1].name[1:])+1 if prev else 1
    target=parent/f'v{num:03d}'
    old={}
    if prev and (prev[-1]/'manifest.json').is_file():
        old=read(local(prev[-1],"manifest.json")).get("files",{})
    changed=sorted(k for k in set(old)|set(hashes) if hashes.get(k)!=old.get(k))
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        folder=Path(tmp)/'complete';folder.mkdir()
        arc=folder/(slug+'-'+target.name+'.zip')
        with zipfile.ZipFile(arc,'x',zipfile.ZIP_DEFLATED) as z:
            for name,path in paths.items():z.write(path,slug+'/'+name)
        with zipfile.ZipFile(arc) as z:
            require(z.testzip() is None,"corrupt ZIP")
            for name,h in hashes.items():
                with z.open(slug+'/'+name) as f:
                    actual=sha256()
                    for chunk in iter(lambda:f.read(1048576),b''):actual.update(chunk)
                    require(actual.hexdigest()==h,"file changed during export")
        meta=dict(project=slug,version=target.name,files=hashes,changed=changed,archive=arc.name,sha256=digest(arc))
        (folder/'manifest.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
        require(not target.exists(),"version conflict, retry")
        folder.rename(target)
    return dict(directory=str(target),archive=arc.name,count=len(paths),changes=len(changed))

def main():
    parser=ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='mode',required=True)
    for mode in ('lock','review'):
        p=sub.add_parser(mode);p.add_argument('plan',type=Path)
        p.add_argument('--lock',type=Path,required=mode=='lock')
    p=sub.add_parser('stage');p.add_argument('source',type=Path);p.add_argument('target',type=Path);p.add_argument('files',nargs='+')
    p=sub.add_parser('release');p.add_argument('base',type=Path);p.add_argument('out',type=Path)
    p.add_argument('name');p.add_argument('files',nargs='+')
    a=parser.parse_args()
    try:
        if a.mode=='stage':result=stage(a.source,a.target,a.files)
        elif a.mode=='release':result=publish(a.base,a.out,a.name,a.files)
        else:
            plan=read(a.plan);base=a.plan.parent
            if a.mode=='lock':
                result=review(plan,base)
                with a.lock.open('x',encoding='utf8') as f:json.dump(manifest(plan,base),f,indent=2)
                result['locked']=True
            else:result=review(plan,base,read(a.lock) if a.lock else None)
        if "warnings" in result:
            result["warningCount"]=len(result["warnings"]);result["warnings"]=result["warnings"][:8]
        print(json.dumps(result,ensure_ascii=False))
    except (OSError,ValueError,TypeError,KeyError,zipfile.BadZipFile) as e:parser.error(str(e))
if __name__=='__main__':main()
