from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.bootstrap import build_container
from src.config import get_settings
from src.infrastructure.inbound.http.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    container = build_container(settings)
    app.state.ingest_pdf_use_case = container.ingest_pdf_use_case
    app.state.collection = settings.qdrant_collection
    app.state.embedder = container.embedder
    try:
        yield
    finally:
        # Cierre del cliente HTTP del adapter de embeddings.
        if hasattr(container.embedder, "aclose"):
            await container.embedder.aclose()


app = FastAPI(title="ingestion-service", lifespan=lifespan)
app.include_router(router)
