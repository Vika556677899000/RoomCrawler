import math

import pygame

from src.config import (
    TILE_SIZE,
    COLOR_BG, COLOR_FLOOR, COLOR_FLOOR_ALT, COLOR_WALL, COLOR_WALL_TOP,
    COLOR_PLAYER, COLOR_PLAYER_AIM,
    COLOR_BULLET, COLOR_ENEMY_BULLET,
    COLOR_MELEE, COLOR_RANGER, COLOR_SWARM, COLOR_BOSS,
    COLOR_HEALTH, COLOR_AMMO, COLOR_COIN,
)
from src.model.room import (
    GRASS, PATH, WOOD, ROOF_RED, ROOF_BROWN, ROOF_GREEN,
    WALL_TILES,
)


GRASS_BASE = (60, 92, 56)
GRASS_DARK = (48, 78, 46)
GRASS_DOT = (110, 150, 80)

PATH_BASE = (140, 138, 128)
PATH_LINE = (90, 88, 80)

WOOD_BASE = (160, 130, 88)
WOOD_LINE = (110, 80, 50)

ROOF_RED_BASE = (170, 70, 60)
ROOF_RED_DARK = (120, 45, 40)
ROOF_BROWN_BASE = (120, 90, 60)
ROOF_BROWN_DARK = (80, 60, 40)
ROOF_GREEN_BASE = (110, 130, 70)
ROOF_GREEN_DARK = (75, 95, 50)

ROOF_PALETTE = {
    ROOF_RED: (ROOF_RED_BASE, ROOF_RED_DARK),
    ROOF_BROWN: (ROOF_BROWN_BASE, ROOF_BROWN_DARK),
    ROOF_GREEN: (ROOF_GREEN_BASE, ROOF_GREEN_DARK),
}


ENEMY_COLORS = {
    "melee": COLOR_MELEE,
    "ranger": COLOR_RANGER,
    "swarm": COLOR_SWARM,
    "boss": COLOR_BOSS,
}

WEAPON_TINT = {
    "Pistol": (190, 190, 220),
    "Shotgun": (210, 130, 70),
    "SMG": (140, 220, 140),
}


