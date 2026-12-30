import copy, unittest
from test_pipeline import r, SKILL

class RealismTests(unittest.TestCase):
    def setUp(self):
        self.data=r.load(SKILL/"assets/examples/warm-night.json")
        self.shot=self.data["shots"][0]
        self.light=self.shot["lighting"]

    def test_both_engines(self):
        for engine in ("three","blender"):
            self.shot["engine"]=engine
            self.assertEqual(r.validate(self.data),4)

    def test_lighting_bounds(self):
        for key,v in [("exposure",7),("shadowExtent",0),("sunAngle",-1),("samples",True),("shadowCenter",[1,1])]:
            d=copy.deepcopy(self.data)
            d['shots'][0]['lighting'][key]=v
            with self.assertRaises(r.ValidationError): r.validate(d)

    def test_shadows(self):
        self.light["points"][0]["castShadow"]="yes"
        with self.assertRaises(r.ValidationError): r.validate(self.data)

    def test_variation(self):
        self.shot["objects"][0]["material"]["variation"]=1.01
        with self.assertRaises(r.ValidationError): r.validate(self.data)

    def test_web_shadow_budget(self):
        self.light["points"]*=3
        self.assertEqual(r.validate(self.data),4)
        self.shot["engine"]="three"
        with self.assertRaises(r.ValidationError): r.validate(self.data)
