class GameController:
    def __init__(self, world, input_handler, events):
        self._world = world
        self._input = input_handler
        self._events = events
        self._paused = False

    def handle_input(self, dt: float) -> None:
        raise NotImplementedError

    def step(self, dt: float) -> None:
        raise NotImplementedError

    def on_player_dead(self, **payload) -> None:
        raise NotImplementedError

    def on_wave_cleared(self, **payload) -> None:
        raise NotImplementedError