class Renderer:
    def __init__(self, screen: pygame.Surface, camera, assets=None):
        self._screen = screen
        self._camera = camera
        self._assets = assets
        self._pickup_sprites = self._build_pickup_sprites()

    def _build_pickup_sprites(self) -> dict[str, pygame.Surface]:
        size = 28
        sprites: dict[str, pygame.Surface] = {}

        s = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(s, (240, 240, 245), (3, 3, size - 6, size - 6), border_radius=4)
        pygame.draw.rect(s, (90, 90, 90), (3, 3, size - 6, size - 6), 1, border_radius=4)
        pygame.draw.rect(s, COLOR_HEALTH, (12, 7, 4, 14))
        pygame.draw.rect(s, COLOR_HEALTH, (7, 12, 14, 4))
        sprites["health"] = s

        s = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(s, (60, 50, 30), (5, 4, size - 10, size - 8), border_radius=2)
        pygame.draw.rect(s, COLOR_AMMO, (7, 6, size - 14, size - 12), border_radius=2)
        for off in (8, 14, 20):
            pygame.draw.rect(s, (140, 110, 30), (8, off, size - 16, 2))
        pygame.draw.rect(s, (90, 70, 20), (5, 4, size - 10, size - 8), 1, border_radius=2)
        sprites["ammo"] = s

        s = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(s, (180, 140, 30), (size // 2, size // 2), 12)
        pygame.draw.circle(s, COLOR_COIN, (size // 2, size // 2), 10)
        cx, cy = size // 2, size // 2
        star = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            r = 5 if i % 2 == 0 else 2.2
            star.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
        pygame.draw.polygon(s, (140, 100, 20), star)
        sprites["coin"] = s

        for wname, color in WEAPON_TINT.items():
            s = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.rect(s, (40, 40, 50), (4, 11, size - 8, 8), border_radius=2)
            pygame.draw.rect(s, color, (5, 12, size - 10, 6), border_radius=2)
            pygame.draw.rect(s, (40, 40, 50), (size - 10, 7, 6, 6))
            pygame.draw.rect(s, color, (size - 9, 8, 4, 4))
            pygame.draw.rect(s, (40, 40, 50), (8, 18, 4, 6))
            sprites["weapon:" + wname] = s

        s = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(s, (40, 40, 50), (4, 11, size - 8, 8), border_radius=2)
        pygame.draw.rect(s, (180, 180, 220), (5, 12, size - 10, 6), border_radius=2)
        sprites["weapon"] = s

        return sprites

    def begin_frame(self) -> None:
        self._screen.fill(COLOR_BG)

    def draw_room(self, room) -> None:
        cam = self._camera
        w, h = room.size
        min_x = max(0, int(cam.x // TILE_SIZE))
        min_y = max(0, int(cam.y // TILE_SIZE))
        max_x = min(w, int((cam.x + cam.vw) // TILE_SIZE) + 1)
        max_y = min(h, int((cam.y + cam.vh) // TILE_SIZE) + 1)
        for ty in range(min_y, max_y):
            for tx in range(min_x, max_x):
                t = room.tile(tx, ty)
                rx = int(tx * TILE_SIZE - cam.x)
                ry = int(ty * TILE_SIZE - cam.y)
                if t == GRASS:
                    self._draw_grass_tile(rx, ry, tx, ty)
                elif t == PATH:
                    self._draw_path_tile(rx, ry, tx, ty)
                elif t == WOOD:
                    self._draw_wood_tile(rx, ry)
                elif t in WALL_TILES:
                    self._draw_roof_tile(rx, ry, t, tx, ty, room, h)

    def _draw_grass_tile(self, rx: int, ry: int, tx: int, ty: int) -> None:
        base = GRASS_BASE if (tx + ty) % 2 == 0 else GRASS_DARK
        pygame.draw.rect(self._screen, base, (rx, ry, TILE_SIZE, TILE_SIZE))
        seed = (tx * 73 + ty * 131) & 0xFF
        if seed < 30:
            ox = (seed * 7) % (TILE_SIZE - 6) + 3
            oy = (seed * 11) % (TILE_SIZE - 6) + 3
            pygame.draw.circle(self._screen, GRASS_DOT, (rx + ox, ry + oy), 2)

    def _draw_path_tile(self, rx: int, ry: int, tx: int, ty: int) -> None:
        pygame.draw.rect(self._screen, PATH_BASE, (rx, ry, TILE_SIZE, TILE_SIZE))
        pygame.draw.line(self._screen, PATH_LINE,
                         (rx, ry + TILE_SIZE // 2),
                         (rx + TILE_SIZE, ry + TILE_SIZE // 2), 1)
        if (tx + ty) % 2 == 0:
            pygame.draw.line(self._screen, PATH_LINE,
                             (rx + TILE_SIZE // 2, ry),
                             (rx + TILE_SIZE // 2, ry + TILE_SIZE // 2), 1)
        else:
            pygame.draw.line(self._screen, PATH_LINE,
                             (rx + TILE_SIZE // 2, ry + TILE_SIZE // 2),
                             (rx + TILE_SIZE // 2, ry + TILE_SIZE), 1)

    def _draw_wood_tile(self, rx: int, ry: int) -> None:
        pygame.draw.rect(self._screen, WOOD_BASE, (rx, ry, TILE_SIZE, TILE_SIZE))
        for i in range(0, TILE_SIZE, 8):
            pygame.draw.line(self._screen, WOOD_LINE,
                             (rx, ry + i), (rx + TILE_SIZE, ry + i), 1)

    def _draw_roof_tile(self, rx: int, ry: int, kind: int,
                          tx: int, ty: int, room, h: int) -> None:
        base, dark = ROOF_PALETTE.get(kind, (ROOF_BROWN_BASE, ROOF_BROWN_DARK))
        pygame.draw.rect(self._screen, base, (rx, ry, TILE_SIZE, TILE_SIZE))
        for i in range(0, TILE_SIZE, 8):
            offset = 4 if (ty + (i // 8)) % 2 == 0 else 0
            for j in range(offset, TILE_SIZE, 8):
                pygame.draw.arc(self._screen, dark,
                                (rx + j - 1, ry + i - 1, 8, 8),
                                3.14, 6.28, 1)
        if ty + 1 < h and room.tile(tx, ty + 1) not in WALL_TILES:
            pygame.draw.rect(self._screen, dark,
                              (rx, ry + TILE_SIZE - 4, TILE_SIZE, 4))

    def draw_player(self, player) -> None:
        sx, sy = self._camera.world_to_screen(player.x, player.y)
        has_sprite = self._draw_animated(
            player, "player", sx, sy,
            moving=getattr(player, "is_moving", False),
        )
        if not has_sprite:
            pygame.draw.circle(self._screen, COLOR_PLAYER, (sx, sy), int(player.radius))
            ax, ay = player.aim
            ex = sx + int(ax * (player.radius + 8))
            ey = sy + int(ay * (player.radius + 8))
            pygame.draw.line(self._screen, COLOR_PLAYER_AIM, (sx, sy), (ex, ey), 3)
        if player.using_knife() and not getattr(player, "is_dying", False):
            ax, ay = player.aim
            self._draw_knife(sx, sy, ax, ay, player.radius)

    def _draw_knife(self, sx: int, sy: int, ax: float, ay: float, pr: float) -> None:
        guard_x = sx + int(ax * (pr + 1))
        guard_y = sy + int(ay * (pr + 1))
        tip_x = sx + int(ax * (pr + 10))
        tip_y = sy + int(ay * (pr + 10))
        pygame.draw.line(self._screen, (230, 230, 240), (guard_x, guard_y), (tip_x, tip_y), 2)
        pygame.draw.line(self._screen, (90, 70, 60), (sx, sy), (guard_x, guard_y), 3)

    def draw_enemies(self, enemies) -> None:
        for e in enemies:
            if not e.alive:
                continue
            sx, sy = self._camera.world_to_screen(e.x, e.y)
            moving = self._enemy_is_moving(e)
            if not self._draw_animated(e, e.kind, sx, sy, moving=moving):
                color = ENEMY_COLORS.get(e.kind, (200, 50, 50))
                pygame.draw.circle(self._screen, color, (sx, sy), int(e.radius))
            self._draw_hp_bar(sx, sy - int(e.radius) - 36,
                              int(e.radius) * 2 + 16, 4, e.hp, e.max_hp)

    def _enemy_is_moving(self, e) -> bool:
        if e.fsm is None:
            return False
        cur = e.fsm.current
        return cur in ("chase", "kite", "swarm")

    def _draw_animated(self, ent, kind: str, sx: int, sy: int, *, moving: bool) -> bool:
        if self._assets is None:
            return False
        anim_set = self._assets.get(kind)
        if anim_set is None:
            return False
        if getattr(ent, "is_dying", False) and anim_set.has("dead"):
            state = "dead"
        elif ent.hurt_timer > 0 and anim_set.has("hurt"):
            state = "hurt"
        elif ent.attack_timer > 0 and anim_set.has("attack"):
            state = "attack"
        elif moving and anim_set.has("run"):
            state = "run"
        else:
            state = "idle"
        if getattr(ent, "anim_state", None) != state:
            anim_set.reset(state)
            ent.anim_state = state
        anim_set.update(state, ent.anim_time)
        ent.anim_time = 0.0
        frame = anim_set.get_frame(state, facing=getattr(ent, "facing", 1))
        rect = frame.get_rect(center=(sx, sy - 6))
        self._screen.blit(frame, rect)
        return True

    def draw_pickups(self, pickups) -> None:
        for p in pickups:
            if not p.alive:
                continue
            sx, sy = self._camera.world_to_screen(p.x, p.y)
            sprite = self._sprite_for(p)
            if sprite is not None:
                rect = sprite.get_rect(center=(sx, sy))
                self._screen.blit(sprite, rect)
            else:
                pygame.draw.circle(self._screen, (255, 255, 255), (sx, sy), int(p.radius))

    def _sprite_for(self, pickup) -> pygame.Surface | None:
        if pickup.kind == "weapon":
            wname = getattr(pickup, "weapon_name", None)
            if wname:
                key = "weapon:" + wname
                if key in self._pickup_sprites:
                    return self._pickup_sprites[key]
            return self._pickup_sprites.get("weapon")
        return self._pickup_sprites.get(pickup.kind)

    def draw_projectiles(self, projectiles) -> None:
        for p in projectiles:
            if not p.alive:
                continue
            sx, sy = self._camera.world_to_screen(p.x, p.y)
            color = COLOR_BULLET if p.owner == "player" else COLOR_ENEMY_BULLET
            pygame.draw.circle(self._screen, color, (sx, sy), int(p.radius))

    def draw_particles(self, particles) -> None:
        for p in particles:
            sx, sy = self._camera.world_to_screen(p.x, p.y)
            alpha = max(0.0, min(1.0, p.life / p.max_life))
            r = int(p.color[0] * alpha)
            g = int(p.color[1] * alpha)
            b = int(p.color[2] * alpha)
            pygame.draw.circle(self._screen, (r, g, b), (sx, sy), max(1, p.size))

    def _draw_hp_bar(self, cx: int, top_y: int, w: int, h: int, hp: int, max_hp: int) -> None:
        if max_hp <= 0:
            return
        ratio = max(0.0, hp / max_hp)
        bg = pygame.Rect(cx - w // 2, top_y, w, h)
        fg = pygame.Rect(cx - w // 2, top_y, int(w * ratio), h)
        pygame.draw.rect(self._screen, (40, 20, 20), bg)
        pygame.draw.rect(self._screen, (220, 60, 60), fg)

    def end_frame(self) -> None:
        pygame.display.flip()
