import os

from src.util.paths import resource_path
from src.view.sprites import AnimationSet, load_strip


SPRITES_ROOT = resource_path("sprites")


CHARACTER_DIRS = {
    "player":  ("soldier",  "Soldier_1"),
    "melee":   ("samurai",  "Fighter"),
    "ranger":  ("soldier",  "Soldier_2"),
    "swarm":   ("samurai",  "Shinobi"),
    "boss":    ("samurai",  "Samurai"),
}


SOLDIER_STATES = {
    "idle":   ("Idle.png",     0.13, True),
    "run":    ("Run.png",      0.08, True),
    "attack": ("Shot_1.png",   0.07, False),
    "hurt":   ("Hurt.png",     0.10, False),
    "dead":   ("Dead.png",     0.16, False),
}

SAMURAI_STATES = {
    "idle":   ("Idle.png",     0.13, True),
    "run":    ("Run.png",      0.08, True),
    "attack": ("Attack_1.png", 0.07, False),
    "hurt":   ("Hurt.png",     0.10, False),
    "dead":   ("Dead.png",     0.16, False),
}


SCALE_PER_KIND = {
    "player": 0.45,
    "melee":  0.45,
    "ranger": 0.45,
    "swarm":  0.40,
    "boss":   0.60,
}


class AssetManager:
    def __init__(self):
        self._sets: dict[str, AnimationSet] = {}

    def load_all(self) -> None:
        for kind, (pack, character) in CHARACTER_DIRS.items():
            path = os.path.join(SPRITES_ROOT, pack, character)
            states_def = SOLDIER_STATES if pack == "soldier" else SAMURAI_STATES
            scale = SCALE_PER_KIND.get(kind, 0.45)
            anim_set = AnimationSet()
            for state, (filename, frame_duration, loop) in states_def.items():
                full = os.path.join(path, filename)
                if not os.path.exists(full):
                    continue
                frames = load_strip(full, scale=scale)
                anim_set.add(state, frames, frame_duration=frame_duration, loop=loop)
            self._sets[kind] = anim_set

    def get(self, kind: str) -> AnimationSet | None:
        return self._sets.get(kind)
