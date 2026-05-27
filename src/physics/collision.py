class AABB:
    __slots__ = ("x", "y", "w", "h")

    def __init__(self, x: float, y: float, w: float, h: float):
        self.x = x
        self.y = y
        self.w = w
        self.h = h

    def intersects(self, other: "AABB") -> bool:
        return (self.x < other.x + other.w and
                self.x + self.w > other.x and
                self.y < other.y + other.h and
                self.y + self.h > other.y)

    def contains_point(self, px: float, py: float) -> bool:
        return (self.x <= px < self.x + self.w and
                self.y <= py < self.y + self.h)

    def center(self) -> tuple[float, float]:
        return self.x + self.w * 0.5, self.y + self.h * 0.5


def circle_intersects(ax: float, ay: float, ar: float,
                       bx: float, by: float, br: float) -> bool:
    dx = ax - bx
    dy = ay - by
    r = ar + br
    return dx * dx + dy * dy <= r * r


def slide_circle_in_room(cx: float, cy: float, r: float,
                          new_cx: float, new_cy: float, room) -> tuple[float, float]:
    from src.config import TILE_SIZE
    rx = _slide_axis(cx, new_cx, cy, r, room, axis_x=True)
    ry = _slide_axis(cy, new_cy, rx, r, room, axis_x=False)
    return rx, ry


def _slide_axis(old: float, new: float, other: float, r: float, room, axis_x: bool) -> float:
    from src.config import TILE_SIZE
    if axis_x:
        cx, cy = new, other
    else:
        cx, cy = other, new

    if not _circle_blocked(cx, cy, r, room):
        return new

    step = 1.0 if new > old else -1.0
    cur = old
    while True:
        nxt = cur + step
        if (step > 0 and nxt > new) or (step < 0 and nxt < new):
            break
        if axis_x:
            test_x, test_y = nxt, other
        else:
            test_x, test_y = other, nxt
        if _circle_blocked(test_x, test_y, r, room):
            return cur
        cur = nxt
    return cur


def _circle_blocked(cx: float, cy: float, r: float, room) -> bool:
    from src.config import TILE_SIZE
    from src.model.room import tile_is_wall
    min_x = int((cx - r) // TILE_SIZE)
    max_x = int((cx + r) // TILE_SIZE)
    min_y = int((cy - r) // TILE_SIZE)
    max_y = int((cy + r) // TILE_SIZE)
    for ty in range(min_y, max_y + 1):
        for tx in range(min_x, max_x + 1):
            if tile_is_wall(room.tile(tx, ty)):
                tile_left = tx * TILE_SIZE
                tile_top = ty * TILE_SIZE
                closest_x = max(tile_left, min(cx, tile_left + TILE_SIZE))
                closest_y = max(tile_top, min(cy, tile_top + TILE_SIZE))
                ddx = cx - closest_x
                ddy = cy - closest_y
                if ddx * ddx + ddy * ddy < r * r:
                    return True
    return False
