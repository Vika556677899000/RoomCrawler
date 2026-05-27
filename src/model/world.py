import math
import random

from src.config import WAVE_COUNT
from src.physics.collision import circle_intersects


class World:
    def __init__(self, room, player, events, rng: random.Random | None = None):
        self.room = room
        self.player = player
        self.events = events
        self.rng = rng or random.Random()
        self.enemies: list = []
        self.pickups: list = []
        self.projectiles: list = []
        self.particles = None
        self.wave_index = 0
        self.wave_total = WAVE_COUNT
        self.meta_coins = 0
        self.between_waves = False
        self.run_finished = False
        self.run_won = False

    def spawn_enemy(self, enemy) -> None:
        enemy.attach(self)
        self.enemies.append(enemy)

    def spawn_pickup(self, pickup) -> None:
        self.pickups.append(pickup)

    def spawn_projectile(self, projectile) -> None:
        self.projectiles.append(projectile)

    def update(self, dt: float) -> None:
        if not self.player.alive:
            return

        self.player.update(dt, self)

        for e in self.enemies:
            if e.alive:
                e.update(dt, self)

        for p in self.projectiles:
            if p.alive:
                p.update(dt, self)

        self._handle_projectile_hits()
        self._handle_pickups()
        self._cull_dead()

    def _handle_projectile_hits(self) -> None:
        for p in self.projectiles:
            if not p.alive:
                continue
            if p.owner == "player":
                for e in self.enemies:
                    if e.alive and circle_intersects(p.x, p.y, p.radius, e.x, e.y, e.radius):
                        e.take_damage(p.damage)
                        p.kill()
                        break
            elif p.owner == "enemy":
                pl = self.player
                if pl.alive and circle_intersects(p.x, p.y, p.radius, pl.x, pl.y, pl.radius):
                    pl.take_damage(p.damage, self.events)
                    p.kill()

    def _handle_pickups(self) -> None:
        pl = self.player
        for pick in self.pickups:
            if not pick.alive:
                continue
            if circle_intersects(pl.x, pl.y, pl.radius, pick.x, pick.y, pick.radius):
                pick.apply(pl, self)
                pick.kill()

    def _cull_dead(self) -> None:
        self.enemies = [e for e in self.enemies if e.alive]
        self.projectiles = [p for p in self.projectiles if p.alive]
        self.pickups = [p for p in self.pickups if p.alive]

    def all_enemies_dead(self) -> bool:
        return not any(e.alive for e in self.enemies)
