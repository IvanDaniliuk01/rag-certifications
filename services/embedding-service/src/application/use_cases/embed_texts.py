from src.domain.models import Vector
from src.domain.ports.embedder_port import EmbedderPort


class EmbedTextsUseCase:
    def __init__(self, embedder: EmbedderPort) -> None:
        self._embedder = embedder

    async def execute(self, texts: list[str]) -> list[Vector]:
        if not texts:
            return []
        return await self._embedder.embed(texts)
