import uuid

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.domain.models import Chunk, PageText
from src.domain.ports.chunker_port import ChunkerPort


class RecursiveCharacterChunker(ChunkerPort):
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 80) -> None:
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def split(self, pages: list[PageText], source: str) -> list[Chunk]:
        chunks: list[Chunk] = []
        for page in pages:
            for piece in self._splitter.split_text(page.text):
                piece = piece.strip()
                if not piece:
                    continue
                # uuid5 con namespace fijo: id determinista (idempotente) y compatible con Qdrant.
                cid = str(
                    uuid.uuid5(
                        uuid.NAMESPACE_URL,
                        f"{source}|{page.page_number}|{piece}",
                    )
                )
                chunks.append(
                    Chunk(
                        id=cid,
                        text=piece,
                        page_number=page.page_number,
                        source=source,
                    )
                )
        return chunks
