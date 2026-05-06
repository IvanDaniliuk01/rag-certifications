from fastapi import APIRouter, Request

from src.application.use_cases.embed_texts import EmbedTextsUseCase
from src.domain.ports.embedder_port import EmbedderPort
from src.infrastructure.inbound.http.dtos import (
    EmbedRequest,
    EmbedResponse,
    HealthResponse,
)

router = APIRouter()


def _embedder(request: Request) -> EmbedderPort:
    return request.app.state.embedder


def _use_case(request: Request) -> EmbedTextsUseCase:
    return request.app.state.embed_texts_use_case


@router.get("/health", response_model=HealthResponse)
async def health(request: Request) -> HealthResponse:
    embedder = _embedder(request)
    return HealthResponse(status="ok", model=embedder.model_name, dim=embedder.dim)


@router.post("/embed", response_model=EmbedResponse)
async def embed(request: Request, payload: EmbedRequest) -> EmbedResponse:
    use_case = _use_case(request)
    vectors = await use_case.execute(payload.texts)
    embedder = _embedder(request)
    return EmbedResponse(
        vectors=[list(v.values) for v in vectors],
        model=embedder.model_name,
        dim=embedder.dim,
    )
