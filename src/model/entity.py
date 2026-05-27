class Entity:
    _next_id = 0

    def __init__(self, x: float, y: float, radius: float):
        Entity._next_id += 1
        self._id = Entity._next_id
        self.x = x
        self.y = y
        self.radius = radius
        self._alive = True
        self.facing = 1
        self.anim_state = "idle"
        self.anim_time = 0.0
        self.hurt_timer = 0.0
        self.attack_timer = 0.0

    @property
    def id(self) -> int:
        return self._id

    @property
    def alive(self) -> bool:
        return self._alive

    def kill(self) -> None:
        self._alive = False

    def update(self, dt: float, world) -> None:
        if self.hurt_timer > 0:
            self.hurt_timer -= dt
        if self.attack_timer > 0:
            self.attack_timer -= dt

    def trigger_hurt(self, duration: float = 0.25) -> None:
        self.hurt_timer = duration

    def trigger_attack(self, duration: float = 0.25) -> None:
        self.attack_timer = duration

    def update_facing_to(self, target_x: float) -> None:
        if target_x > self.x + 1.0:
            self.facing = 1
        elif target_x < self.x - 1.0:
            self.facing = -1
