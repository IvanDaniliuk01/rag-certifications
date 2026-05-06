from abc import ABC, abstractmethod

from src.domain.models import Vector


class EmbedderPort(ABC):
    @abstractmethod
    async def embed_query(self, text: str) -> Vector: ...
