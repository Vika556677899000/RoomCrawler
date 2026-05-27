import math
import random

import pygame

from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS_TARGET, PHYSICS_STEP,
    ARENA_GRID_W, ARENA_GRID_H, CA_FILL_PROBABILITY, CA_ITERATIONS,
    SAVE_FILE, COLOR_BG, COLOR_TEXT, COLOR_TEXT_DIM, COLOR_MENU_HIGHLIGHT,
    PLAYER_MAX_HP, PLAYER_SPEED, SHOP_UPGRADES,
)
from src.core.events import EventBus
from src.core.input import InputHandler
from src.gen.village import generate_village
from src.gen.waves import WaveSpawner
from src.model.player import Player
from src.model.pickup import HealthPack, AmmoPickup, MetaCoin, WeaponDrop
from src.model.room import Room
from src.model.world import World
from src.persistence.save_load import SaveLoad, SaveData
from src.util.paths import writable_path
from src.view.asset_manager import AssetManager
from src.view.camera import Camera
from src.view.hud import HUD
from src.view.menu import Menu, MenuItem
from src.view.particles import ParticleSystem
from src.view.renderer import Renderer


SCENE_MAIN_MENU = "main_menu"
SCENE_PLAY = "play"
SCENE_PAUSE = "pause"
SCENE_GAME_OVER = "game_over"
SCENE_WIN = "win"
SCENE_MODIFIER = "modifier"
SCENE_SHOP = "shop"
SCENE_STORY = "story"


STORY_TEXT = [
    "Остров Хакушу не значился ни на одной мирной карте — лишь в архивах",
    "47-го корпуса. Раз в сто лет здесь смыкались эпохи: гул современной",
    "артиллерии перемешивался со звоном катан, и в этом времени-без-времени",
    "застряли все, кто пал в его границах.",
    "",
    "Капрал Сато из спецотряда «Каракатица» прыгнул туда первым.",
    "Когда дым рассеялся — отряд молчал. Вокруг — каменные стены, которые",
    "невозможно построить за час. И из теней уже выходят те, кому никто",
    "не сказал, что война закончилась.",
    "",
    "Десять волн отделяют его от Артефакта Возврата.",
    "Магазины конечны. Нож и кодекс — нет.",
]


EPILOGUE_TEXT = [
    "Артефакт молчит. Туман над Хакушу впервые за сто лет рассеивается.",
    "В отчёте 47-го корпуса появляется одна короткая строка: «Тихо».",
    "До следующего тумана.",
]


MODIFIERS = [
    ("Стальные нервы", "+25% к максимальному HP", "hp"),
    ("Меткий стрелок", "+25% к урону оружия", "damage"),
    ("Лёгкие ноги", "+15% к скорости передвижения", "speed"),
    ("Скорострельность", "+20% к скорострельности", "fire_rate"),
    ("Боезапас", "+50% к стартовому боезапасу", "ammo"),
]


