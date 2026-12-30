import copy, importlib.util, json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PLUGIN=ROOT/"plugins/cinematic-animation"
SKILL=PLUGIN/"skills/cinematic-animation"
spec=importlib.util.spec_from_file_location("render",SKILL/"scripts/render.py")
r=importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
class PipelineTests(unittest.TestCase):
    def setUp(self): self.scene=r.load(SKILL/"assets/examples/smoke.json")
    def bad(self,edit):
        edit(self.scene)
        with self.assertRaises(r.ValidationError): r.validate(self.scene)
    def test_examples(self):
        for p in (SKILL/"assets/examples").glob("*.json"): self.assertGreater(r.validate(r.load(p)),0)
    def test_odd_size(self): self.bad(lambda d:d.update(width=321))
    def test_infinite(self): self.bad(lambda d:d["shots"][0]["camera"].update(lens=float("inf")))
    def test_injection(self): self.bad(lambda d:d["shots"][0].update(id="../evil"))
    def test_duplicate(self): self.bad(lambda d:d["shots"].append(copy.deepcopy(d["shots"][0])))
    def test_invalid_engine(self): self.bad(lambda d:d["shots"][0].update(engine="shell"))
    def test_invalid_frames(self): self.bad(lambda d:d["shots"][0].update(duration=.23))
    def test_negative_object_extent(self): self.bad(lambda d:d["shots"][0]["objects"][0].update(size=[1,-1,1]))
    def test_missing_field(self): self.bad(lambda d:d.pop("title"))
    def test_bool_number(self): self.bad(lambda d:d.update(fps=True))
    def test_unknown_file_url(self): self.bad(lambda d:d["shots"][0]["objects"][0].update(url="https://example.org"))
    def test_manifests(self):
        plugin=json.loads((PLUGIN/"plugin.json").read_text()); claude=json.loads((PLUGIN/".claude-plugin/plugin.json").read_text())
        for k in ("name","version"): self.assertEqual(plugin[k],claude[k])
        for path in [ROOT/".agents/plugins/marketplace.json",ROOT/".claude-plugin/marketplace.json"]:
            cat=json.loads(path.read_text()); entry=cat["plugins"][0]; source=entry["source"]
            self.assertEqual(entry["name"],plugin["name"])
            self.assertEqual((ROOT/(source["path"] if isinstance(source,dict) else source)).resolve(),PLUGIN)
        self.assertTrue((SKILL/"SKILL.md").read_text().startswith("---\nname: cinematic-animation\n"))
    def test_preview_frame_count(self): self.assertEqual(r.validate(self.scene),2)
if __name__=="__main__": unittest.main()
