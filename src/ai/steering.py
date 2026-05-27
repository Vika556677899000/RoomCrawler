import math


def _length(vx: float, vy: float) -> float:
    return math.hypot(vx, vy)


def _normalize(vx: float, vy: float) -> tuple[float, float]:
    l = math.hypot(vx, vy)
    if l < 1e-6:
        return 0.0, 0.0
    return vx / l, vy / l


def seek(px: float, py: float, tx: float, ty: float, max_speed: float) -> tuple[float, float]:
    nx, ny = _normalize(tx - px, ty - py)
    return nx * max_speed, ny * max_speed


def flee(px: float, py: float, tx: float, ty: float, max_speed: float) -> tuple[float, float]:
    nx, ny = _normalize(px - tx, py - ty)
    return nx * max_speed, ny * max_speed


def separation(px: float, py: float, neighbors, radius: float) -> tuple[float, float]:
    sx = 0.0
    sy = 0.0
    for nx, ny in neighbors:
        dx = px - nx
        dy = py - ny
        d = math.hypot(dx, dy)
        if 0.0 < d < radius:
            sx += dx / d
            sy += dy / d
    return sx, sy


def alignment(neighbors_velocities) -> tuple[float, float]:
    sx = 0.0
    sy = 0.0
    n = 0
    for vx, vy in neighbors_velocities:
        sx += vx
        sy += vy
        n += 1
    if n == 0:
        return 0.0, 0.0
    return _normalize(sx / n, sy / n)


def cohesion(px: float, py: float, neighbors) -> tuple[float, float]:
    sx = 0.0
    sy = 0.0
    n = 0
    for nx, ny in neighbors:
        sx += nx
        sy += ny
        n += 1
    if n == 0:
        return 0.0, 0.0
    cx = sx / n
    cy = sy / n
    return _normalize(cx - px, cy - py)


def boids_step(px: float, py: float,
                neighbor_positions, neighbor_velocities,
                target: tuple[float, float],
                max_speed: float,
                weights: dict | None = None) -> tuple[float, float]:
    w = {"sep": 1.6, "ali": 0.6, "coh": 0.5, "seek": 1.2}
    if weights:
        w.update(weights)

    sep_x, sep_y = separation(px, py, neighbor_positions, 26.0)
    ali_x, ali_y = alignment(neighbor_velocities)
    coh_x, coh_y = cohesion(px, py, neighbor_positions)
    sk_x, sk_y = seek(px, py, target[0], target[1], 1.0)

    vx = sep_x * w["sep"] + ali_x * w["ali"] + coh_x * w["coh"] + sk_x * w["seek"]
    vy = sep_y * w["sep"] + ali_y * w["ali"] + coh_y * w["coh"] + sk_y * w["seek"]

    l = math.hypot(vx, vy)
    if l < 1e-6:
        return 0.0, 0.0
    return vx / l * max_speed, vy / l * max_speed
