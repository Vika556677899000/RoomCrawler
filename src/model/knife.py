import math

from src.config import (
    KNIFE_DAMAGE, KNIFE_FIRE_RATE, KNIFE_RANGE, KNIFE_CONE_HALF_ANGLE,
)


class Knife:
    name = "Knife"

    def __init__(self):
        self.damage = KNIFE_DAMAGE
        self.fire_rate = KNIFE_FIRE_RATE
        self.range = KNIFE_RANGE
        self.cone_half_angle = KNIFE_CONE_HALF_ANGLE
        self.ammo = -1
        self._cooldown = 0.0

    def can_fire(self) -> bool:
        return self._cooldown <= 0.0

    def slash(self, player, world) -> bool:
        if not self.can_fire():
            return False
        ax, ay = player.aim
        cos_threshold = math.cos(self.cone_half_angle)
        hit_any = False
        for e in world.enemies:
            if not e.alive:
                continue
            dx = e.x - player.x
            dy = e.y - player.y
            d = math.hypot(dx, dy)
            if d > self.range + e.radius:
                continue
            if d < 1e-3:
                e.take_damage(self.damage)
                hit_any = True
                continue
            ndx, ndy = dx / d, dy / d
            if ndx * ax + ndy * ay >= cos_threshold:
                e.take_damage(self.damage)
                hit_any = True
        if world.particles is not None:
            sx = player.x + ax * (player.radius + 6)
            sy = player.y + ay * (player.radius + 6)
            world.particles.emit(sx, sy, "spark", count=8)
        self._cooldown = 1.0 / self.fire_rate
        world.events.publish("knife_slash", hit=hit_any)
        return True

    def tick(self, dt: float) -> None:
        if self._cooldown > 0:
            self._cooldown -= dt
