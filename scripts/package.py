#!/usr/bin/env python3
"""Package three install surfaces without generated dependencies or private data."""
from pathlib import Path
import zipfile, argparse
ROOT=Path(__file__).resolve().parents[1]
PLUGIN=ROOT/"plugins/cinematic-animation"
SKILL=PLUGIN/"skills/cinematic-animation"
IGNORE={".git","node_modules","__pycache__","dist","out","renders","work","releases","private",".env",".DS_Store"}
def include(p,base):
    return not any(x in IGNORE or x.startswith(".env.") for x in p.relative_to(base).parts) and not p.suffix in {".pyc",".blend1",".zip",".lock",".log",".pem",".key"}
def pack(src,out,prefix):
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(src.rglob("*")):
            if p.is_file() and not p.is_symlink() and include(p,src):
                z.write(p,prefix+p.relative_to(src).as_posix())
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None, f"corrupt {out}"
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--out",type=Path,default=ROOT/"dist"); a=ap.parse_args()
    out=a.out.resolve(); out.mkdir(parents=True,exist_ok=True)
    pack(SKILL,out/"skill.zip","cinematic-animation/")
    pack(PLUGIN,out/"cinematic-animation-plugin.zip","")
    pack(ROOT,out/"cinematic-animation-skills.zip","cinematic-animation-skills/")
    for p in sorted(out.glob("*.zip")): print(f"{p.name}: {p.stat().st_size:,} bytes")
if __name__=="__main__": main()
