import httpx

from src.domain.ports.llm_port import LlmPort


class OllamaLlmClient(LlmPort):
    """Adapter outbound: llama a Ollama (`POST /api/generate`)."""

    def __init__(self, base_url: str, model: str, timeout: float = 180.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._client = httpx.AsyncClient(timeout=timeout)

    async def generate(
        self,
        prompt: str,
        *,
        max_tokens: int = 512,
        temperature: float = 0.2,
    ) -> str:
        payload = {
            "model": self._model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }
        response = await self._client.post(f"{self._base_url}/api/generate", json=payload)
        response.raise_for_status()
        data = response.json()
        return str(data.get("response", ""))

    async def aclose(self) -> None:
        await self._client.aclose()
