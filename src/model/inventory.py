from src.model.weapon import Weapon, make_pistol, make_shotgun, make_smg


WEAPON_FACTORY = {
    "Pistol": make_pistol,
    "Shotgun": make_shotgun,
    "SMG": make_smg,
}


class Inventory:
    def __init__(self, capacity: int = 3):
        self._capacity = capacity
        self._weapons: list[Weapon] = []
        self._index = 0
        self._perks: list[str] = []

    @property
    def weapons(self) -> list[Weapon]:
        return list(self._weapons)

    @property
    def current(self) -> Weapon | None:
        if not self._weapons:
            return None
        return self._weapons[self._index]

    @property
    def perks(self) -> list[str]:
        return list(self._perks)

    def add_weapon(self, weapon: Weapon) -> bool:
        for existing in self._weapons:
            if existing.name == weapon.name:
                existing.ammo += weapon.ammo
                return False
        if len(self._weapons) >= self._capacity:
            self._weapons[self._index] = weapon
            return True
        self._weapons.append(weapon)
        self._index = len(self._weapons) - 1
        return True

    def cycle(self) -> None:
        if not self._weapons:
            return
        self._index = (self._index + 1) % len(self._weapons)

    def add_ammo(self, amount: int) -> None:
        if self.current is not None:
            self.current.ammo += amount

    def add_perk(self, perk: str) -> None:
        self._perks.append(perk)
