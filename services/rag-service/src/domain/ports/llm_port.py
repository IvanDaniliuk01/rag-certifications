from abc import ABC, abstractmethod


class LlmPort(ABC):
    @abstractmethod
    async def generate(
        self,
        prompt: str,
        *,
        max_tokens: int = 512,
        temperature: float = 0.2,
    ) -> str: ...
