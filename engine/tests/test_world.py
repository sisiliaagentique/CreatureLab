import json
import math
import unittest

import mujoco as mj
import numpy as np

from creaturelab.physics.model import DT, targets
from creaturelab.physics.world import World


class WorldTests(unittest.TestCase):
    def setUp(self):
        self.world = World()

    def test_free_root_eight_servos_and_ground_clearance(self):
        w = self.world
        self.assertEqual((w.model.nq, w.model.nu), (15, 8))
        self.assertEqual(w.data.ncon, 0)
        self.assertTrue((w.model.body_mass[1:] > 0).all())
        self.assertEqual(len(w.health()["geoms"]), 22)

    def test_motor_bounds_over_cycle(self):
        limits = self.world.model.actuator_ctrlrange
        for drive in (0, 0.55, 1):
            for i in range(500):
                ctrl = np.array(targets(i * DT, drive))
                self.assertTrue(np.all((limits[:, 0] <= ctrl) & (ctrl <= limits[:, 1])))

    def test_snapshot_matches_mujoco_after_integration(self):
        w = self.world
        w.advance(375)
        frame = w.snapshot()
        self.assertEqual(frame["time"], 0.75)
        for i, pose in zip(w.indices, frame["poses"], strict=True):
            np.testing.assert_allclose(pose[:3], w.data.geom_xpos[i], atol=1e-10)
            mat = np.empty(9)
            mj.mju_quat2Mat(mat, np.array(pose[3:]))
            np.testing.assert_allclose(mat, w.data.geom_xmat[i], atol=1e-10)

    def test_motion_contact_and_stability(self):
        w = self.world
        start = w.snapshot()
        samples = []
        for _ in range(80):
            w.advance(50)
            samples.append(w.snapshot())
        self.assertTrue(any(f["contacts"] > 0 for f in samples))
        self.assertTrue(all(f["height"] > 0.50 for f in samples))
        self.assertGreater(math.dist(start["joints"], samples[-1]["joints"]), 0.05)
        json.dumps(samples, allow_nan=False)

    def test_reset_and_sampling_do_not_change_integration(self):
        w = self.world
        w.advance(1000)
        expected = w.snapshot()
        w.reset()
        self.assertEqual(w.ticks, 0)
        for _ in range(100):
            w.advance(10)
            w.snapshot()
        np.testing.assert_allclose(w.snapshot()["poses"], expected["poses"], atol=1e-8)
