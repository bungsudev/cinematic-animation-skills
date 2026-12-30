import copy,json,sys,subprocess as sp,unittest,shutil,tempfile,zipfile
from pathlib import Path
from test_pipeline import SKILL, r
sys.path.insert(0,str(SKILL/'scripts'))
import production as p,media,motion

class Production(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)
        self.base=self.root/'project'
        self.files=['clock.json','clock.srt','guide.txt']
        p.stage(SKILL/'assets/stories',self.base,self.files)
        self.plan=p.read(self.base/'clock.json')
        self.lock=p.manifest(self.plan,self.base)
    def test_lock(self):
        self.assertTrue(p.review(self.plan,self.base,self.lock)['locked'])
    def test_drift(self):
        (self.base/'guide.txt').write_text('other')
        with self.assertRaises(ValueError):p.review(self.plan,self.base,self.lock)
    def test_variant(self):
        self.plan['beats'][0]['cast']['clock']='x'
        with self.assertRaises(ValueError):p.review(self.plan,self.base)
    def test_transition(self):
        self.plan['entities']['clock']['variants']['new']='sheet'
        self.plan['beats'][1]['cast']['clock']='new'
        with self.assertRaises(ValueError):p.review(self.plan,self.base)
        self.plan['beats'][1]['transition']='transformation'
        self.assertFalse(p.review(self.plan,self.base)['warnings'])
    def test_variety(self):
        for b in self.plan['beats']:b.update(framing='wide',motion='still')
        self.assertEqual(len(p.review(self.plan,self.base)['warnings']),2)
        self.plan['beats'][2]['hold']='intentional long take'
        self.assertFalse(p.review(self.plan,self.base)['warnings'])
    def test_environment(self):
        del self.plan['beats'][0]['motion']
        self.assertTrue(p.review(self.plan,self.base)['warnings'])
    def test_lock_missing(self):
        self.plan['beats'][0]['cast']={}
        with self.assertRaises(ValueError):p.review(self.plan,self.base)
    def test_local(self):
        for name in ['../secret','a/.env','/etc/passwd','file:test','./file']:
            with self.assertRaises(ValueError):p.local(self.base,name)
    def test_stage_existing(self):
        with self.assertRaises(ValueError):p.stage(self.base,self.base,['guide.txt'])
    def test_publish(self):
        a=p.publish(self.base,self.root,'Demo',self.files)
        (self.base/'guide.txt').write_text('blue')
        b=p.publish(self.base,self.root,'Demo',self.files)
        self.assertEqual(b['changes'],1)
        self.assertEqual(b['archive'],'Demo-v002.zip')
        with zipfile.ZipFile(Path(a['directory'])/a['archive']) as z:
            self.assertIsNone(z.testzip());self.assertNotEqual(z.read('Demo/guide.txt'),b'blue')
    def test_publish_invalid(self):
        with self.assertRaises(ValueError):p.publish(self.base,self.root,'../Demo',self.files)
    def test_srt(self):
        self.assertEqual(media.srt('\ufeff1\r\n00:00:00,010 --> 00:00:00,121\r\nHalo\r\nDunia'),[(10,121,'Halo\nDunia')])
    def test_invalid_srt(self):
        for v in ['','00:00:80,001 --> 00:00:90,000\nTest','00:00:00,090 --> 00:00:00,002\nok']:
            with self.assertRaises(ValueError):media.srt(v)
    def test_overlap(self):
        with self.assertRaises(ValueError):media.srt('00:00:00,000 --> 00:00:03,000\nA\n\n00:00:02,000 --> 00:00:04,000\nB')
    def test_align(self):
        t=dict(fps=24,frames=72,cues=media.cues(self.base/'clock.srt',24,3))
        self.assertTrue(media.alignment(self.plan,t)['ok'])
        del self.plan['beats'][1]['subtitles']
        self.assertFalse(media.alignment(self.plan,t)['ok'])
        self.plan['beats'][1]['subtitles']=[1]
        with self.assertRaises(ValueError):media.alignment(self.plan,t)
    def test_tail(self):
        with self.assertRaises(ValueError):media.cues(self.base/'clock.srt',24,2)
    def test_controls(self):
        data=r.load(SKILL/'assets/examples/dusk.json')
        self.assertEqual(r.validate(data),6)
        for group,key,val in [('camera','fStop',0),('lighting','splitTone',2),('lighting','softbox',False)]:
            d=copy.deepcopy(data);d['shots'][0][group][key]=val
            with self.assertRaises(r.ValidationError):r.validate(d)
    def test_blender_only(self):
        data=r.load(SKILL/'assets/examples/dusk.json');data['shots'][0]['engine']='three'
        with self.assertRaises(r.ValidationError):r.validate(data)
    def test_scatter_limits(self):
        data=r.load(SKILL/'assets/examples/dusk.json')
        next(o for o in data['shots'][0]['objects'] if 'scatter' in o)['scatter']['count']=2001
        with self.assertRaises(r.ValidationError):r.validate(data)
    def test_cycle(self):
        self.assertAlmostEqual(motion.cycle([0],[1],72,72)[0],0)
        self.assertAlmostEqual(motion.cycle([0],[1],18,72)[0],1)
        s=r.load(SKILL/'assets/examples/motion.json')
        s['shots'][0]['objects'][-1]['cycle']['cycles']=100
        with self.assertRaises(r.ValidationError):r.validate(s)
    def test_curve(self):
        self.assertEqual(motion.path([0,0],[2,0],.5,[1,2],True),(1.,1.))
        self.assertEqual(motion.path([1],[2],1,None,True),(2.,))
    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'requires FFmpeg')
    def test_mux_loop(self):
        v=self.root/'v.mp4';a=self.root/'a.wav';out=self.root/'mux.mp4'
        sp.run(['ffmpeg','-v','error','-f','lavfi','-i','color=blue:size=96x160:rate=24:duration=3','-c:v','libx264',str(v)],check=True)
        sp.run(['ffmpeg','-v','error','-f','lavfi','-i','anullsrc=sample_rate=48000:duration=3',str(a)],check=True)
        sub=self.base/'clock.srt'
        self.assertEqual(media.timing(a,sub,24)['frames'],72)
        media.finish(v,out,a,sub)
        self.assertEqual(media.stream(media.probe(out),'subtitle')['codec_name'],'mov_text')
        self.assertTrue(media.verify(out,loop=True,need_audio=True,expected=72,aspect='3:5')['ok'])
        self.assertFalse(media.verify(out,expected=74)['ok'])
        self.assertFalse(media.verify(v,need_audio=True)['ok'])
        with self.assertRaises(ValueError):media.finish(v,out,a,sub)
