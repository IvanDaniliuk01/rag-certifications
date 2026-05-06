from dataclasses import dataclass

from src.application.use_cases.ingest_pdf import IngestPdfUseCase
from src.config import Settings
from src.domain.ports.chunker_port import ChunkerPort
from src.domain.ports.embedder_port import EmbedderPort
from src.domain.ports.pdf_loader_port import PdfLoaderPort
from src.domain.ports.vector_store_port import VectorStorePort
from src.infrastructure.outbound.http_embedder_client import HttpEmbedderClient
from src.infrastructure.outbound.pdfplumber_loader import PdfPlumberLoader
from src.infrastructure.outbound.qdrant_vector_store import QdrantVectorStore
from src.infrastructure.outbound.recursive_chunker import RecursiveCharacterChunker


@dataclass
class Container:
    loader: PdfLoaderPort
    chunker: ChunkerPort
    embedder: EmbedderPort
    store: VectorStorePort
    ingest_pdf_use_case: IngestPdfUseCase


def build_container(settings: Settings) -> Container:
    loader: PdfLoaderPort = PdfPlumberLoader()
    chunker: ChunkerPort = RecursiveCharacterChunker(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    embedder: EmbedderPort = HttpEmbedderClient(settings.embedding_url)
    store: VectorStorePort = QdrantVectorStore(settings.qdrant_url)

    use_case = IngestPdfUseCase(
        loader=loader,
        chunker=chunker,
        embedder=embedder,
        store=store,
        collection=settings.qdrant_collection,
        embed_dim=settings.embed_dim,
    )

    return Container(
        loader=loader,
        chunker=chunker,
        embedder=embedder,
        store=store,
        ingest_pdf_use_case=use_case,
    )
