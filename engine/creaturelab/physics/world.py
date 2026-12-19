"""All poses are world-space transforms of the actual MuJoCo collision geoms."""

import os
import platform
import sys
import time

# The sidecar never creates a graphics context.
os.environ["MUJOCO_GL"] = "disable"

import mujoco as mj
import numpy as np

from creaturelab import __version__
from creaturelab.physics.model import CONTROL_STRIDE, DT, model_xml, targets

SHAPES = {
    mj.mjtGeom.mjGEOM_BOX: "box",
    mj.mjtGeom.mjGEOM_CAPSULE: "capsule",
    mj.mjtGeom.mjGEOM_SPHERE: "sphere",
}


class World:
    def __init__(self):
        self.model = mj.MjModel.from_xml_string(model_xml())
        self.data = mj.MjData(self.model)
        self.indices = range(1, self.model.ngeom)  # Skip the floor.
        self.drive = 0.55
        self.reset()

    def reset(self):
        mj.mj_resetData(self.model, self.data)
        self.data.qpos[7:] = targets(0.0, 0)
        self.data.ctrl[:] = self.data.qpos[7:]
        self.ticks = 0
        self.running = False
        mj.mj_forward(self.model, self.data)

    def advance(self, count: int):
        for _ in range(count):
            if self.ticks % CONTROL_STRIDE == 0:
                self.data.ctrl[:] = targets(self.ticks * DT, self.drive)
            mj.mj_step(self.model, self.data)
            self.ticks += 1
        if not (np.isfinite(self.data.qpos).all() and np.isfinite(self.data.qvel).all()):
            raise ArithmeticError("nonfinite state")
        if abs(self.data.time - self.ticks * DT) > 1e-5:
            raise ArithmeticError("solver reset")

    def snapshot(self):
        # mj_step leaves derived fields at the previous step. Refresh before sampling.
        d = self.data
        mj.mj_forward(self.model, d)
        poses = []
        quat = np.empty(4)
        for i in self.indices:
            mj.mju_mat2Quat(quat, d.geom_xmat[i])
            poses.append([*d.geom_xpos[i].tolist(), *quat.tolist()])
        return {
            "ticks": self.ticks, "time": self.ticks * DT, "running": self.running,
            "drive": self.drive, "contacts": d.ncon, "height": float(d.qpos[2]),
            "joints": d.qpos[7:].tolist(), "poses": poses,
        }

    def health(self):
        m = self.model
        return {
            "engine": __version__, "python": sys.version.split()[0], "mujoco": mj.__version__,
            "os": platform.system(), "arch": platform.machine(), "cpus": os.cpu_count(),
            "dt": DT, "stride": CONTROL_STRIDE, "motors": m.nu,
            "mass": float(m.body_mass.sum()), "model": "K-01", "seed": None,
            "geoms": [
                {"name": m.geom(i).name, "shape": SHAPES[m.geom_type[i]],
                 "size": m.geom_size[i].tolist()} for i in self.indices
            ],
        }


def benchmark(steps: int = 10000):
    world = World()
    world.advance(500)
    world.reset()
    started = time.perf_counter()
    world.advance(steps)
    elapsed = time.perf_counter() - started
    return {
        "conditions": {k: v for k, v in world.health().items() if k != "geoms"},
        "steps": steps, "seconds": elapsed, "steps_per_second": steps / elapsed,
        "final_height_m": world.snapshot()["height"], "drive": world.drive,
    }
