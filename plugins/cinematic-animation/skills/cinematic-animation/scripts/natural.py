#!/usr/bin/env python3
"""Generate a Natural Color LUT or grade an authorized SDR video locally."""
from pathlib import Path
import argparse
import json
import math
import shutil
import subprocess
import tempfile

PRESETS = ("balanced", "harbor-night")
MATRICES = {"bt709": "bt709", "smpte170m": "bt601", "bt470bg": "bt601"}
RANGES = {"tv": "limited", "pc": "full"}
SDR_TRANSFERS = {"bt709", "smpte170m", "bt470bg", "iec61966-2-1"}
LUT_SIZE = 33


def ramp(a, b, x):
    u = max(0.0, min(1.0, (x-a)/(b-a)))
    return u*u*(3-2*u)


def clip(x):
    return max(0.0, min(1.0, x))


def grade_rgb(r, g, b, strength=1.0, preset="balanced"):
    if preset not in PRESETS or not math.isfinite(strength) or not 0 <= strength <= 1:
        raise ValueError("Choose a valid preset and strength from 0 to 1")
    if strength == 0:
        return r, g, b
    y = .2126*r + .7152*g + .0722*b
    chroma = max(r,g,b)-min(r,g,b)
    high = ramp(.58,.98,y)
    base = ramp(.01,.18,y)*(1-ramp(.29,.7,y))
    dark = (1-ramp(.10,.42,y))*ramp(0,.11,y)
    if preset == "harbor-night":
        # Retain the tested v3 film look. Protect warm lamp cores and
        # selectively restrain red paint. This is display-referred grading.
        red = ramp(.025,.28,r-max(g,b))*(1-ramp(.27,.60,g-b))
        sat = 1-.13*ramp(.035,.42,chroma)-.18*red-.05*dark-.04*high
        lum = y+.023*base-.031*high-.012*red
        bias = (1-ramp(.026,.17,chroma))*base
        rgb = (lum+(r-y)*sat-.008*dark-.006*bias+.009*high,
               lum+(g-y)*sat+.009*base+.004*red+.002*high,
               lum+(b-y)*sat+.013*dark+.005*bias-.012*high)
    else:
        # Gentle, hue-preserving compression of strong chroma. Keep grays neutral.
        sat = 1-.115*ramp(.12,.65,chroma)-.035*high*ramp(.08,.4,chroma)
        lum = y+.012*base-.015*high
        rgb = tuple(lum+(x-y)*sat for x in (r,g,b))
    return tuple(clip(x+(z-x)*strength) for x,z in zip((r,g,b),rgb))


def write_lut(path, preset, strength, overwrite=False):
    with Path(path).open("w" if overwrite else "x", encoding="ascii", newline="\n") as fp:
        fp.write(f'TITLE "Natural Color {preset}"\nLUT_3D_SIZE {LUT_SIZE}\n')
        for b in range(LUT_SIZE):
            for g in range(LUT_SIZE):
                for r in range(LUT_SIZE):
                    rgb = grade_rgb(r/32, g/32, b/32, strength, preset)
                    fp.write("%.7f %.7f %.7f\n" % rgb)


def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)
    ]))


def choose_source(stream, matrix, levels, assume_sdr):
    # Do not silently reinterpret a differently tagged file or apply an SDR LUT to HDR.
    transfer = stream.get("color_transfer", "unknown")
    primaries = stream.get("color_primaries", "unknown")
    cs = stream.get("color_space", "unknown")
    level = stream.get("color_range", "unknown")
    unknown = ("unknown", "unspecified", "reserved", None)
    if transfer not in SDR_TRANSFERS and transfer not in unknown:
        raise ValueError(f"Unsupported transfer {transfer}; convert to display-referred SDR first")
    if primaries not in ("bt709",)+unknown:
        raise ValueError(f"Unsupported primaries {primaries}; convert to Rec.709 first")
    if cs not in MATRICES and cs not in unknown:
        raise ValueError(f"Unsupported source matrix {cs}")
    if (transfer in unknown or primaries in unknown) and not assume_sdr:
        raise ValueError("Missing SDR transfer/primaries; identify the provenance and pass --assume-sdr only if confirmed")
    inferred = MATRICES.get(cs)
    if matrix == "auto":
        matrix = inferred
    elif inferred and matrix != inferred:
        raise ValueError(f"Source is tagged {cs}; requested matrix conflicts with its tag")
    if not matrix:
        raise ValueError("Untagged source matrix; specify --matrix bt601 or bt709 from the known pipeline")
    inferred_range = RANGES.get(level)
    if levels == "auto":
        levels = inferred_range
    elif inferred_range and levels != inferred_range:
        raise ValueError(f"Source is tagged {level}; requested range conflicts with its tag")
    if not levels:
        raise ValueError("Untagged source range; specify --range limited or full")
    return matrix, "tv" if levels == "limited" else "pc"


