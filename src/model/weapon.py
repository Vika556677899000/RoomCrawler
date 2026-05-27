import math
import random

from src.config import (
    PISTOL_DAMAGE, PISTOL_FIRE_RATE, PISTOL_SPREAD, PISTOL_BULLET_SPEED, PISTOL_AMMO_START,
    SHOTGUN_DAMAGE, SHOTGUN_FIRE_RATE, SHOTGUN_SPREAD, SHOTGUN_PELLETS, SHOTGUN_BULLET_SPEED, SHOTGUN_AMMO_START,
    SMG_DAMAGE, SMG_FIRE_RATE, SMG_SPREAD, SMG_BULLET_SPEED, SMG_AMMO_START,
)
from src.model.projectile import Projectile


class Weapon:
    def __init__(self, name: str, damage: int, fire_rate: float, spread: float,
                 bullet_speed: float, ammo: int, pellets: int = 1):
        self.name = name
        self.damage = damage
        self.fire_rate = fire_rate
        self.spread = spread
        self.bullet_speed = bullet_speed
        self.ammo = ammo
        self.pellets = pellets
        self._cooldown = 0.0

    def can_fire(self) -> bool:
        return self._cooldown <= 0 and self.ammo > 0

    def fire(self, x: float, y: float, dir_x: float, dir_y: float,
             rng: random.Random) -> list[Projectile]:
        if not self.can_fire():
            return []
        l = math.hypot(dir_x, dir_y)
        if l < 1e-6:
            return []
        dir_x /= l
        dir_y /= l
        bullets: list[Projectile] = []
        for _ in range(self.pellets):
            angle = math.atan2(dir_y, dir_x) + (rng.random() * 2 - 1) * self.spread
            vx = math.cos(angle) * self.bullet_speed
            vy = math.sin(angle) * self.bullet_speed
            bullets.append(Projectile(x, y, vx, vy, self.damage, owner="player"))
        self.ammo -= 1
        self._cooldown = 1.0 / self.fire_rate
        return bullets

    def tick(self, dt: float) -> None:
        if self._cooldown > 0:
            self._cooldown -= dt


def make_pistol() -> Weapon:
    return Weapon("Pistol", PISTOL_DAMAGE, PISTOL_FIRE_RATE, PISTOL_SPREAD,
                  PISTOL_BULLET_SPEED, PISTOL_AMMO_START)


def make_shotgun() -> Weapon:
    return Weapon("Shotgun", SHOTGUN_DAMAGE, SHOTGUN_FIRE_RATE, SHOTGUN_SPREAD,
                  SHOTGUN_BULLET_SPEED, SHOTGUN_AMMO_START, pellets=SHOTGUN_PELLETS)


def make_smg() -> Weapon:
    return Weapon("SMG", SMG_DAMAGE, SMG_FIRE_RATE, SMG_SPREAD,
                  SMG_BULLET_SPEED, SMG_AMMO_START)
