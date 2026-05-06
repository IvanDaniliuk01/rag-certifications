from abc import ABC, abstractmethod

from src.domain.models import Citation, Vector


class VectorStorePort(ABC):
    @abstractmethod
    async def search(
        self, collection: str, query: Vector, k: int
    ) -> list[Citation]: ...
