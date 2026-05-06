from abc import ABC, abstractmethod

from src.domain.models import Chunk, PageText


class ChunkerPort(ABC):
    @abstractmethod
    def split(self, pages: list[PageText], source: str) -> list[Chunk]: ...
