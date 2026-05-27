import pygame

from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_HP_BAR, COLOR_HP_BAR_BG, COLOR_MENU_HIGHLIGHT,
    SAPPUKU_KEY_HINT,
)


class HUD:
    def __init__(self, screen: pygame.Surface, font: pygame.font.Font, small: pygame.font.Font):
        self._screen = screen
        self._font = font
        self._small = small

    def draw(self, world, between_waves: bool = False) -> None:
        self._draw_hp(world.player)
        self._draw_weapon(world.player)
        self._draw_wave(world.wave_index, world.wave_total, between_waves)
        self._draw_coins(world.meta_coins)
        if world.player.alive and world.player.using_knife():
            self._draw_no_ammo_hint()

    def _draw_hp(self, player) -> None:
        x, y = 24, 24
        w = 280
        h = 20
        ratio = max(0.0, player.hp / player.max_hp) if player.max_hp else 0.0
        pygame.draw.rect(self._screen, COLOR_HP_BAR_BG, (x, y, w, h))
        pygame.draw.rect(self._screen, COLOR_HP_BAR, (x, y, int(w * ratio), h))
        pygame.draw.rect(self._screen, COLOR_TEXT, (x, y, w, h), 2)
        text = self._small.render(f"HP {int(player.hp)} / {int(player.max_hp)}", True, COLOR_TEXT)
        self._screen.blit(text, (x + 8, y + 1))

    def _draw_weapon(self, player) -> None:
        x, y = 24, 56
        if player.using_knife():
            label = "Нож (патроны кончились)"
        else:
            weapon = player.inventory.current
            if weapon is None:
                label = "Нет оружия"
            else:
                label = f"{weapon.name}   патроны: {weapon.ammo}"
        text = self._font.render(label, True, COLOR_TEXT)
        self._screen.blit(text, (x, y))

    def _draw_wave(self, wave_index: int, total: int, between_waves: bool) -> None:
        if between_waves:
            label = f"Готовься: волна {wave_index + 1} / {total}"
        else:
            label = f"Волна {wave_index} / {total}"
        text = self._font.render(label, True, COLOR_TEXT)
        rect = text.get_rect(midtop=(SCREEN_WIDTH // 2, 16))
        self._screen.blit(text, rect)

    def _draw_coins(self, coins: int) -> None:
        text = self._small.render(f"Монеты: {coins}", True, COLOR_TEXT_DIM)
        rect = text.get_rect(topright=(SCREEN_WIDTH - 24, 24))
        self._screen.blit(text, rect)

    def _draw_no_ammo_hint(self) -> None:
        line1 = self._small.render(
            "Патроны кончились. ЛКМ — режь ножом.",
            True, COLOR_MENU_HIGHLIGHT,
        )
        line2 = self._small.render(
            f"Если совсем безнадёжно — {SAPPUKU_KEY_HINT}: сэппуку.",
            True, COLOR_TEXT_DIM,
        )
        r1 = line1.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 36))
        r2 = line2.get_rect(midtop=(SCREEN_WIDTH // 2, r1.bottom + 2))
        self._screen.blit(line1, r1)
        self._screen.blit(line2, r2)
