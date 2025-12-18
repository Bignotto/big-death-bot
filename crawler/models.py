from __future__ import annotations

from datetime import datetime, date
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class EntityType(str):
    CITY = "city"
    FUNERARIA = "funeraria"


class Entity(BaseModel):
    id: Optional[int] = None
    type: str = Field(..., pattern=r"^(city|funeraria)$")
    name: str
    city: Optional[str] = None
    state: Optional[str] = None
    created_at: Optional[datetime] = None


class Source(BaseModel):
    id: Optional[int] = None
    entity_id: int
    url: str
    status: str = "new"  # new|ok|error|skipped
    last_access: Optional[datetime] = None
    etag: Optional[str] = None
    last_modified: Optional[str] = None
    content_hash: Optional[str] = None
    created_at: Optional[datetime] = None


class Run(BaseModel):
    id: Optional[int] = None
    started_at: datetime
    finished_at: Optional[datetime] = None
    params: dict
    mode: str


class Observation(BaseModel):
    id: Optional[int] = None
    run_id: int
    entity_id: int
    source_id: int
    source_url: str
    period_start: date
    period_end: date
    date_event: Optional[date] = None
    count: int
    content_hash: str
    confidence: float
    method: str  # generic|adapter|llm|regex
    created_at: Optional[datetime] = None


class ErrorRecord(BaseModel):
    id: Optional[int] = None
    run_id: Optional[int] = None
    entity_id: Optional[int] = None
    source_id: Optional[int] = None
    url: Optional[str] = None
    error_type: str
    message: str
    short_stack: Optional[str] = None
    created_at: Optional[datetime] = None


class LLMResult(BaseModel):
    is_obituary: bool
    count_in_period: int = Field(ge=0)
    date_coverage: dict
    confidence: float = Field(ge=0.0, le=1.0)
    notes: str

