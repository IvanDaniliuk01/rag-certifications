from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.bootstrap import build_container
from src.config import get_settings
from src.infrastructure.inbound.http.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    container = build_container(settings)
    app.state.answer_question_use_case = container.answer_question_use_case
    app.state.collection = settings.qdrant_collection
    app.state.llm_model = settings.ollama_model
    try:
        yield
    finally:
        for adapter in (container.embedder, container.llm):
            if hasattr(adapter, "aclose"):
                await adapter.aclose()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="rag-service", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)
    return app


app = create_app()
