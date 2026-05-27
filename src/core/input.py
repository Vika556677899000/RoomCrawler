import pygame


class InputState:
    __slots__ = ("move", "shoot", "pickup", "switch_weapon",
                 "pause", "aim_world", "menu_up", "menu_down",
                 "menu_select", "menu_back", "quit", "sappuku")

    def __init__(self):
        self.move = (0.0, 0.0)
        self.shoot = False
        self.pickup = False
        self.switch_weapon = False
        self.pause = False
        self.aim_world = (0.0, 0.0)
        self.menu_up = False
        self.menu_down = False
        self.menu_select = False
        self.menu_back = False
        self.quit = False
        self.sappuku = False


class InputHandler:
    def __init__(self, camera=None):
        self._camera = camera
        self._prev_keys = pygame.key.get_pressed()
        self._prev_mouse = pygame.mouse.get_pressed(num_buttons=3)

    def set_camera(self, camera) -> None:
        self._camera = camera

    def poll(self) -> InputState:
        st = InputState()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                st.quit = True

        keys = pygame.key.get_pressed()
        mouse_buttons = pygame.mouse.get_pressed(num_buttons=3)
        mx, my = pygame.mouse.get_pos()

        dx = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
        dy = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
        st.move = (dx, dy)

        st.shoot = bool(mouse_buttons[0])
        st.pickup = self._pressed(keys, pygame.K_e)
        st.switch_weapon = self._pressed(keys, pygame.K_q)
        st.pause = self._pressed(keys, pygame.K_ESCAPE)
        st.sappuku = self._pressed(keys, pygame.K_g)

        st.menu_up = self._pressed(keys, pygame.K_UP) or self._pressed(keys, pygame.K_w)
        st.menu_down = self._pressed(keys, pygame.K_DOWN) or self._pressed(keys, pygame.K_s)
        st.menu_select = self._pressed(keys, pygame.K_RETURN) or self._pressed(keys, pygame.K_SPACE)
        st.menu_back = self._pressed(keys, pygame.K_ESCAPE)

        if self._camera is not None:
            st.aim_world = self._camera.screen_to_world(mx, my)
        else:
            st.aim_world = (float(mx), float(my))

        self._prev_keys = keys
        self._prev_mouse = mouse_buttons
        return st

    def _pressed(self, keys, key) -> bool:
        return keys[key] and not self._prev_keys[key]
