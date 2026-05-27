from src.config import TILE_SIZE


GRASS = 0
ROOF_RED = 1
HAZARD = 2
SPAWNER = 3
PATH = 4
WOOD = 5
ROOF_BROWN = 6
ROOF_GREEN = 7

FLOOR = GRASS
WALL = ROOF_RED

PASSABLE_TILES = {GRASS, PATH, WOOD, HAZARD, SPAWNER}
WALL_TILES = {ROOF_RED, ROOF_BROWN, ROOF_GREEN}


def tile_passable(value: int) -> bool:
    return value in PASSABLE_TILES


def tile_is_wall(value: int) -> bool:
    return value in WALL_TILES


class Room:
    def __init__(self, width: int, height: int):
        self._w = width
        self._h = height
        self._tiles = [[GRASS] * width for _ in range(height)]
        self._spawn_points: list[tuple[int, int]] = []
        self._player_start: tuple[int, int] = (0, 0)

    @property
    def size(self) -> tuple[int, int]:
        return self._w, self._h

    @property
    def pixel_size(self) -> tuple[int, int]:
        return self._w * TILE_SIZE, self._h * TILE_SIZE

    @property
    def player_start(self) -> tuple[int, int]:
        return self._player_start

    @player_start.setter
    def player_start(self, value: tuple[int, int]) -> None:
        self._player_start = value

    @property
    def spawn_points(self) -> list[tuple[int, int]]:
        return list(self._spawn_points)

    def set_spawn_points(self, points: list[tuple[int, int]]) -> None:
        self._spawn_points = list(points)

    def tile(self, x: int, y: int) -> int:
        if 0 <= x < self._w and 0 <= y < self._h:
            return self._tiles[y][x]
        return ROOF_BROWN

    def set_tile(self, x: int, y: int, value: int) -> None:
        if 0 <= x < self._w and 0 <= y < self._h:
            self._tiles[y][x] = value

    def is_passable(self, x: int, y: int) -> bool:
        return self.tile(x, y) in PASSABLE_TILES

    def neighbors_passable(self, x: int, y: int) -> list[tuple[int, int]]:
        out = []
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if self.is_passable(nx, ny):
                out.append((nx, ny))
        return out

    @classmethod
    def from_grid(cls, grid: list[list[int]]) -> "Room":
        h = len(grid)
        w = len(grid[0])
        room = cls(w, h)
        for y in range(h):
            for x in range(w):
                room._tiles[y][x] = ROOF_RED if grid[y][x] == 1 else GRASS
        return room

    @classmethod
    def from_tile_grid(cls, grid: list[list[int]]) -> "Room":
        h = len(grid)
        w = len(grid[0])
        room = cls(w, h)
        for y in range(h):
            for x in range(w):
                room._tiles[y][x] = grid[y][x]
        return room

    def random_floor_tile(self, rng) -> tuple[int, int]:
        for _ in range(500):
            x = rng.randint(1, self._w - 2)
            y = rng.randint(1, self._h - 2)
            if self.is_passable(x, y):
                return x, y
        for y in range(self._h):
            for x in range(self._w):
                if self.is_passable(x, y):
                    return x, y
        return (1, 1)

    def world_to_tile(self, wx: float, wy: float) -> tuple[int, int]:
        return int(wx // TILE_SIZE), int(wy // TILE_SIZE)

    def tile_to_world_center(self, tx: int, ty: int) -> tuple[float, float]:
        return tx * TILE_SIZE + TILE_SIZE * 0.5, ty * TILE_SIZE + TILE_SIZE * 0.5
