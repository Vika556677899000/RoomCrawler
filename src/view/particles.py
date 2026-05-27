import math
import random


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color", "size")

    def __init__(self, x, y, vx, vy, life, color, size):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.color = color
        self.size = size


class ParticleSystem:
    def __init__(self, rng: random.Random | None = None):
        self._particles: list[Particle] = []
        self._rng = rng or random.Random()

    def emit(self, x: float, y: float, kind: str, count: int = 8) -> None:
        if kind == "blood":
            color = (220, 60, 60)
            speed = (40, 140)
            life = (0.3, 0.7)
            size = 2
        elif kind == "spark":
            color = (255, 220, 80)
            speed = (60, 200)
            life = (0.15, 0.35)
            size = 2
        elif kind == "death":
            color = (200, 200, 220)
            speed = (60, 180)
            life = (0.4, 0.9)
            size = 3
        else:
            color = (220, 220, 220)
            speed = (40, 100)
            life = (0.2, 0.5)
            size = 2

        for _ in range(count):
            angle = self._rng.uniform(0.0, math.tau)
            spd = self._rng.uniform(*speed)
            vx = math.cos(angle) * spd
            vy = math.sin(angle) * spd
            l = self._rng.uniform(*life)
            self._particles.append(Particle(x, y, vx, vy, l, color, size))

    def update(self, dt: float) -> None:
        for p in self._particles:
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vx *= 0.92
            p.vy *= 0.92
            p.life -= dt
        self._particles = [p for p in self._particles if p.life > 0]

    @property
    def particles(self) -> list[Particle]:
        return self._particles
