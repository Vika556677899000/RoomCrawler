import math

from src.config import PLAYER_MAX_HP, PLAYER_SPEED, PLAYER_RADIUS, PLAYER_INVULN_TIME
from src.model.entity import Entity
from src.model.inventory import Inventory
from src.model.knife import Knife
from src.model.weapon import make_pistol
from src.physics.collision import slide_circle_in_room


class Player(Entity):
    def __init__(self, x: float, y: float, max_hp: int = PLAYER_MAX_HP,
                 speed: float = PLAYER_SPEED, inventory_capacity: int = 3,
                 damage_mult: float = 1.0, ammo_mult: float = 1.0):
        super().__init__(x, y, PLAYER_RADIUS)
        self.max_hp = max_hp
        self.hp = max_hp
        self.speed = speed
        self.damage_mult = damage_mult
        self.ammo_mult = ammo_mult
        self.inventory = Inventory(capacity=inventory_capacity)
        starter = make_pistol()
        starter.damage = int(round(starter.damage * damage_mult))
        starter.ammo = int(round(starter.ammo * ammo_mult))
        self.inventory.add_weapon(starter)
        self.knife = Knife()
        self.aim = (1.0, 0.0)
        self._invuln = 0.0
        self.last_attack_kind = "ranged"
        self.is_moving = False
        self.is_dying = False
        self._dying_timer = 0.0
        self._sappuku = False

    def take_damage(self, amount: int, events=None) -> None:
        if self._invuln > 0 or not self.alive or self.is_dying:
            return
        self.hp -= amount
        self._invuln = PLAYER_INVULN_TIME
        self.trigger_hurt()
        if events is not None:
            events.publish("player_hurt", hp=self.hp, damage=amount)
        if self.hp <= 0:
            self.hp = 0
            self.kill()
            if events is not None:
                events.publish("player_dead")

    def heal(self, amount: int) -> None:
        self.hp = min(self.max_hp, self.hp + amount)

    def move(self, dx: float, dy: float, dt: float, world) -> None:
        if dx == 0 and dy == 0:
            self.is_moving = False
            return
        self.is_moving = True
        l = math.hypot(dx, dy)
        nx, ny = dx / l, dy / l
        new_x = self.x + nx * self.speed * dt
        new_y = self.y + ny * self.speed * dt
        self.x, self.y = slide_circle_in_room(self.x, self.y, self.radius, new_x, new_y, world.room)

    def has_any_ammo(self) -> bool:
        for w in self.inventory.weapons:
            if w.ammo > 0:
                return True
        return False

    def using_knife(self) -> bool:
        return not self.has_any_ammo()

    def attack(self, world, rng) -> None:
        if self.using_knife():
            self.last_attack_kind = "knife"
            if self.knife.slash(self, world):
                self.trigger_attack(0.25)
            return
        weapon = self.inventory.current
        if weapon is None or weapon.ammo <= 0:
            for i, w in enumerate(self.inventory.weapons):
                if w.ammo > 0:
                    self.inventory._index = i
                    weapon = w
                    break
        if weapon is None or weapon.ammo <= 0:
            return
        self.last_attack_kind = "ranged"
        dir_x, dir_y = self.aim
        bullets = weapon.fire(self.x, self.y, dir_x, dir_y, rng)
        for b in bullets:
            world.spawn_projectile(b)
        if bullets:
            self.trigger_attack(0.25)
            world.events.publish("player_shot", weapon=weapon.name)

    def sappuku(self, world) -> bool:
        if not self.using_knife():
            return False
        if not self.alive or self.is_dying:
            return False
        self.is_dying = True
        self._sappuku = True
        self._dying_timer = 1.1
        self.is_moving = False
        self.hp = 0
        self.trigger_hurt(0.4)
        if world.particles is not None:
            world.particles.emit(self.x, self.y, "blood", count=18)
        world.events.publish("player_hurt", hp=0, damage=self.max_hp)
        return True

    def update(self, dt: float, world) -> None:
        super().update(dt, world)
        if self._invuln > 0:
            self._invuln -= dt
        for w in self.inventory.weapons:
            w.tick(dt)
        self.knife.tick(dt)
        ax, ay = self.aim
        if ax > 0.05:
            self.facing = 1
        elif ax < -0.05:
            self.facing = -1
        self.anim_time += dt
        if self.is_dying:
            self._dying_timer -= dt
            if self._sappuku and 0.6 < self._dying_timer < 0.7 and world.particles is not None:
                world.particles.emit(self.x, self.y, "blood", count=10)
            if self._dying_timer <= 0:
                self.is_dying = False
                self.hp = 0
                self.kill()
                world.events.publish("player_dead", reason="sappuku" if self._sappuku else "hp")
