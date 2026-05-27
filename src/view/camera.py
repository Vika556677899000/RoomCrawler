class Camera:
    def __init__(self, viewport_w: int, viewport_h: int):
        self.x = 0.0
        self.y = 0.0
        self.vw = viewport_w
        self.vh = viewport_h

    def follow(self, target_x: float, target_y: float, dt: float, room=None) -> None:
        ax = target_x - self.vw * 0.5
        ay = target_y - self.vh * 0.5
        if room is not None:
            rw, rh = room.pixel_size
            ax = max(0.0, min(rw - self.vw, ax))
            ay = max(0.0, min(rh - self.vh, ay))
        smooth = min(1.0, dt * 8.0)
        self.x += (ax - self.x) * smooth
        self.y += (ay - self.y) * smooth

    def world_to_screen(self, x: float, y: float) -> tuple[int, int]:
        return int(x - self.x), int(y - self.y)

    def screen_to_world(self, sx: int, sy: int) -> tuple[float, float]:
        return float(sx) + self.x, float(sy) + self.y

    def is_visible(self, x: float, y: float, r: float) -> bool:
        return (x + r >= self.x and x - r <= self.x + self.vw and
                y + r >= self.y and y - r <= self.y + self.vh)
