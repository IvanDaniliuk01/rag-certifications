import tempfile
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request, UploadFile, File

from src.application.use_cases.ingest_pdf import IngestPdfUseCase
from src.infrastructure.inbound.http.dtos import (
    HealthResponse,
    IngestPathRequest,
    IngestResponse,
)

router = APIRouter()


def _use_case(request: Request) -> IngestPdfUseCase:
    return request.app.state.ingest_pdf_use_case


def _collection(request: Request) -> str:
    return request.app.state.collection


@router.get("/health", response_model=HealthResponse)
async def health(request: Request) -> HealthResponse:
    return HealthResponse(status="ok", collection=_collection(request))


@router.post("/ingest/path", response_model=IngestResponse)
async def ingest_path(request: Request, payload: IngestPathRequest) -> IngestResponse:
    path = Path(payload.path)
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"PDF no encontrado: {payload.path}")
    use_case = _use_case(request)
    n = await use_case.execute(str(path))
    return IngestResponse(chunks=n, collection=_collection(request), source=path.name)


@router.post("/ingest", response_model=IngestResponse)
async def ingest_upload(request: Request, file: UploadFile = File(...)) -> IngestResponse:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Solo se aceptan archivos .pdf")
    contents = await file.read()
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(contents)
        tmp_path = tmp.name
    try:
        use_case = _use_case(request)
        n = await use_case.execute(tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)
    return IngestResponse(chunks=n, collection=_collection(request), source=file.filename)
