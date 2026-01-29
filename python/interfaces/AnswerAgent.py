from abc import ABC, abstractmethod
from model.Context import Context
from model.Hit import Hit


class AnswerAgent(ABC):
    @abstractmethod
    def answer(self, context: Context) -> str:
        pass

    @abstractmethod
    def formatCitation(self, hit: Hit) -> str:
        pass
