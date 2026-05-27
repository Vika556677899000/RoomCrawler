from typing import Callable


class State:
    def __init__(self, name: str):
        self.name = name

    def enter(self, owner) -> None:
        pass

    def update(self, owner, dt: float) -> None:
        pass

    def exit(self, owner) -> None:
        pass


class FSM:
    def __init__(self, owner):
        self._owner = owner
        self._states: dict[str, State] = {}
        self._transitions: list[tuple[str, str, Callable]] = []
        self._current: State | None = None

    def add_state(self, state: State) -> None:
        self._states[state.name] = state

    def add_transition(self, src: str, dst: str, condition: Callable) -> None:
        self._transitions.append((src, dst, condition))

    def set_initial(self, name: str) -> None:
        self._current = self._states[name]
        self._current.enter(self._owner)

    def force(self, name: str) -> None:
        if self._current is not None and self._current.name != name:
            self._current.exit(self._owner)
        self._current = self._states[name]
        self._current.enter(self._owner)

    def update(self, dt: float) -> None:
        if self._current is None:
            return
        for src, dst, cond in self._transitions:
            if src == self._current.name and cond(self._owner):
                self._current.exit(self._owner)
                self._current = self._states[dst]
                self._current.enter(self._owner)
                break
        self._current.update(self._owner, dt)

    @property
    def current(self) -> str | None:
        return self._current.name if self._current else None
