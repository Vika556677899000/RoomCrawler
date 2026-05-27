from src.ai.pathfinding import a_star, heuristic


def test_heuristic_zero_when_same_point():
    assert heuristic((3, 5), (3, 5)) == 0


def test_path_on_empty_grid():
    def passable(x, y):
        return 0 <= x < 5 and 0 <= y < 5

    def neighbors(x, y):
        out = []
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if passable(nx, ny):
                out.append((nx, ny))
        return out

    path = a_star((0, 0), (4, 4), passable, neighbors)
    assert path[0] == (0, 0)
    assert path[-1] == (4, 4)
    assert len(path) == 9


def test_path_around_wall():
    walls = {(2, 0), (2, 1), (2, 2)}

    def passable(x, y):
        return 0 <= x < 5 and 0 <= y < 5 and (x, y) not in walls

    def neighbors(x, y):
        out = []
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if passable(nx, ny):
                out.append((nx, ny))
        return out

    path = a_star((0, 0), (4, 0), passable, neighbors)
    assert path
    for tile in path:
        assert tile not in walls


def test_no_path_when_unreachable():
    def passable(x, y):
        if x == 2:
            return False
        return 0 <= x < 5 and 0 <= y < 5

    def neighbors(x, y):
        out = []
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if passable(nx, ny):
                out.append((nx, ny))
        return out

    assert a_star((0, 0), (4, 0), passable, neighbors) == []
