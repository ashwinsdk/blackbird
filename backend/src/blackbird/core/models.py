"""Pydantic models for BlackBird. Personal, educational, and legitimate research use only."""

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field, HttpUrl


class ScrapeRequest(BaseModel):
    url: HttpUrl
    depth: int = Field(default=2, ge=1, le=5)
    schema_prompt: str | None = None
    output_format: Literal["json", "markdown"] = "json"
    strict_robots: bool | None = None
    allow_external_links: bool = True
    use_browser: bool = True
    use_llm: bool = False


class ScrapedImage(BaseModel):
    url: str
    alt_text: str | None = None


class ScrapedPage(BaseModel):
    url: str
    title: str | None = None
    text: str
    markdown: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    images: list[ScrapedImage] = Field(default_factory=list)
    tables: list[dict[str, Any]] = Field(default_factory=list)
    comments: list[str] = Field(default_factory=list)
    related_links: list[str] = Field(default_factory=list)
    crawl_depth: int = 1


class ScrapeSummary(BaseModel):
    pages_crawled: int
    started_at: datetime
    finished_at: datetime
    memory_peak_gb: float


class ScrapePayload(BaseModel):
    pages: list[ScrapedPage]
    summary: ScrapeSummary
    llm_output: dict[str, Any] | None = None


class ScrapeJob(BaseModel):
    id: str
    input_url: str
    status: Literal["queued", "running", "completed", "failed"]
    created_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    error: str | None = None
    payload: dict[str, Any] | None = None
