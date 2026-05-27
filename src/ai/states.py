import math

from src.ai.fsm import State
from src.ai.pathfinding import a_star
from src.ai.steering import boids_step
from src.config import TILE_SIZE, ENEMY_PROJECTILE_SPEED, ENEMY_PROJECTILE_DAMAGE
from src.model.projectile import Projectile


def _distance(a, b) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def _move_along_path(enemy, world, dt: float) -> None:
    if not enemy.path:
        return
    target = enemy.path[0]
    tx, ty = world.room.tile_to_world_center(*target)
    dx = tx - enemy.x
    dy = ty - enemy.y
    d = math.hypot(dx, dy)
    if d < 4.0:
        enemy.path.pop(0)
        return
    nx = dx / d
    ny = dy / d
    new_x = enemy.x + nx * enemy.speed * dt
    new_y = enemy.y + ny * enemy.speed * dt
    from src.physics.collision import slide_circle_in_room
    enemy.x, enemy.y = slide_circle_in_room(
        enemy.x, enemy.y, enemy.radius, new_x, new_y, world.room
    )


def _repath(enemy, world) -> None:
    sx, sy = world.room.world_to_tile(enemy.x, enemy.y)
    gx, gy = world.room.world_to_tile(world.player.x, world.player.y)
    enemy.path = a_star(
        (sx, sy), (gx, gy),
        passable=world.room.is_passable,
        neighbors=world.room.neighbors_passable,
    )
    if enemy.path:
        enemy.path.pop(0)
    enemy.repath_timer = 0.4


class IdleState(State):
    def __init__(self):
        super().__init__("idle")

    def update(self, owner, dt: float) -> None:
        pass


class ChaseState(State):
    def __init__(self):
        super().__init__("chase")

    def enter(self, owner) -> None:
        owner.repath_timer = 0.0

    def update(self, owner, dt: float) -> None:
        owner.repath_timer -= dt
        if owner.repath_timer <= 0:
            _repath(owner, owner.world)
        _move_along_path(owner, owner.world, dt)


class MeleeAttackState(State):
    def __init__(self):
        super().__init__("attack")
        self._timer = 0.0

    def enter(self, owner) -> None:
        self._timer = 0.0

    def update(self, owner, dt: float) -> None:
        self._timer += dt
        if self._timer >= 0.5:
            self._timer = 0.0
            if _distance(owner, owner.world.player) <= owner.radius + owner.world.player.radius + 4:
                owner.trigger_attack(0.4)
                owner.world.player.take_damage(owner.damage, owner.world.events)


class RangerKiteState(State):
    def __init__(self):
        super().__init__("kite")

    def update(self, owner, dt: float) -> None:
        from src.config import RANGER_PREFERRED_DIST
        from src.physics.collision import slide_circle_in_room
        d = _distance(owner, owner.world.player)
        dx = owner.x - owner.world.player.x
        dy = owner.y - owner.world.player.y
        l = math.hypot(dx, dy)
        if l < 1e-6:
            return
        if d < RANGER_PREFERRED_DIST - 20:
            mx, my = dx / l, dy / l
        elif d > RANGER_PREFERRED_DIST + 20:
            mx, my = -dx / l, -dy / l
        else:
            mx, my = -dy / l, dx / l
        new_x = owner.x + mx * owner.speed * dt
        new_y = owner.y + my * owner.speed * dt
        owner.x, owner.y = slide_circle_in_room(
            owner.x, owner.y, owner.radius, new_x, new_y, owner.world.room
        )


class RangerShootState(State):
    def __init__(self):
        super().__init__("shoot")

    def enter(self, owner) -> None:
        owner.fire_cooldown = 0.5

    def update(self, owner, dt: float) -> None:
        owner.fire_cooldown -= dt
        if owner.fire_cooldown <= 0:
            owner.fire_cooldown = 1.0 / owner.fire_rate
            self._shoot(owner)

    def _shoot(self, owner) -> None:
        dx = owner.world.player.x - owner.x
        dy = owner.world.player.y - owner.y
        l = math.hypot(dx, dy)
        if l < 1e-6:
            return
        vx = dx / l * ENEMY_PROJECTILE_SPEED
        vy = dy / l * ENEMY_PROJECTILE_SPEED
        bullet = Projectile(owner.x, owner.y, vx, vy,
                            ENEMY_PROJECTILE_DAMAGE, owner="enemy",
                            radius=4.0, lifetime=2.0)
        owner.world.spawn_projectile(bullet)
        owner.trigger_attack(0.30)


class SwarmState(State):
    def __init__(self):
        super().__init__("swarm")

    def update(self, owner, dt: float) -> None:
        from src.physics.collision import slide_circle_in_room
        world = owner.world
        neighbors_pos = []
        neighbors_vel = []
        for other in world.enemies:
            if other is owner or not other.alive or other.kind != "swarm":
                continue
            if (other.x - owner.x) ** 2 + (other.y - owner.y) ** 2 < 70 * 70:
                neighbors_pos.append((other.x, other.y))
                neighbors_vel.append((other.vx, other.vy))
        vx, vy = boids_step(
            owner.x, owner.y,
            neighbors_pos, neighbors_vel,
            (world.player.x, world.player.y),
            owner.speed,
        )
        owner.vx, owner.vy = vx, vy
        new_x = owner.x + vx * dt
        new_y = owner.y + vy * dt
        owner.x, owner.y = slide_circle_in_room(
            owner.x, owner.y, owner.radius, new_x, new_y, world.room
        )
        if _distance(owner, world.player) <= owner.radius + world.player.radius + 2:
            owner.contact_timer -= dt
            if owner.contact_timer <= 0:
                owner.contact_timer = 0.5
                owner.trigger_attack(0.3)
                world.player.take_damage(owner.damage, world.events)


class DeadState(State):
    def __init__(self):
        super().__init__("dead")

    def enter(self, owner) -> None:
        owner.kill()
