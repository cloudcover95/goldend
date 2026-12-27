import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "JuniorHome" / "bench" / "landsea"))
from goldend.koirig import Craft
from sim import JuniorLandTouring, Pose, SeaCraft


class T(unittest.TestCase):
    def _run(self, kind, sim, seq):
        c = Craft(kind, x=sim.pose.x, z=sim.pose.z,
                  current=getattr(sim, "current", (0.0, 0.0)))
        c.y, c.vy = sim.pose.y, getattr(sim, "vy", 0.0)
        for throttle, steer in seq:
            c.step(steer, throttle)          # koirig API order
            sim.step(throttle, steer)        # sim API order
            self.assertAlmostEqual(c.speed, sim.speed, places=12)
            self.assertAlmostEqual(c.yaw, sim.pose.yaw, places=12)
            self.assertAlmostEqual(c.x, sim.pose.x, places=12)
            self.assertAlmostEqual(c.z, sim.pose.z, places=12)
            self.assertAlmostEqual(c.y, sim.pose.y, places=12)
        return c, sim

    def test_sea_drag_parity_600(self):
        c, s = self._run("sea", SeaCraft(), [(1, 1)] * 600)
        self.assertAlmostEqual(c.speed, 7.867285, places=6)  # was 9.990833 pre-fix

    def test_sea_current_buoyancy_reverse(self):
        sim = SeaCraft(pose=Pose(x=20.0, y=0.8, z=0.0), current=(0.3, 0.0))
        sim.vy = 2.5
        self._run("sea", sim, [(1, 0)] * 120 + [(0, 1)] * 60 + [(-1, -1)] * 120)

    def test_land_parity_friction_reverse(self):
        self._run("land", JuniorLandTouring(), [(1, 1)] * 300 + [(0, 0)] * 120 + [(-1, -1)] * 120)


if __name__ == "__main__":
    unittest.main()
