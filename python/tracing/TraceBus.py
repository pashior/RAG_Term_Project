from typing import Any, List
from tracing.TraceEvent import TraceEvent


class TraceBus:
    def __init__(self) -> None:
        self._observers: List[Any] = []

    def subscribe(self, observer: Any) -> None:
        self._observers.append(observer)

    def publish(self, event: TraceEvent) -> None:
        for o in list(self._observers):
            try:
                if hasattr(o, "on_event"):
                    o.on_event(event)
                elif hasattr(o, "onEvent"):
                    o.onEvent(event)
            except Exception:
                pass
