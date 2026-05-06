from fastapi import APIRouter, Request

from src.application.use_cases.answer_question import AnswerQuestionUseCase
from src.domain.models import Message
from src.infrastructure.inbound.http.dtos import (
    AskRequest,
    AskResponse,
    CitationDTO,
    HealthResponse,
)

router = APIRouter()


def _use_case(request: Request) -> AnswerQuestionUseCase:
    return request.app.state.answer_question_use_case


@router.get("/health", response_model=HealthResponse)
async def health(request: Request) -> HealthResponse:
    return HealthResponse(
        status="ok",
        collection=request.app.state.collection,
        model=request.app.state.llm_model,
    )


@router.post("/ask", response_model=AskResponse)
async def ask(request: Request, payload: AskRequest) -> AskResponse:
    use_case = _use_case(request)
    history = [Message(role=m.role, content=m.content) for m in payload.history]
    result = await use_case.execute(payload.question, history=history)
    return AskResponse(
        answer=result.text,
        sources=[
            CitationDTO(
                page_number=c.page_number,
                snippet=c.snippet,
                score=c.score,
                source=c.source,
            )
            for c in result.citations
        ],
    )
