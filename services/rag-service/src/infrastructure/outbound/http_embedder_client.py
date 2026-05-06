import httpx

from src.domain.models import Vector
from src.domain.ports.embedder_port import EmbedderPort


class HttpEmbedderClient(EmbedderPort):
    """Adapter outbound: pide embeddings al embedding-service vía HTTP."""

    def __init__(self, base_url: str, timeout: float = 30.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(timeout=timeout)

    async def embed_query(self, text: str) -> Vector:
        # Convención del modelo e5: prefijo "query: " para consultas.
        payload = {"texts": [f"query: {text}"]}
        response = await self._client.post(f"{self._base_url}/embed", json=payload)
        response.raise_for_status()
        data = response.json()
        return Vector.from_iterable(data["vectors"][0])

    async def aclose(self) -> None:
        await self._client.aclose()
