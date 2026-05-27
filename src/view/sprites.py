import pygame


def load_strip(path: str, frame_size: int = 128, scale: float = 1.0) -> list[pygame.Surface]:
    sheet = pygame.image.load(path).convert_alpha()
    h = sheet.get_height()
    w = sheet.get_width()
    n = max(1, w // frame_size)
    frames: list[pygame.Surface] = []
    for i in range(n):
        rect = pygame.Rect(i * frame_size, 0, frame_size, h)
        frame = sheet.subsurface(rect).copy()
        if scale != 1.0:
            new_w = max(1, int(frame.get_width() * scale))
            new_h = max(1, int(frame.get_height() * scale))
            frame = pygame.transform.smoothscale(frame, (new_w, new_h))
        frames.append(frame)
    return frames


class Animation:
    def __init__(self, frames: list[pygame.Surface], frame_duration: float = 0.1,
                 loop: bool = True):
        if not frames:
            raise ValueError("Animation needs at least one frame")
        self.frames = frames
        self.frame_duration = frame_duration
        self.loop = loop
        self.elapsed = 0.0

    def reset(self) -> None:
        self.elapsed = 0.0

    def total_duration(self) -> float:
        return self.frame_duration * len(self.frames)

    def is_done(self) -> bool:
        if self.loop:
            return False
        return self.elapsed >= self.total_duration()

    def update(self, dt: float) -> None:
        self.elapsed += dt

    def current_frame(self) -> pygame.Surface:
        idx = int(self.elapsed / self.frame_duration)
        if self.loop:
            idx = idx % len(self.frames)
        else:
            idx = min(idx, len(self.frames) - 1)
        return self.frames[idx]


class AnimationSet:
    def __init__(self):
        self._anims: dict[str, Animation] = {}
        self._flipped_cache: dict[tuple[str, int], pygame.Surface] = {}

    def add(self, state: str, frames: list[pygame.Surface], frame_duration: float = 0.1,
            loop: bool = True) -> None:
        self._anims[state] = Animation(frames, frame_duration, loop)

    def has(self, state: str) -> bool:
        return state in self._anims

    def reset(self, state: str) -> None:
        if state in self._anims:
            self._anims[state].reset()

    def update(self, state: str, dt: float) -> None:
        if state in self._anims:
            self._anims[state].update(dt)

    def get_frame(self, state: str, facing: int = 1) -> pygame.Surface:
        anim = self._anims.get(state)
        if anim is None:
            anim = next(iter(self._anims.values()))
        frame = anim.current_frame()
        if facing < 0:
            key = (state, anim.frames.index(frame))
            cached = self._flipped_cache.get(key)
            if cached is None:
                cached = pygame.transform.flip(frame, True, False)
                self._flipped_cache[key] = cached
            return cached
        return frame
