from src.domain.models import Answer, Message
from src.domain.ports.embedder_port import EmbedderPort
from src.domain.ports.llm_port import LlmPort
from src.domain.ports.vector_store_port import VectorStorePort
from src.domain.prompt import build_prompt


class AnswerQuestionUseCase:
    def __init__(
        self,
        embedder: EmbedderPort,
        store: VectorStorePort,
        llm: LlmPort,
        collection: str,
        top_k: int = 5,
    ) -> None:
        self._embedder = embedder
        self._store = store
        self._llm = llm
        self._collection = collection
        self._top_k = top_k

    async def execute(
        self,
        question: str,
        history: list[Message] | None = None,
    ) -> Answer:
        query_vector = await self._embedder.embed_query(question)
        citations = await self._store.search(self._collection, query_vector, self._top_k)
        prompt = build_prompt(question, citations, history)
        text = await self._llm.generate(prompt)
        return Answer(text=text.strip(), citations=citations)
