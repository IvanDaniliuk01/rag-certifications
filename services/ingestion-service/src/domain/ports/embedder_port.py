from abc import ABC, abstractmethod

from src.domain.models import Vector


class EmbedderPort(ABC):
    @abstractmethod
    async def embed_passages(self, texts: list[str]) -> list[Vector]: ...
