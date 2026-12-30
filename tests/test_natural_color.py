import hashlib
import importlib.util
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SKILL=Path(__file__).resolve().parents[1]/"plugins/cinematic-animation/skills/cinematic-animation"
spec=importlib.util.spec_from_file_location("natural",SKILL/"scripts/natural.py")
natural=importlib.util.module_from_spec(spec)
spec.loader.exec_module(natural)
TAGGED={"color_space":"bt709","color_range":"tv","color_transfer":"bt709","color_primaries":"bt709"}

class NaturalColorTests(unittest.TestCase):
    def test_zero_strength_identity(self):
        for preset in natural.PRESETS:
            self.assertEqual(natural.grade_rgb(.17,.5,.9,0,preset),(.17,.5,.9))

    def test_neutral_balanced(self):
        for intensity in (0,.1,.5,.75,1):
            rgb=natural.grade_rgb(*([intensity]*3),.65,"balanced")
            self.assertAlmostEqual(rgb[0],rgb[1])
            self.assertAlmostEqual(rgb[1],rgb[2])

    def test_output_bounds(self):
        for preset in natural.PRESETS:
            for r in (0,.25,.5,1):
                for g in (0,.25,.5,1):
                    for b in (0,.25,.5,1):
                        self.assertTrue(all(0<=c<=1 for c in natural.grade_rgb(r,g,b,1,preset)))
        with self.assertRaises(ValueError):
            natural.grade_rgb(.5,.6,.7,math.nan)

    def test_harbor_red_separation(self):
        r,g,b=natural.grade_rgb(.75,.20,.10,1,"harbor-night")
        self.assertGreater(r,g)
        self.assertLess(r-g,.55)

    def test_luts_match_generator(self):
        with tempfile.TemporaryDirectory() as folder:
            for preset in natural.PRESETS:
                p=Path(folder)/(preset+".cube")
                natural.write_lut(p,preset,1)
                self.assertEqual(p.read_bytes(),(SKILL/"assets/luts"/p.name).read_bytes())
                self.assertEqual(len(p.read_text().splitlines()),33**3+2)

    def test_tagged_input(self):
        self.assertEqual(natural.choose_source(TAGGED,"auto","auto",False),("bt709","tv"))
        with self.assertRaises(ValueError):
            natural.choose_source(TAGGED,"bt601","auto",False)

    def test_untagged_input(self):
        with self.assertRaises(ValueError):
            natural.choose_source({},"auto","auto",False)
        self.assertEqual(natural.choose_source({},"bt601","limited",True),("bt601","tv"))
        with self.assertRaises(ValueError):
            natural.choose_source({},"auto","auto",True)

    def test_hdr_rejected(self):
        for transfer in ("smpte2084","arib-std-b67"):
            with self.assertRaises(ValueError):
                natural.choose_source(dict(TAGGED,color_transfer=transfer),"auto","auto",True)
        with self.assertRaises(ValueError):
            natural.choose_source(dict(TAGGED,color_primaries="bt2020"),"auto","auto",True)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg unavailable")
    def test_mp4_roundtrip(self):
        def run(*args):
            return subprocess.check_output(args)
        def audio_hash(p):
            return run("ffmpeg","-v","error","-i",str(p),"-map","0:a","-c:a","copy","-f","hash","-")
        with tempfile.TemporaryDirectory() as folder:
            a,b=Path(folder)/"a.mp4",Path(folder)/"b.mp4"
            run("ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=160x96:rate=8:duration=1",
                "-f","lavfi","-i","anoisesrc=duration=1:sample_rate=48000:amplitude=.01:seed=3",
                "-vf","setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                "-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-t","1",str(a))
            result=natural.grade_video(a,b,"balanced",.5)
            self.assertEqual((result["width"],result["height"],result["frames"],result["fps"]),(160,96,"8","8/1"))
            self.assertAlmostEqual(float(result["duration"]),1)
            self.assertEqual(audio_hash(a),audio_hash(b))
            self.assertEqual(result["output_matrix"],"bt709")
            self.assertEqual(result["output_transfer"],"bt709")

if __name__=="__main__":
    unittest.main()
