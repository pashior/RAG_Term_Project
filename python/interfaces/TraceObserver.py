from abc import ABC, abstractmethod

from tracing.TraceEvent import TraceEvent


class TraceObserver(ABC):
    @abstractmethod
    def on_event(self, traceEvent: TraceEvent) -> None:
        pass
