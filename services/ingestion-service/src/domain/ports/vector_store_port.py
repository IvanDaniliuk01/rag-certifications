from abc import ABC, abstractmethod

from src.domain.models import EmbeddedChunk


class VectorStorePort(ABC):
    @abstractmethod
    async def ensure_collection(self, name: str, dim: int) -> None: ...

    @abstractmethod
    async def upsert(self, collection: str, items: list[EmbeddedChunk]) -> None: ...
