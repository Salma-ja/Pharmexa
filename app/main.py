"""FastAPI application entrypoint for Pharmexa (GP1 prototype)."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.service import InteractionService

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(
    title="Pharmexa API",
    description=(
        "GP1 prototype for checking pairwise drug-drug interactions "
        "for pharmacists. Uses educational sample data only."
    ),
    version="0.1.0",
)

service = InteractionService()

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class InteractionCheckRequest(BaseModel):
    """Request payload listing medications to check for interactions."""

    drugs: list[str] = Field(
        ...,
        min_length=2,
        max_length=20,
        examples=[["Warfarin", "Aspirin", "Ibuprofen"]],
        description="At least two medication names or IDs to compare pairwise.",
    )


class DrugSummary(BaseModel):
    id: str
    name: str
    drug_class: str


class InteractionFinding(BaseModel):
    drug_a: str
    drug_b: str
    severity: str
    title: str
    mechanism: str
    recommendation: str


class InteractionCheckResponse(BaseModel):
    checked_drugs: list[str]
    unknown_drugs: list[str]
    total_pairs_checked: int
    overall_risk: str
    summary: dict[str, int]
    interactions: list[InteractionFinding]
    disclaimer: str


@app.get("/", include_in_schema=False)
def read_index() -> FileResponse:
    """Serve the Pharmexa web prototype UI."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health", tags=["System"])
def health_check() -> dict[str, object]:
    """Liveness and dataset readiness check used by Docker and CI."""
    return {
        "status": "ok",
        "service": "pharmexa",
        "version": app.version,
        "drugs_loaded": len(service.drugs),
    }


@app.get("/api/drugs", response_model=list[DrugSummary], tags=["Catalog"])
def list_drugs(
    q: Annotated[
        str | None,
        Query(max_length=80, description="Search by drug name or class"),
    ] = None,
) -> list[dict[str, str]]:
    """List medications available in the GP1 sample dataset."""
    return service.list_drugs(query=q)


@app.post(
    "/api/interactions/check",
    response_model=InteractionCheckResponse,
    tags=["Interactions"],
)
def check_interactions(payload: InteractionCheckRequest) -> dict[str, object]:
    """Check all unique medication pairs for known sample interactions."""
    cleaned = [item.strip() for item in payload.drugs if item.strip()]
    if len(cleaned) < 2:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least two non-empty medication names.",
        )
    return service.check_interactions(cleaned)
