import unittest,math,json
from pathlib import Path
from kinematics import ik,fk,pose
class KinematicsTests(unittest.TestCase):
    def test_roundtrip(self):
        for bend in (-1,1):
            _,foot=fk((85,95),ik((85,95),(15,-150),bend))
            self.assertAlmostEqual(foot[0],15)
            self.assertAlmostEqual(foot[1],-150)
    def test_unreachable(self):
        with self.assertRaises(ValueError):ik((85,95),(0,-200),1)
    def test_stand(self):
        p=json.loads(Path(__file__).with_name("parameters.json").read_text())
        for leg in pose(p,160)["legs"].values():
            self.assertAlmostEqual(leg["foot"][2],0)
    def test_motion(self):
        p=json.loads(Path(__file__).with_name("parameters.json").read_text())
        for k in range(24):
            for leg in pose(p,160,20,2*math.pi*k/24)["legs"].values():
                self.assertGreaterEqual(leg["foot"][2],-1e-9)
if __name__=="__main__":unittest.main()
