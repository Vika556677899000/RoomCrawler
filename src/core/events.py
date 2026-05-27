from collections import defaultdict
from typing import Callable


class EventBus:
    def __init__(self):
        self._subs: dict[str, list[Callable]] = defaultdict(list)

    def subscribe(self, event: str, handler: Callable) -> None:
        if handler not in self._subs[event]:
            self._subs[event].append(handler)

    def unsubscribe(self, event: str, handler: Callable) -> None:
        if event in self._subs and handler in self._subs[event]:
            self._subs[event].remove(handler)

    def publish(self, event: str, **payload) -> None:
        for handler in list(self._subs.get(event, ())):
            handler(**payload)

    def clear(self) -> None:
        self._subs.clear()
