# SPDX-License-Identifier: MIT
"""KoiRig land/sea. Exact parity: bench/landsea sim.py JuniorLandTouring/SeaCraft.

A=left (+1) D=right (-1), dt=1/60 cap 0.1, yaw0=-Z, fwd=(-sin,-cos).
Sea drag: accel = throttle*4.0 - 0.35*v - 0.02*v*|v| (no x0.1 factor;
terminal 7.880168 m/s). Speed-factor denominators land /2.0, sea /2.5.
Order per tick: speed update+clamp, yaw, position (+current sea), buoyancy.
API note: Craft.step(steer, throttle) -- argument order kept for existing
callers; sim.py uses step(throttle, steer). Values are trit {-1,0,1}.
"""
import math
DT = 1 / 60
DT_CAP = 0.1


def steer_trit(key):
    return 1 if key in ("KeyA", "A", "left") else -1 if key in ("KeyD", "D", "right") else 0


class Craft:
    def __init__(self, kind="land", x=0.0, z=0.0, current=(0.0, 0.0)):
        self.kind = kind
        self.x, self.z, self.y, self.yaw, self.speed, self.vy = x, z, 0.0, 0.0, 0.0, 0.0
        self.current = current
        self.turn = 1.6 if kind == "land" else 1.1
        self.max_speed = 8.0 if kind == "land" else 10.0
        self.step_count = 0

    def step(self, steer, throttle, dt=DT):
        assert throttle in (-1, 0, 1) and steer in (-1, 0, 1), "trit inputs only"
        dt = min(dt, DT_CAP)
        if self.kind == "land":
            self.speed += throttle * 6.0 * dt
            self.speed = max(-self.max_speed / 2, min(self.max_speed, self.speed))
            if throttle == 0:  # rolling friction
                self.speed *= max(0.0, 1.0 - 1.5 * dt)
            sf = max(-1.0, min(1.0, self.speed / 2.0))
        else:
            self.speed += (throttle * 4.0 - 0.35 * self.speed
                           - 0.02 * self.speed * abs(self.speed)) * dt
            self.speed = max(-self.max_speed / 2, min(self.max_speed, self.speed))
            sf = max(-1.0, min(1.0, self.speed / 2.5))
        self.yaw += steer * self.turn * sf * dt
        fx, fz = -math.sin(self.yaw), -math.cos(self.yaw)
        cx, cz = self.current if self.kind == "sea" else (0.0, 0.0)
        self.x += (fx * self.speed + cx) * dt
        self.z += (fz * self.speed + cz) * dt
        if self.kind == "sea":  # buoyancy damped spring to waterline y=0
            self.vy += (-18.0 * self.y - 6.0 * self.vy) * dt
            self.y += self.vy * dt
        self.step_count += 1
        return self.pose()

    def pose(self):
        return {"kind": self.kind, "x": round(self.x, 6), "y": round(self.y, 6),
                "z": round(self.z, 6), "yaw": round(self.yaw, 6),
                "speed": round(self.speed, 6), "vy": round(self.vy, 6),
                "forward": [round(-math.sin(self.yaw), 6), round(-math.cos(self.yaw), 6)]}
