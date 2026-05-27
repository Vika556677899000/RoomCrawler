import heapq


def heuristic(a: tuple[int, int], b: tuple[int, int]) -> float:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_star(start: tuple[int, int],
           goal: tuple[int, int],
           passable,
           neighbors,
           max_nodes: int = 4000) -> list[tuple[int, int]]:
    if start == goal:
        return [start]
    if not passable(*goal):
        return []

    open_heap: list[tuple[float, int, tuple[int, int]]] = []
    counter = 0
    heapq.heappush(open_heap, (heuristic(start, goal), counter, start))
    came_from: dict[tuple[int, int], tuple[int, int]] = {}
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    closed: set[tuple[int, int]] = set()
    expanded = 0

    while open_heap:
        _, _, current = heapq.heappop(open_heap)
        if current in closed:
            continue
        if current == goal:
            return _reconstruct(came_from, current)
        closed.add(current)
        expanded += 1
        if expanded > max_nodes:
            return []

        for nx, ny in neighbors(*current):
            nb = (nx, ny)
            if nb in closed:
                continue
            tentative = g_score[current] + 1.0
            if tentative < g_score.get(nb, float("inf")):
                came_from[nb] = current
                g_score[nb] = tentative
                f = tentative + heuristic(nb, goal)
                counter += 1
                heapq.heappush(open_heap, (f, counter, nb))

    return []


def _reconstruct(came_from: dict, current: tuple[int, int]) -> list[tuple[int, int]]:
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path
