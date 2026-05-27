import random

from src.gen.cellular import generate_cave, step, initial_fill, FLOOR, WALL


def test_initial_fill_size():
    rng = random.Random(123)
    g = initial_fill(20, 10, 0.45, rng)
    assert len(g) == 10
    assert all(len(row) == 20 for row in g)
    assert all(c in (FLOOR, WALL) for row in g for c in row)


def test_initial_fill_borders_are_walls():
    rng = random.Random(7)
    g = initial_fill(8, 6, 0.0, rng)
    for x in range(8):
        assert g[0][x] == WALL
        assert g[5][x] == WALL
    for y in range(6):
        assert g[y][0] == WALL
        assert g[y][7] == WALL


def test_step_is_deterministic_for_fixed_input():
    rng = random.Random(42)
    g = initial_fill(15, 15, 0.5, rng)
    a = step(g)
    b = step(g)
    assert a == b


def test_generate_cave_returns_some_floor_and_walls():
    rng = random.Random(1)
    g = generate_cave(40, 25, 4, 0.45, rng)
    flat = [c for row in g for c in row]
    assert WALL in flat
    assert FLOOR in flat