def upgrade_cost(base_cost: int, growth: float, current_level: int) -> int:
    return int(round(base_cost * (growth ** current_level)))


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("RoomCrawler")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("arial", 22)
        self.font_big = pygame.font.SysFont("arial", 36, bold=True)
        self.font_small = pygame.font.SysFont("arial", 16)

        self.events = EventBus()
        self.camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.input = InputHandler(self.camera)
        self.assets = AssetManager()
        try:
            self.assets.load_all()
        except (FileNotFoundError, pygame.error):
            self.assets = None
        self.renderer = Renderer(self.screen, self.camera, assets=self.assets)
        self.hud = HUD(self.screen, self.font, self.font_small)
        self.particles = ParticleSystem()

        self.save = SaveLoad(writable_path(SAVE_FILE))
        self.save_data = self.save.load()

        self.rng = random.Random()
        self.world: World | None = None
        self.spawner: WaveSpawner | None = None
        self.between_wave_timer = 0.0

        self.scene = SCENE_MAIN_MENU
        self.running = False
        self._build_main_menu()
        self._modifier_choices: list[tuple[str, str, str]] = []
        self._modifier_cursor = 0
        self._shop_cursor = 0
        self._shop_message = ""
        self._shop_message_timer = 0.0

        self.events.subscribe("enemy_killed", self._on_enemy_killed)
        self.events.subscribe("player_dead", self._on_player_dead)
        self.events.subscribe("player_hurt", self._on_player_hurt)
        self.events.subscribe("knife_slash", self._on_knife_slash)

    def _build_main_menu(self) -> None:
        items = [
            MenuItem("Новая игра", self._open_story),
            MenuItem("Магазин", self._open_shop),
            MenuItem("Выход", self._quit),
        ]
        sub = (f"Лучшая волна: {self.save_data.best_wave}   |   "
               f"Монет накоплено: {self.save_data.meta_coins}")
        self.main_menu = Menu(self.screen, self.font_big, self.font_small,
                              "RoomCrawler", items, subtitle=sub)

    def _build_pause_menu(self) -> None:
        items = [
            MenuItem("Продолжить", self._resume_game),
            MenuItem("В главное меню", self._return_to_main),
        ]
        self.pause_menu = Menu(self.screen, self.font_big, self.font_small,
                                "Пауза", items)

    def _build_game_over_menu(self) -> None:
        items = [
            MenuItem("В главное меню", self._return_to_main),
            MenuItem("Выход", self._quit),
        ]
        sub = (f"Достигнута волна {self.world.wave_index}.   "
               f"Монет получено: {self.world.meta_coins}")
        self.gameover_menu = Menu(self.screen, self.font_big, self.font_small,
                                  "Конец забега", items, subtitle=sub)

    def _build_win_menu(self) -> None:
        items = [
            MenuItem("В главное меню", self._return_to_main),
            MenuItem("Выход", self._quit),
        ]
        sub = "  •  ".join(EPILOGUE_TEXT) + (
            f"   |  Все {self.world.wave_total} волн пройдены. Монет: {self.world.meta_coins}")
        self.win_menu = Menu(self.screen, self.font_big, self.font_small,
                             "Победа", items, subtitle=sub)

    def run(self) -> None:
        self.running = True
        try:
            while self.running:
                dt = self.clock.tick(FPS_TARGET) / 1000.0
                if dt > PHYSICS_STEP * 5:
                    dt = PHYSICS_STEP * 5
                self._tick(dt)
        finally:
            self._save_progress()
            pygame.quit()

    def _tick(self, dt: float) -> None:
        if self.scene == SCENE_MAIN_MENU:
            self._tick_menu(self.main_menu)
        elif self.scene == SCENE_PAUSE:
            self._tick_menu(self.pause_menu)
        elif self.scene == SCENE_GAME_OVER:
            self._tick_menu(self.gameover_menu)
        elif self.scene == SCENE_WIN:
            self._tick_menu(self.win_menu)
        elif self.scene == SCENE_MODIFIER:
            self._tick_modifier_choice()
        elif self.scene == SCENE_SHOP:
            self._tick_shop(dt)
        elif self.scene == SCENE_STORY:
            self._tick_story(STORY_TEXT, on_done=self._start_new_game)
        elif self.scene == SCENE_PLAY:
            self._tick_play(dt)

    def _tick_menu(self, menu: Menu) -> None:
        st = self.input.poll()
        if st.quit:
            self.running = False
            return
        if st.menu_up:
            menu.move_up()
        if st.menu_down:
            menu.move_down()
        if st.menu_select:
            menu.activate()
        menu.draw()

    def _tick_modifier_choice(self) -> None:
        st = self.input.poll()
        if st.quit:
            self.running = False
            return
        if st.menu_up:
            self._modifier_cursor = (self._modifier_cursor - 1) % len(self._modifier_choices)
        if st.menu_down:
            self._modifier_cursor = (self._modifier_cursor + 1) % len(self._modifier_choices)
        if st.menu_select:
            self._apply_modifier(self._modifier_choices[self._modifier_cursor])
            self._begin_next_wave()
            return
        self._draw_modifier_choice()

    def _draw_modifier_choice(self) -> None:
        self.screen.fill(COLOR_BG)
        title = self.font_big.render("Выбери модификатор", True, COLOR_TEXT)
        title_r = title.get_rect(midtop=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title, title_r)
        sub = self.font_small.render(
            f"Волна {self.world.wave_index} пройдена. До следующей волны:",
            True, COLOR_TEXT_DIM)
        sub_r = sub.get_rect(midtop=(SCREEN_WIDTH // 2, title_r.bottom + 14))
        self.screen.blit(sub, sub_r)

        card_w = 320
        card_h = 200
        gap = 40
        total_w = card_w * len(self._modifier_choices) + gap * (len(self._modifier_choices) - 1)
        start_x = (SCREEN_WIDTH - total_w) // 2
        y = 280
        for i, (name, descr, _key) in enumerate(self._modifier_choices):
            x = start_x + i * (card_w + gap)
            rect = pygame.Rect(x, y, card_w, card_h)
            border = COLOR_MENU_HIGHLIGHT if i == self._modifier_cursor else COLOR_TEXT_DIM
            pygame.draw.rect(self.screen, (30, 30, 40), rect)
            pygame.draw.rect(self.screen, border, rect, 3)
            label = self.font.render(name, True, COLOR_TEXT)
            self.screen.blit(label, label.get_rect(midtop=(rect.centerx, rect.top + 18)))
            descr_lines = self._wrap(descr, 28)
            for j, line in enumerate(descr_lines):
                ds = self.font_small.render(line, True, COLOR_TEXT_DIM)
                self.screen.blit(ds, ds.get_rect(midtop=(rect.centerx, rect.top + 70 + j * 22)))
        pygame.display.flip()

    def _tick_shop(self, dt: float) -> None:
        st = self.input.poll()
        if st.quit:
            self.running = False
            return
        if st.menu_back:
            self._return_to_main()
            return
        if st.menu_up:
            self._shop_cursor = (self._shop_cursor - 1) % len(SHOP_UPGRADES)
        if st.menu_down:
            self._shop_cursor = (self._shop_cursor + 1) % len(SHOP_UPGRADES)
        if st.menu_select:
            self._try_buy(self._shop_cursor)
        if self._shop_message_timer > 0:
            self._shop_message_timer -= dt
            if self._shop_message_timer <= 0:
                self._shop_message = ""
        self._draw_shop()

    def _try_buy(self, index: int) -> None:
        key, _label, _descr, base_cost, growth, max_level = SHOP_UPGRADES[index]
        level = self.save_data.level(key)
        if level >= max_level:
            self._set_shop_message("Уже максимальный уровень.")
            return
        cost = upgrade_cost(base_cost, growth, level)
        if self.save_data.meta_coins < cost:
            self._set_shop_message(f"Не хватает монет: нужно {cost}.")
            return
        self.save_data.meta_coins -= cost
        self.save_data.upgrade(key)
        self._save_progress()
        self._set_shop_message("Куплено.")

    def _set_shop_message(self, msg: str) -> None:
        self._shop_message = msg
        self._shop_message_timer = 1.6

    def _draw_shop(self) -> None:
        self.screen.fill(COLOR_BG)
        title = self.font_big.render("Магазин мета-улучшений", True, COLOR_TEXT)
        self.screen.blit(title, title.get_rect(midtop=(SCREEN_WIDTH // 2, 60)))
        coins_label = self.font.render(
            f"Монет: {self.save_data.meta_coins}", True, COLOR_MENU_HIGHLIGHT)
        self.screen.blit(coins_label, coins_label.get_rect(midtop=(SCREEN_WIDTH // 2, 120)))

        list_x = 220
        start_y = 180
        row_h = 64
        for i, (key, label, descr, base_cost, growth, max_level) in enumerate(SHOP_UPGRADES):
            level = self.save_data.level(key)
            cost = upgrade_cost(base_cost, growth, level) if level < max_level else None
            is_cursor = i == self._shop_cursor
            row_color = COLOR_MENU_HIGHLIGHT if is_cursor else COLOR_TEXT
            prefix = "> " if is_cursor else "  "
            top = start_y + i * row_h
            bg = pygame.Rect(list_x - 16, top - 8, SCREEN_WIDTH - 2 * (list_x - 16), row_h - 8)
            if is_cursor:
                pygame.draw.rect(self.screen, (35, 35, 50), bg, border_radius=4)
            heading = self.font.render(
                f"{prefix}{label}    [уровень {level}/{max_level}]",
                True, row_color)
            self.screen.blit(heading, (list_x, top))
            sub = self.font_small.render(descr, True, COLOR_TEXT_DIM)
            self.screen.blit(sub, (list_x + 16, top + 28))
            if cost is None:
                cost_text = "MAX"
                cost_color = COLOR_TEXT_DIM
            else:
                cost_text = f"{cost} монет"
                cost_color = COLOR_MENU_HIGHLIGHT if self.save_data.meta_coins >= cost else (200, 80, 80)
            cs = self.font.render(cost_text, True, cost_color)
            self.screen.blit(cs, cs.get_rect(topright=(SCREEN_WIDTH - list_x + 16, top)))

        if self._shop_message:
            msg = self.font.render(self._shop_message, True, COLOR_MENU_HIGHLIGHT)
            self.screen.blit(msg, msg.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60)))

        hint = self.font_small.render(
            "↑/↓ — выбор, Enter — купить, Esc — назад",
            True, COLOR_TEXT_DIM)
        self.screen.blit(hint, hint.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 24)))
        pygame.display.flip()

    def _tick_play(self, dt: float) -> None:
        st = self.input.poll()
        if st.quit:
            self.running = False
            return
        if st.pause:
            self._build_pause_menu()
            self.scene = SCENE_PAUSE
            return

        self._handle_player_input(st, dt)
        self.world.update(dt)
        self.particles.update(dt)
        self.camera.follow(self.world.player.x, self.world.player.y, dt, self.world.room)

        if self.world.between_waves:
            self.between_wave_timer -= dt
            if self.between_wave_timer <= 0:
                if self.world.wave_index < self.world.wave_total:
                    self._open_modifier_choice()
                else:
                    self._on_run_won()
                return

        if not self.world.between_waves and self.world.all_enemies_dead():
            self._on_wave_cleared()

        if not self.world.player.alive and self.scene == SCENE_PLAY:
            self._on_player_run_ended()
            return

        self._draw_play()

    def _handle_player_input(self, st, dt: float) -> None:
        pl = self.world.player
        if not pl.alive or pl.is_dying:
            return
        dx, dy = st.move
        pl.move(dx, dy, dt, self.world)
        ax = st.aim_world[0] - pl.x
        ay = st.aim_world[1] - pl.y
        l = math.hypot(ax, ay)
        if l > 1e-6:
            pl.aim = (ax / l, ay / l)
        if st.shoot:
            pl.attack(self.world, self.rng)
        if st.switch_weapon:
            pl.inventory.cycle()
        if st.sappuku and pl.using_knife():
            pl.sappuku(self.world)

    def _draw_play(self) -> None:
        self.renderer.begin_frame()
        self.renderer.draw_room(self.world.room)
        self.renderer.draw_pickups(self.world.pickups)
        self.renderer.draw_enemies(self.world.enemies)
        self.renderer.draw_player(self.world.player)
        self.renderer.draw_projectiles(self.world.projectiles)
        self.renderer.draw_particles(self.particles.particles)
        self.hud.draw(self.world, between_waves=self.world.between_waves)
        self.renderer.end_frame()

    def _start_new_game(self) -> None:
        self.rng = random.Random()
        room = self._build_room()
        start_x, start_y = room.tile_to_world_center(*room.player_start)
        max_hp, speed, capacity, dmg_mult, ammo_mult = self._effective_player_stats()
        player = Player(start_x, start_y, max_hp=max_hp, speed=speed,
                        inventory_capacity=capacity, damage_mult=dmg_mult,
                        ammo_mult=ammo_mult)
        self.world = World(room, player, self.events, self.rng)
        self.world.particles = self.particles
        self.spawner = WaveSpawner(self.world, self.rng)
        self.world.wave_index = 0
        self.world.between_waves = False
        self._begin_next_wave()
        self.camera.x = max(0.0, start_x - SCREEN_WIDTH * 0.5)
        self.camera.y = max(0.0, start_y - SCREEN_HEIGHT * 0.5)
        self.scene = SCENE_PLAY

    def _effective_player_stats(self) -> tuple[int, float, int, float, float]:
        hp_lvl = self.save_data.level("hp")
        ammo_lvl = self.save_data.level("ammo")
        damage_lvl = self.save_data.level("damage")
        speed_lvl = self.save_data.level("speed")
        slot_lvl = self.save_data.level("slot")
        max_hp = PLAYER_MAX_HP + 20 * hp_lvl
        speed = PLAYER_SPEED * (1.0 + 0.08 * speed_lvl)
        ammo_mult = 1.0 + 0.25 * ammo_lvl
        dmg_mult = 1.0 + 0.10 * damage_lvl
        capacity = 3 + slot_lvl
        return max_hp, speed, capacity, dmg_mult, ammo_mult

    def _build_room(self) -> Room:
        grid = generate_village(ARENA_GRID_W, ARENA_GRID_H, self.rng)
        room = Room.from_tile_grid(grid)
        passable = [(x, y) for y in range(ARENA_GRID_H) for x in range(ARENA_GRID_W)
                    if room.is_passable(x, y)]
        if not passable:
            from src.model.room import GRASS
            for y in range(1, ARENA_GRID_H - 1):
                for x in range(1, ARENA_GRID_W - 1):
                    room.set_tile(x, y, GRASS)
            passable = [(x, y) for y in range(1, ARENA_GRID_H - 1)
                        for x in range(1, ARENA_GRID_W - 1)]
        cx = ARENA_GRID_W // 2
        cy = ARENA_GRID_H // 2
        passable.sort(key=lambda t: (t[0] - cx) ** 2 + (t[1] - cy) ** 2)
        room.player_start = passable[0]
        room.set_spawn_points(passable[5:])
        return room

    def _begin_next_wave(self) -> None:
        self.world.wave_index += 1
        spec = self.spawner.build_wave(self.world.wave_index)
        self.spawner.spawn(spec)
        self.world.between_waves = False
        self.scene = SCENE_PLAY

    def _on_wave_cleared(self) -> None:
        self.world.between_waves = True
        self.between_wave_timer = 1.4
        self._spawn_reward_pickups()
        if self.world.wave_index >= self.world.wave_total:
            return

    def _spawn_reward_pickups(self) -> None:
        pl = self.world.player
        room = self.world.room
        choices: list = []
        if pl.hp < pl.max_hp * 0.7:
            choices.append("health")
        choices.append("ammo")
        if self.world.wave_index in (2, 5):
            choices.append("weapon")
        if self.world.wave_index % 2 == 0:
            choices.append("coin")
        for kind in choices:
            tx, ty = room.random_floor_tile(self.rng)
            wx, wy = room.tile_to_world_center(tx, ty)
            if kind == "health":
                self.world.spawn_pickup(HealthPack(wx, wy))
            elif kind == "ammo":
                self.world.spawn_pickup(AmmoPickup(wx, wy))
            elif kind == "coin":
                self.world.spawn_pickup(MetaCoin(wx, wy))
            elif kind == "weapon":
                wname = self.rng.choice(["Shotgun", "SMG"])
                self.world.spawn_pickup(WeaponDrop(wx, wy, wname))

    def _open_modifier_choice(self) -> None:
        self._modifier_choices = self.rng.sample(MODIFIERS, 3)
        self._modifier_cursor = 0
        self.scene = SCENE_MODIFIER

    def _open_shop(self) -> None:
        self._shop_cursor = 0
        self._shop_message = ""
        self._shop_message_timer = 0.0
        self.scene = SCENE_SHOP

    def _open_story(self) -> None:
        self.scene = SCENE_STORY

    def _tick_story(self, lines: list[str], on_done) -> None:
        st = self.input.poll()
        if st.quit:
            self.running = False
            return
        if st.menu_select or st.menu_back:
            on_done()
            return
        self._draw_story(lines)

    def _draw_story(self, lines: list[str], title: str = "RoomCrawler — Эхо Битвы") -> None:
        self.screen.fill(COLOR_BG)
        title_surf = self.font_big.render(title, True, COLOR_TEXT)
        title_rect = title_surf.get_rect(midtop=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title_surf, title_rect)

        y = title_rect.bottom + 50
        for line in lines:
            text = self.font.render(line, True, COLOR_TEXT) if line else None
            if text is None:
                y += 16
                continue
            rect = text.get_rect(midtop=(SCREEN_WIDTH // 2, y))
            self.screen.blit(text, rect)
            y += 32

        hint = self.font_small.render(
            "Enter / Space — продолжить",
            True, COLOR_MENU_HIGHLIGHT)
        hrect = hint.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40))
        self.screen.blit(hint, hrect)
        pygame.display.flip()

    def _apply_modifier(self, mod: tuple[str, str, str]) -> None:
        _name, _descr, key = mod
        pl = self.world.player
        if key == "hp":
            pl.max_hp = int(pl.max_hp * 1.25)
            pl.hp = pl.max_hp
        elif key == "damage":
            for w in pl.inventory.weapons:
                w.damage = int(round(w.damage * 1.25))
        elif key == "speed":
            pl.speed *= 1.15
        elif key == "fire_rate":
            for w in pl.inventory.weapons:
                w.fire_rate *= 1.20
        elif key == "ammo":
            for w in pl.inventory.weapons:
                w.ammo = int(round(w.ammo * 1.5))

    def _on_player_run_ended(self) -> None:
        self.save_data.meta_coins += self.world.meta_coins
        self.save_data.best_wave = max(self.save_data.best_wave, self.world.wave_index)
        self._save_progress()
        self._build_game_over_menu()
        self.scene = SCENE_GAME_OVER

    def _on_run_won(self) -> None:
        self.save_data.meta_coins += self.world.meta_coins
        self.save_data.best_wave = max(self.save_data.best_wave, self.world.wave_index)
        self._save_progress()
        self._build_win_menu()
        self.scene = SCENE_WIN

    def _resume_game(self) -> None:
        self.scene = SCENE_PLAY

    def _return_to_main(self) -> None:
        self._build_main_menu()
        self.scene = SCENE_MAIN_MENU

    def _quit(self) -> None:
        self.running = False

    def _save_progress(self) -> None:
        try:
            self.save.save(self.save_data)
        except OSError:
            pass

    def _on_enemy_killed(self, x: float = 0, y: float = 0, kind: str = "enemy", **_) -> None:
        self.particles.emit(x, y, "death", count=12)
        chance = 0.20 if kind != "boss" else 1.0
        if self.rng.random() < chance:
            roll = self.rng.random()
            if roll < 0.35:
                self.world.spawn_pickup(HealthPack(x, y))
            elif roll < 0.7:
                self.world.spawn_pickup(AmmoPickup(x, y))
            else:
                self.world.spawn_pickup(MetaCoin(x, y))

    def _on_player_hurt(self, **_) -> None:
        self.particles.emit(self.world.player.x, self.world.player.y, "blood", count=6)

    def _on_player_dead(self, **_) -> None:
        self.particles.emit(self.world.player.x, self.world.player.y, "death", count=20)

    def _on_knife_slash(self, hit: bool = False, **_) -> None:
        if hit:
            pl = self.world.player
            ax, ay = pl.aim
            self.particles.emit(pl.x + ax * 22, pl.y + ay * 22, "blood", count=4)

    def _wrap(self, text: str, width: int) -> list[str]:
        words = text.split()
        lines = []
        cur = ""
        for w in words:
            if len(cur) + len(w) + 1 > width:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            lines.append(cur)
        return lines