def grade_video(source, output, preset, strength, matrix="auto", levels="auto", assume_sdr=False):
    source, output = Path(source).resolve(), Path(output).resolve()
    if output.exists():
        raise ValueError("Choose a new output path")
    if output.suffix.lower() != ".mp4":
        raise ValueError("Output must be an MP4")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise ValueError("Install FFmpeg and ffprobe")
    original = probe(source)
    stream = next(s for s in original["streams"] if s["codec_type"] == "video")
    if stream["width"] % 2 or stream["height"] % 2:
        raise ValueError("Use even video dimensions for yuv420p")
    if not stream.get("pix_fmt","").startswith(("yuv","yuvj")):
        raise ValueError("Use a display-referred YUV SDR source")
    matrix, levels = choose_source(stream, matrix, levels, assume_sdr)
    transfer = stream.get("color_transfer")
    transfer = transfer if transfer in SDR_TRANSFERS else "bt709"
    with tempfile.TemporaryDirectory(prefix="natural-color-") as tmp:
        write_lut(Path(tmp)/"natural.cube", preset, strength)
        filters = (f"scale=in_color_matrix={matrix}:in_range={levels}:out_range=full,"
                   "format=gbrp16le,lut3d=file=natural.cube:interp=tetrahedral,"
                   "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
                   f"setparams=range=limited:color_primaries=bt709:color_trc={transfer}:colorspace=bt709")
        # No temporal filters, framerate override, crop, soundtrack generation or trim.
        subprocess.run(["ffmpeg","-v","error","-n","-filter_threads","2","-i",str(source),
                        "-map","0:v:0","-map","0:a?","-vf",filters,
                        "-fps_mode","passthrough","-c:v","libx264","-preset","veryfast","-crf","16",
                        "-color_primaries","bt709",
                        "-color_trc",transfer,
                        "-colorspace","bt709","-color_range","tv",
                        "-c:a","copy","-movflags","+faststart+write_colr",str(output)],
                       cwd=tmp, check=True)
    result = probe(output)
    v = next(s for s in result["streams"] if s["codec_type"] == "video")
    if (v["width"], v["height"]) != (stream["width"], stream["height"]):
        raise ValueError("Output dimensions changed")
    if stream.get("nb_frames","N/A") != "N/A" and v.get("nb_frames") != stream["nb_frames"]:
        raise ValueError("Output frame count changed")
    expected_tags = {"color_space":"bt709","color_primaries":"bt709","color_transfer":transfer,"color_range":"tv"}
    if any(v.get(key) != value for key,value in expected_tags.items()):
        raise ValueError("Output color tags differ from intended display encoding")
    if stream.get("avg_frame_rate") != v.get("avg_frame_rate"):
        raise ValueError("Output average frame rate changed")
    if stream.get("duration") not in (None,"N/A") and abs(float(v["duration"])-float(stream["duration"])) > .002:
        raise ValueError("Output video duration changed")
    before_audio = [s["codec_name"] for s in original["streams"] if s["codec_type"]=="audio"]
    after_audio = [s["codec_name"] for s in result["streams"] if s["codec_type"]=="audio"]
    if before_audio != after_audio:
        raise ValueError("Output audio streams changed")
    return {"preset":preset,"strength":strength,"source_matrix":matrix,"source_range":levels,
            "assumed_sdr":assume_sdr,"width":v["width"],"height":v["height"],
            "frames":v.get("nb_frames"),"fps":v.get("avg_frame_rate"),
            "duration":v.get("duration"),"audio_streams":len(after_audio),
            "output_matrix":v.get("color_space"),"output_transfer":transfer,"visual_review":"required"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    lut = sub.add_parser("lut")
    lut.add_argument("output", type=Path)
    video = sub.add_parser("grade")
    video.add_argument("source", type=Path)
    video.add_argument("output", type=Path)
    video.add_argument("--matrix", choices=["auto","bt601","bt709"], default="auto")
    video.add_argument("--range", dest="levels", choices=["auto","limited","full"], default="auto")
    video.add_argument("--assume-sdr", action="store_true",
                       help="Use only when untagged footage is known to be display-referred Rec.709 SDR")
    for parser in (lut,video):
        parser.add_argument("--preset", choices=PRESETS, default="balanced")
        parser.add_argument("--strength", type=float, default=.65)
    a = p.parse_args()
    if not math.isfinite(a.strength) or not 0 <= a.strength <= 1:
        p.error("Strength must be a finite number from 0 to 1")
    try:
        if a.command == "lut":
            write_lut(a.output, a.preset, a.strength)
        else:
            print(json.dumps(grade_video(a.source,a.output,a.preset,a.strength,
                                        a.matrix,a.levels,a.assume_sdr),indent=2))
    except (OSError, ValueError, StopIteration, subprocess.CalledProcessError) as exc:
        p.exit(1,f"ERROR: {exc}\n")


if __name__ == "__main__":
    main()
