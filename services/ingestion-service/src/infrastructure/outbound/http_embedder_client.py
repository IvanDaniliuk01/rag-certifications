import httpx

from src.domain.models import Vector
from src.domain.ports.embedder_port import EmbedderPort


class HttpEmbedderClient(EmbedderPort):
    """Adapter outbound: hace POST /embed contra el embedding-service."""

    def __init__(self, base_url: str, timeout: float = 60.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(timeout=timeout)

    async def embed_passages(self, texts: list[str]) -> list[Vector]:
        # Convencion del modelo e5: prefijo "passage: " para documentos.
        payload = {"texts": [f"passage: {t}" for t in texts]}
        response = await self._client.post(f"{self._base_url}/embed", json=payload)
        response.raise_for_status()
        data = response.json()
        return [Vector.from_iterable(v) for v in data["vectors"]]

    async def aclose(self) -> None:
        await self._client.aclose()
