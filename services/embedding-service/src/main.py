from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.bootstrap import build_container
from src.config import get_settings
from src.infrastructure.inbound.http.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    container = build_container(settings)
    app.state.embedder = container.embedder
    app.state.embed_texts_use_case = container.embed_texts_use_case
    yield


app = FastAPI(title="embedding-service", lifespan=lifespan)
app.include_router(router)
