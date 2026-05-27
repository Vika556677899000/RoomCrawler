class MenuController:
    def __init__(self, menu, input_handler, events):
        self._menu = menu
        self._input = input_handler
        self._events = events

    def handle_input(self) -> None:
        raise NotImplementedError

    def set_menu(self, menu) -> None:
        raise NotImplementedError
