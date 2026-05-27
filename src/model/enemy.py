import math

from src.ai.fsm import FSM
from src.ai.states import (
    IdleState, ChaseState, MeleeAttackState,
    RangerKiteState, RangerShootState, SwarmState, DeadState,
)
from src.config import (
    MELEE_HP, MELEE_SPEED, MELEE_DAMAGE, MELEE_RADIUS,
    RANGER_HP, RANGER_SPEED, RANGER_DAMAGE, RANGER_RADIUS, RANGER_FIRE_RATE, RANGER_PREFERRED_DIST,
    SWARM_HP, SWARM_SPEED, SWARM_DAMAGE, SWARM_RADIUS,
    BOSS_HP, BOSS_SPEED, BOSS_DAMAGE, BOSS_RADIUS,
)
from src.model.entity import Entity


class Enemy(Entity):
    kind = "enemy"

    def __init__(self, x: float, y: float, hp: int, speed: float, damage: int, radius: float):
        super().__init__(x, y, radius)
        self.max_hp = hp
        self.hp = hp
        self.speed = speed
        self.damage = damage
        self.world = None
        self.fsm: FSM | None = None
        self.path: list[tuple[int, int]] = []
        self.repath_timer = 0.0

    def attach(self, world) -> None:
        self.world = world
        self._build_fsm()

    def _build_fsm(self) -> None:
        raise NotImplementedError

    def take_damage(self, amount: int) -> None:
        if not self.alive:
            return
        self.hp -= amount
        self.trigger_hurt()
        if self.hp <= 0:
            self.hp = 0
            if self.fsm is not None and "dead" in self.fsm._states:
                self.fsm.force("dead")
            else:
                self.kill()
            if self.world is not None:
                self.world.events.publish("enemy_killed", x=self.x, y=self.y, kind=self.kind)

    def update(self, dt: float, world) -> None:
        super().update(dt, world)
        if self.fsm is not None and self.alive:
            self.fsm.update(dt)
        if self.world is not None and self.world.player.alive:
            self.update_facing_to(self.world.player.x)
        self.anim_time += dt


class MeleeEnemy(Enemy):
    kind = "melee"

    def __init__(self, x: float, y: float):
        super().__init__(x, y, MELEE_HP, MELEE_SPEED, MELEE_DAMAGE, MELEE_RADIUS)

    def _build_fsm(self) -> None:
        fsm = FSM(self)
        fsm.add_state(IdleState())
        fsm.add_state(ChaseState())
        fsm.add_state(MeleeAttackState())
        fsm.add_state(DeadState())

        def see_player(o):
            return o.world is not None and o.world.player.alive

        def in_attack(o):
            d = math.hypot(o.world.player.x - o.x, o.world.player.y - o.y)
            return d <= o.radius + o.world.player.radius + 4

        def out_of_attack(o):
            d = math.hypot(o.world.player.x - o.x, o.world.player.y - o.y)
            return d > o.radius + o.world.player.radius + 8

        fsm.add_transition("idle", "chase", see_player)
        fsm.add_transition("chase", "attack", in_attack)
        fsm.add_transition("attack", "chase", out_of_attack)
        fsm.set_initial("chase")
        self.fsm = fsm


class RangerEnemy(Enemy):
    kind = "ranger"

    def __init__(self, x: float, y: float):
        super().__init__(x, y, RANGER_HP, RANGER_SPEED, RANGER_DAMAGE, RANGER_RADIUS)
        self.fire_rate = RANGER_FIRE_RATE
        self.fire_cooldown = 0.0

    def _build_fsm(self) -> None:
        fsm = FSM(self)
        fsm.add_state(IdleState())
        fsm.add_state(ChaseState())
        fsm.add_state(RangerKiteState())
        fsm.add_state(RangerShootState())
        fsm.add_state(DeadState())

        def see_player(o):
            return o.world is not None and o.world.player.alive

        def in_range(o):
            d = math.hypot(o.world.player.x - o.x, o.world.player.y - o.y)
            return d <= RANGER_PREFERRED_DIST + 80

        def out_of_range(o):
            d = math.hypot(o.world.player.x - o.x, o.world.player.y - o.y)
            return d > RANGER_PREFERRED_DIST + 120

        def near_preferred(o):
            d = math.hypot(o.world.player.x - o.x, o.world.player.y - o.y)
            return abs(d - RANGER_PREFERRED_DIST) < 40

        def far_from_preferred(o):
            d = math.hypot(o.world.player.x - o.x, o.world.player.y - o.y)
            return abs(d - RANGER_PREFERRED_DIST) >= 60

        fsm.add_transition("idle", "chase", see_player)
        fsm.add_transition("chase", "kite", in_range)
        fsm.add_transition("kite", "chase", out_of_range)
        fsm.add_transition("kite", "shoot", near_preferred)
        fsm.add_transition("shoot", "kite", far_from_preferred)
        fsm.set_initial("chase")
        self.fsm = fsm


class SwarmEnemy(Enemy):
    kind = "swarm"

    def __init__(self, x: float, y: float):
        super().__init__(x, y, SWARM_HP, SWARM_SPEED, SWARM_DAMAGE, SWARM_RADIUS)
        self.vx = 0.0
        self.vy = 0.0
        self.contact_timer = 0.0

    def _build_fsm(self) -> None:
        fsm = FSM(self)
        fsm.add_state(IdleState())
        fsm.add_state(SwarmState())
        fsm.add_state(DeadState())

        def see_player(o):
            return o.world is not None and o.world.player.alive

        fsm.add_transition("idle", "swarm", see_player)
        fsm.set_initial("swarm")
        self.fsm = fsm


class BossEnemy(Enemy):
    kind = "boss"

    def __init__(self, x: float, y: float):
        super().__init__(x, y, BOSS_HP, BOSS_SPEED, BOSS_DAMAGE, BOSS_RADIUS)

    def _build_fsm(self) -> None:
        fsm = FSM(self)
        fsm.add_state(IdleState())
        fsm.add_state(ChaseState())
        fsm.add_state(MeleeAttackState())
        fsm.add_state(DeadState())

        def see_player(o):
            return o.world is not None and o.world.player.alive

        def in_attack(o):
            d = math.hypot(o.world.player.x - o.x, o.world.player.y - o.y)
            return d <= o.radius + o.world.player.radius + 6

        def out_of_attack(o):
            d = math.hypot(o.world.player.x - o.x, o.world.player.y - o.y)
            return d > o.radius + o.world.player.radius + 14

        fsm.add_transition("idle", "chase", see_player)
        fsm.add_transition("chase", "attack", in_attack)
        fsm.add_transition("attack", "chase", out_of_attack)
        fsm.set_initial("chase")
        self.fsm = fsm
