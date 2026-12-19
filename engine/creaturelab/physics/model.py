"""K-01: an eight-axis quadruped with a free trunk and four spherical toes."""

from math import pi, sin, tau

DT = 0.002
CONTROL_STRIDE = 10
LEGS = (("FL", 1, 1), ("FR", 1, -1), ("RL", -1, 1), ("RR", -1, -1))


def targets(time: float, drive: float) -> list[float]:
    # Alternating diagonal pairs. Angles in radians. A positive knee bends back.
    out = []
    for _, front, side in LEGS:
        phase = tau * 1.6 * time + (pi if front * side < 0 else 0)
        lift = max(0.0, sin(phase))
        knee = 0.6 + drive * 0.53 * lift
        hip = -knee / 2 + drive * 0.27 * sin(phase + pi / 2)
        out.extend((hip, knee))
    return out


def model_xml() -> str:
    limbs = []
    actuators = []
    for name, front, side in LEGS:
        limbs.append(f"""
        <body name="{name}" pos="{front * 0.285} {side * 0.218} -0.02">
          <joint name="{name}_hip" range="-1.12 0.8"/>
          <geom name="{name}_pivot" type="sphere" size=".082" mass=".08"/>
          <geom name="{name}_thigh" type="capsule" size=".057 .156" pos="0 0 -.156" mass=".31"/>
          <body name="{name}_shin" pos="0 0 -.312">
            <joint name="{name}_knee" range=".04 1.65"/>
            <geom name="{name}_bearing" type="sphere" size=".069" mass=".065"/>
            <geom name="{name}_tibia" type="capsule" size=".043 .156" pos="0 0 -.156" mass=".19"/>
            <geom name="{name}_toe" type="sphere" size=".066" pos="0 0 -.312" mass=".08"/>
          </body>
        </body>""")
        actuators.append(f"""
        <position joint="{name}_hip" ctrlrange="-1.12 0.8"/>
        <position joint="{name}_knee" ctrlrange=".04 1.65"/>""")
    return f"""<mujoco model="K-01">
      <compiler angle="radian" autolimits="true"/>
      <option timestep="{DT}" integrator="implicitfast" gravity="0 0 -9.81"/>
      <default>
        <joint type="hinge" axis="0 1 0" damping="0.8" armature=".012"/>
        <geom friction="1.1 .01 .001" contype="2" conaffinity="1"/>
        <position kp="95" kv="3.5" forcerange="-14 14"/>
      </default>
      <worldbody>
        <geom name="floor" type="plane" size="0 0 .1" contype="1" conaffinity="2"/>
        <body name="trunk" pos="0 0 .735">
          <freejoint/>
          <geom name="shell" type="box" size=".39 .163 .112" mass="2.85"/>
          <geom name="snout" type="box" pos=".406 0 .008" size=".06 .135 .079" mass=".14"/>
          {''.join(limbs)}
        </body>
      </worldbody>
      <actuator>{''.join(actuators)}</actuator>
    </mujoco>"""
