from abc import ABC, abstractmethod

from src.domain.models import Vector


class EmbedderPort(ABC):
    @property
    @abstractmethod
    def model_name(self) -> str: ...

    @property
    @abstractmethod
    def dim(self) -> int: ...

    @abstractmethod
    async def embed(self, texts: list[str]) -> list[Vector]: ...
