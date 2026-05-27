import pygame

from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    COLOR_BG, COLOR_TEXT, COLOR_TEXT_DIM, COLOR_MENU_HIGHLIGHT,
)


class MenuItem:
    def __init__(self, label: str, action):
        self.label = label
        self.action = action


class Menu:
    def __init__(self, screen: pygame.Surface, font: pygame.font.Font,
                 small: pygame.font.Font, title: str, items: list[MenuItem],
                 subtitle: str = ""):
        self._screen = screen
        self._font = font
        self._small = small
        self._title = title
        self._subtitle = subtitle
        self._items = items
        self._cursor = 0

    def move_up(self) -> None:
        if self._items:
            self._cursor = (self._cursor - 1) % len(self._items)

    def move_down(self) -> None:
        if self._items:
            self._cursor = (self._cursor + 1) % len(self._items)

    def activate(self):
        if not self._items:
            return None
        item = self._items[self._cursor]
        return item.action() if item.action else None

    def draw(self) -> None:
        self._screen.fill(COLOR_BG)
        title = self._font.render(self._title, True, COLOR_TEXT)
        rect = title.get_rect(midtop=(SCREEN_WIDTH // 2, 120))
        self._screen.blit(title, rect)

        if self._subtitle:
            sub = self._small.render(self._subtitle, True, COLOR_TEXT_DIM)
            srect = sub.get_rect(midtop=(SCREEN_WIDTH // 2, rect.bottom + 12))
            self._screen.blit(sub, srect)

        start_y = SCREEN_HEIGHT // 2 - len(self._items) * 24
        for i, item in enumerate(self._items):
            color = COLOR_MENU_HIGHLIGHT if i == self._cursor else COLOR_TEXT
            prefix = "> " if i == self._cursor else "  "
            surf = self._font.render(f"{prefix}{item.label}", True, color)
            r = surf.get_rect(midtop=(SCREEN_WIDTH // 2, start_y + i * 48))
            self._screen.blit(surf, r)

        hint = self._small.render(
            "стрелки/WS — выбор; Enter/Space — подтвердить; Esc — назад",
            True, COLOR_TEXT_DIM)
        hrect = hint.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 24))
        self._screen.blit(hint, hrect)
        pygame.display.flip()
