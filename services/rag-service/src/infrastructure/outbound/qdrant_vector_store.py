import asyncio
import logging

from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse

from src.domain.models import Citation, Vector
from src.domain.ports.vector_store_port import VectorStorePort

logger = logging.getLogger(__name__)


class QdrantVectorStore(VectorStorePort):
    def __init__(self, url: str, snippet_chars: int = 220) -> None:
        self._client = QdrantClient(url=url)
        self._snippet_chars = snippet_chars

    async def search(
        self, collection: str, query: Vector, k: int
    ) -> list[Citation]:
        def _search():
            return self._client.search(
                collection_name=collection,
                query_vector=list(query.values),
                limit=k,
                with_payload=True,
            )

        try:
            results = await asyncio.to_thread(_search)
        except UnexpectedResponse as exc:
            # Si la coleccion no existe (todavia no se hizo ingesta), tratamos
            # como "sin contexto recuperado" en vez de propagar 500. El use case
            # seguira llamando al LLM, que respondera "no tengo informacion".
            if exc.status_code == 404:
                logger.warning(
                    "Coleccion '%s' no existe; devolviendo retrieval vacio. "
                    "Corra la ingesta del PDF primero.",
                    collection,
                )
                return []
            raise
        citations: list[Citation] = []
        for r in results:
            payload = r.payload or {}
            text = str(payload.get("text", ""))
            snippet = text if len(text) <= self._snippet_chars else text[: self._snippet_chars] + "…"
            citations.append(
                Citation(
                    page_number=int(payload.get("page_number", 0)),
                    snippet=snippet,
                    score=float(r.score),
                    source=str(payload.get("source", "")),
                )
            )
        return citations
