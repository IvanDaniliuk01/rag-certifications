from pydantic import BaseModel, Field


class IngestPathRequest(BaseModel):
    path: str = Field(min_length=1)


class IngestResponse(BaseModel):
    chunks: int
    collection: str
    source: str


class HealthResponse(BaseModel):
    status: str
    collection: str
