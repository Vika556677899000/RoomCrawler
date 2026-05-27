from src.config import PICKUP_RADIUS, HEALTH_PACK_HEAL, AMMO_PACK_AMOUNT, META_COIN_VALUE
from src.model.entity import Entity
from src.model.weapon import make_pistol, make_shotgun, make_smg


class Pickup(Entity):
    kind = "pickup"

    def __init__(self, x: float, y: float):
        super().__init__(x, y, PICKUP_RADIUS)

    def apply(self, player, world) -> None:
        pass


class HealthPack(Pickup):
    kind = "health"

    def apply(self, player, world) -> None:
        player.heal(HEALTH_PACK_HEAL)
        world.events.publish("pickup_taken", kind=self.kind)


class AmmoPickup(Pickup):
    kind = "ammo"

    def apply(self, player, world) -> None:
        player.inventory.add_ammo(AMMO_PACK_AMOUNT)
        world.events.publish("pickup_taken", kind=self.kind)


class WeaponDrop(Pickup):
    kind = "weapon"

    def __init__(self, x: float, y: float, weapon_name: str):
        super().__init__(x, y)
        self.weapon_name = weapon_name

    def apply(self, player, world) -> None:
        factory = {"Pistol": make_pistol, "Shotgun": make_shotgun, "SMG": make_smg}.get(self.weapon_name)
        if factory is not None:
            player.inventory.add_weapon(factory())
            world.events.publish("pickup_taken", kind=self.kind, weapon=self.weapon_name)


class MetaCoin(Pickup):
    kind = "coin"

    def apply(self, player, world) -> None:
        world.meta_coins += META_COIN_VALUE
        world.events.publish("pickup_taken", kind=self.kind)
