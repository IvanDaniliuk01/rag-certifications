from dataclasses import dataclass

from src.application.use_cases.embed_texts import EmbedTextsUseCase
from src.config import Settings
from src.domain.ports.embedder_port import EmbedderPort
from src.infrastructure.outbound.sentence_transformers_embedder import (
    SentenceTransformersEmbedder,
)


@dataclass
class Container:
    embedder: EmbedderPort
    embed_texts_use_case: EmbedTextsUseCase


def build_container(settings: Settings) -> Container:
    embedder: EmbedderPort = SentenceTransformersEmbedder(settings.embedding_model)
    return Container(
        embedder=embedder,
        embed_texts_use_case=EmbedTextsUseCase(embedder),
    )
