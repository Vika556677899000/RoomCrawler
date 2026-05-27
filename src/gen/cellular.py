from collections import deque
import random


WALL = 1
FLOOR = 0


def initial_fill(width: int, height: int, fill_probability: float, rng: random.Random) -> list[list[int]]:
    grid = [[WALL] * width for _ in range(height)]
    for y in range(height):
        for x in range(width):
            if x == 0 or y == 0 or x == width - 1 or y == height - 1:
                grid[y][x] = WALL
            elif rng.random() < fill_probability:
                grid[y][x] = WALL
            else:
                grid[y][x] = FLOOR
    return grid


def _wall_neighbors(grid: list[list[int]], x: int, y: int) -> int:
    h = len(grid)
    w = len(grid[0])
    n = 0
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            nx, ny = x + dx, y + dy
            if nx < 0 or ny < 0 or nx >= w or ny >= h:
                n += 1
            elif grid[ny][nx] == WALL:
                n += 1
    return n


def step(grid: list[list[int]], birth_threshold: int = 5, survive_threshold: int = 4) -> list[list[int]]:
    h = len(grid)
    w = len(grid[0])
    new = [[FLOOR] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            walls = _wall_neighbors(grid, x, y)
            if grid[y][x] == WALL:
                new[y][x] = WALL if walls >= survive_threshold else FLOOR
            else:
                new[y][x] = WALL if walls >= birth_threshold else FLOOR
            if x == 0 or y == 0 or x == w - 1 or y == h - 1:
                new[y][x] = WALL
    return new


def largest_connected_region(grid: list[list[int]]) -> set[tuple[int, int]]:
    h = len(grid)
    w = len(grid[0])
    visited = [[False] * w for _ in range(h)]
    best: set[tuple[int, int]] = set()
    for y in range(h):
        for x in range(w):
            if grid[y][x] != FLOOR or visited[y][x]:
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
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx] and grid[ny][nx] == FLOOR:
                        visited[ny][nx] = True
                        q.append((nx, ny))
            if len(region) > len(best):
                best = region
    return best


def generate_cave(width: int, height: int, iterations: int,
                   fill_probability: float, rng: random.Random) -> list[list[int]]:
    grid = initial_fill(width, height, fill_probability, rng)
    for _ in range(iterations):
        grid = step(grid)
    region = largest_connected_region(grid)
    if region:
        for y in range(height):
            for x in range(width):
                if (x, y) not in region:
                    grid[y][x] = WALL
    return grid
