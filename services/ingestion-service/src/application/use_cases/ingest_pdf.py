from pathlib import Path

from src.domain.models import EmbeddedChunk
from src.domain.ports.chunker_port import ChunkerPort
from src.domain.ports.embedder_port import EmbedderPort
from src.domain.ports.pdf_loader_port import PdfLoaderPort
from src.domain.ports.vector_store_port import VectorStorePort


class IngestPdfUseCase:
    def __init__(
        self,
        loader: PdfLoaderPort,
        chunker: ChunkerPort,
        embedder: EmbedderPort,
        store: VectorStorePort,
        collection: str,
        embed_dim: int,
        batch_size: int = 32,
    ) -> None:
        self._loader = loader
        self._chunker = chunker
        self._embedder = embedder
        self._store = store
        self._collection = collection
        self._embed_dim = embed_dim
        self._batch_size = batch_size

    async def execute(self, path: str) -> int:
        source = Path(path).name
        pages = self._loader.load(path)
        chunks = self._chunker.split(pages, source=source)
        if not chunks:
            return 0

        vectors = []
        for i in range(0, len(chunks), self._batch_size):
            batch = chunks[i : i + self._batch_size]
            vectors.extend(await self._embedder.embed_passages([c.text for c in batch]))

        items = [EmbeddedChunk(chunk=c, vector=v) for c, v in zip(chunks, vectors)]

        await self._store.ensure_collection(self._collection, self._embed_dim)
        await self._store.upsert(self._collection, items)
        return len(items)
