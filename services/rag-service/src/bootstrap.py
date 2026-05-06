from dataclasses import dataclass

from src.application.use_cases.answer_question import AnswerQuestionUseCase
from src.config import Settings
from src.domain.ports.embedder_port import EmbedderPort
from src.domain.ports.llm_port import LlmPort
from src.domain.ports.vector_store_port import VectorStorePort
from src.infrastructure.outbound.http_embedder_client import HttpEmbedderClient
from src.infrastructure.outbound.ollama_llm import OllamaLlmClient
from src.infrastructure.outbound.qdrant_vector_store import QdrantVectorStore


@dataclass
class Container:
    embedder: EmbedderPort
    store: VectorStorePort
    llm: LlmPort
    answer_question_use_case: AnswerQuestionUseCase


def build_container(settings: Settings) -> Container:
    embedder: EmbedderPort = HttpEmbedderClient(settings.embedding_url)
    store: VectorStorePort = QdrantVectorStore(settings.qdrant_url)
    llm: LlmPort = OllamaLlmClient(settings.ollama_url, settings.ollama_model)

    use_case = AnswerQuestionUseCase(
        embedder=embedder,
        store=store,
        llm=llm,
        collection=settings.qdrant_collection,
        top_k=settings.top_k,
    )

    return Container(
        embedder=embedder,
        store=store,
        llm=llm,
        answer_question_use_case=use_case,
    )
