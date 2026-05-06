import asyncio

from sentence_transformers import SentenceTransformer

from src.domain.models import Vector
from src.domain.ports.embedder_port import EmbedderPort


class SentenceTransformersEmbedder(EmbedderPort):
    def __init__(self, model_name: str) -> None:
        self._model_name = model_name
        self._model = SentenceTransformer(model_name)
        self._dim = int(self._model.get_sentence_embedding_dimension())

    @property
    def model_name(self) -> str:
        return self._model_name

    @property
    def dim(self) -> int:
        return self._dim

    async def embed(self, texts: list[str]) -> list[Vector]:
        raw = await asyncio.to_thread(
            self._model.encode,
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return [Vector.from_iterable(row) for row in raw]
