import random

from src.config import WAVE_BASE_ENEMIES, WAVE_GROWTH
from src.model.enemy import MeleeEnemy, RangerEnemy, SwarmEnemy, BossEnemy


class WaveSpec:
    def __init__(self, index: int, enemy_counts: dict[str, int]):
        self.index = index
        self.enemy_counts = enemy_counts


class WaveSpawner:
    def __init__(self, world, rng: random.Random):
        self._world = world
        self._rng = rng

    def build_wave(self, index: int) -> WaveSpec:
        total = int(WAVE_BASE_ENEMIES * (WAVE_GROWTH ** (index - 1)))
        counts = {"melee": 0, "ranger": 0, "swarm": 0, "boss": 0}
        if index % 5 == 0:
            counts["boss"] = 1
            total = max(1, total - 4)
        if index <= 1:
            counts["melee"] = total
        elif index <= 3:
            counts["melee"] = max(1, total // 2)
            counts["ranger"] = total - counts["melee"]
        else:
            counts["melee"] = max(1, total // 3)
            counts["ranger"] = max(1, total // 3)
            counts["swarm"] = total - counts["melee"] - counts["ranger"]
        return WaveSpec(index, counts)

    def spawn(self, spec: WaveSpec) -> None:
        room = self._world.room
        spawn_zones = self._spawn_tiles(room)
        for kind, count in spec.enemy_counts.items():
            for _ in range(count):
                tx, ty = self._rng.choice(spawn_zones)
                wx, wy = room.tile_to_world_center(tx, ty)
                enemy = self._make(kind, wx, wy)
                self._world.spawn_enemy(enemy)

    def _make(self, kind: str, x: float, y: float):
        if kind == "melee":
            return MeleeEnemy(x, y)
        if kind == "ranger":
            return RangerEnemy(x, y)
        if kind == "swarm":
            return SwarmEnemy(x, y)
        if kind == "boss":
            return BossEnemy(x, y)
        return MeleeEnemy(x, y)

    def _spawn_tiles(self, room) -> list[tuple[int, int]]:
        w, h = room.size
        candidates = []
        psx, psy = room.player_start
        for ty in range(h):
            for tx in range(w):
                if not room.is_passable(tx, ty):
                    continue
                if abs(tx - psx) + abs(ty - psy) >= 8:
                    candidates.append((tx, ty))
        if not candidates:
            for ty in range(h):
                for tx in range(w):
                    if room.is_passable(tx, ty) and (tx, ty) != (psx, psy):
                        candidates.append((tx, ty))
        return candidates or [(psx + 5, psy)]
