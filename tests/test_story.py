import unittest,json,sys,math
from pathlib import Path
SKILL=Path(__file__).resolve().parents[1]/"plugins/cinematic-animation/skills/cinematic-animation"
sys.path.insert(0,str(SKILL/"scripts"))
from story import compile_story,audit,unique
from animate import timeline
def load(n):return json.loads((SKILL/f"assets/stories/{n}.json").read_text())
class TestStory(unittest.TestCase):
    def setUp(self):
        self.d=load("door")
        self.data=load("contact")
    def test_continuity(self):
        a,b,c=compile_story(self.d)["cues"]
        self.assertEqual(a["after"],b["before"])
        self.assertEqual(c["after"]["door"],"terbuka")
        self.assertEqual(c["stop"],120)
    def test_range(self):
        samples=list(timeline(load("dew")))
        self.assertEqual([x[1] for x in samples],list(range(144)))
        self.assertEqual(samples[64][0]["id"],"ripple")
        self.assertEqual(samples[63][2],1)
        self.assertEqual(samples[64][2],0)
    def test_discontinuity(self):
        self.d['beats'][1]['changes']['door'][0]='tertutup'
        with self.assertRaises(ValueError):compile_story(self.d)
    def test_bad_duration(self):
        self.d['frames']=121
        with self.assertRaises(ValueError):compile_story(self.d)
    def test_unknown_actor(self):
        self.d['beats'][0]['subjects'].append("typo")
        with self.assertRaises(ValueError):compile_story(self.d)
    def test_duplicate_key(self):
        with self.assertRaises(ValueError):json.loads('{"a":1,"a":2}',object_pairs_hook=unique)
    def test_contact_release(self):
        self.assertTrue(audit(**self.data)["ok"])
    def test_failure_frame(self):
        self.data["samples"][1]["palm"][2]+=.1
        r=audit(**self.data)
        self.assertFalse(r["ok"])
        self.assertEqual(r["checks"]["grasp"]["first_failure"],1)
    def test_no_release(self):
        self.data['samples'][2]['palm']=self.data['samples'][2]['handle']
        self.assertFalse(audit(**self.data)["ok"])
    def test_gaps(self):
        del self.data['samples'][1]
        with self.assertRaises(ValueError):audit(**self.data)
    def test_nonfinite(self):
        self.data["samples"][0]["palm"][0]=math.nan
        with self.assertRaises(ValueError):audit(**self.data)
    def test_distance(self):
        r=audit([dict(frame=0,a=[0,1,2],b=[0,1,5],v=.5)],1,[
            dict(id='span',a='a',b='b',kind='distance',target=3,tol=0),
            dict(id='fade',a='v',kind='value',target=.5,tol=0)])
        self.assertTrue(r['ok'])
if __name__=='__main__':unittest.main()
