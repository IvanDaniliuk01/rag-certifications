import asyncio

from qdrant_client import QdrantClient
from qdrant_client.http import models as qm

from src.domain.models import EmbeddedChunk
from src.domain.ports.vector_store_port import VectorStorePort


class QdrantVectorStore(VectorStorePort):
    def __init__(self, url: str) -> None:
        self._client = QdrantClient(url=url)

    async def ensure_collection(self, name: str, dim: int) -> None:
        def _ensure() -> None:
            existing = {c.name for c in self._client.get_collections().collections}
            if name in existing:
                return
            self._client.create_collection(
                collection_name=name,
                vectors_config=qm.VectorParams(size=dim, distance=qm.Distance.COSINE),
            )

        await asyncio.to_thread(_ensure)

    async def upsert(self, collection: str, items: list[EmbeddedChunk]) -> None:
        if not items:
            return

        points = [
            qm.PointStruct(
                id=item.chunk.id,
                vector=list(item.vector.values),
                payload={
                    "text": item.chunk.text,
                    "page_number": item.chunk.page_number,
                    "source": item.chunk.source,
                },
            )
            for item in items
        ]

        def _upsert() -> None:
            self._client.upsert(collection_name=collection, points=points, wait=True)

        await asyncio.to_thread(_upsert)
