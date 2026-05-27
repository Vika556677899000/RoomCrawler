from src.model.entity import Entity
from src.physics.collision import _circle_blocked


class Projectile(Entity):
    def __init__(self, x: float, y: float, vx: float, vy: float,
                 damage: int, owner: str, radius: float = 3.0,
                 lifetime: float = 1.5):
        super().__init__(x, y, radius)
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.owner = owner
        self.lifetime = lifetime

    def update(self, dt: float, world) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()
            return
        if _circle_blocked(self.x, self.y, self.radius, world.room):
            self.kill()
