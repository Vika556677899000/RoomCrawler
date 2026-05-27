import random
from collections import deque

from src.model.room import (
    GRASS, PATH, WOOD, ROOF_RED, ROOF_BROWN, ROOF_GREEN,
    PASSABLE_TILES,
)


ROOF_CHOICES = (ROOF_RED, ROOF_BROWN, ROOF_GREEN)


def generate_village(width: int, height: int, rng: random.Random) -> list[list[int]]:
    grid = [[GRASS] * width for _ in range(height)]
    _frame_walls(grid, width, height)
    placed: list[tuple[int, int, int, int]] = []
    _place_buildings(grid, placed, width, height, rng)
    _sprinkle_paths(grid, width, height, rng)
    _add_porches(grid, placed, width, height, rng)
    _ensure_connectivity(grid, width, height)
    return grid


def _frame_walls(grid: list[list[int]], width: int, height: int) -> None:
    for x in range(width):
        grid[0][x] = ROOF_BROWN
        grid[height - 1][x] = ROOF_BROWN
    for y in range(height):
        grid[y][0] = ROOF_BROWN
        grid[y][width - 1] = ROOF_BROWN


def _place_buildings(grid: list[list[int]], placed: list,
                      width: int, height: int, rng: random.Random) -> None:
    margin = 2
    target_buildings = (width * height) // 30
    attempts = target_buildings * 12
    for _ in range(attempts):
        if len(placed) >= target_buildings:
            break
        bw = rng.randint(2, 6)
        bh = rng.randint(2, 5)
        bx = rng.randint(margin, width - bw - margin)
        by = rng.randint(margin, height - bh - margin)
        if _overlaps(placed, bx - 1, by - 1, bw + 2, bh + 2):
            continue
        roof = rng.choices(ROOF_CHOICES, weights=(4, 5, 2))[0]
        for y in range(by, by + bh):
            for x in range(bx, bx + bw):
                grid[y][x] = roof
        placed.append((bx, by, bw, bh))


def _overlaps(placed: list, x: int, y: int, w: int, h: int) -> bool:
    for px, py, pw, ph in placed:
        if not (x + w <= px or x >= px + pw or y + h <= py or y >= py + ph):
            return True
    return False


def _sprinkle_paths(grid: list[list[int]], width: int, height: int,
                     rng: random.Random) -> None:
    clusters = (width * height) // 90
    for _ in range(clusters):
        cx = rng.randint(2, width - 3)
        cy = rng.randint(2, height - 3)
        size = rng.randint(2, 4)
        for _ in range(size):
            if 1 < cx < width - 1 and 1 < cy < height - 1 and grid[cy][cx] == GRASS:
                grid[cy][cx] = PATH
            cx += rng.choice((-1, 0, 1))
            cy += rng.choice((-1, 0, 1))


def _add_porches(grid: list[list[int]], placed: list,
                  width: int, height: int, rng: random.Random) -> None:
    for bx, by, bw, bh in placed:
        if rng.random() > 0.35:
            continue
        side = rng.choice(("top", "bottom", "left", "right"))
        if side == "top" and by - 1 > 0:
            for x in range(bx, bx + bw):
                if grid[by - 1][x] == GRASS:
                    grid[by - 1][x] = WOOD
        elif side == "bottom" and by + bh < height - 1:
            for x in range(bx, bx + bw):
                if grid[by + bh][x] == GRASS:
                    grid[by + bh][x] = WOOD
        elif side == "left" and bx - 1 > 0:
            for y in range(by, by + bh):
                if grid[y][bx - 1] == GRASS:
                    grid[y][bx - 1] = WOOD
        elif side == "right" and bx + bw < width - 1:
            for y in range(by, by + bh):
                if grid[y][bx + bw] == GRASS:
                    grid[y][bx + bw] = WOOD


def _ensure_connectivity(grid: list[list[int]], width: int, height: int) -> None:
    visited = [[False] * width for _ in range(height)]
    best: set[tuple[int, int]] = set()
    for y in range(height):
        for x in range(width):
            if visited[y][x] or grid[y][x] not in PASSABLE_TILES:
                continue
            region: set[tuple[int, int]] = set()
            q = deque()
            q.append((x, y))
            visited[y][x] = True
            while q:
                cx, cy = q.popleft()
                region.add((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if (0 <= nx < width and 0 <= ny < height
                            and not visited[ny][nx]
                            and grid[ny][nx] in PASSABLE_TILES):
                        visited[ny][nx] = True
                        q.append((nx, ny))
            if len(region) > len(best):
                best = region
    if not best:
        return
    for y in range(height):
        for x in range(width):
            if grid[y][x] in PASSABLE_TILES and (x, y) not in best:
                grid[y][x] = ROOF_BROWN
