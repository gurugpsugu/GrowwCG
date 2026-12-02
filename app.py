"""Vercel/FastAPI entrypoint for the independent GrowwCG prototype."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from src.review_intelligence.pulse_data import build_pulse, list_reviews, load_reviews
from src.ui.review_pulse_page import ABOUT_PAGE, PULSE_PAGE, REVIEWS_PAGE

app = FastAPI(title="GrowwCG", description="Independent Weekly Pulse review prototype")


class ReviewSearchRequest(BaseModel):
    source: str = ""
    rating: int | None = None
    query: str = ""
    page: int = 1
    page_size: int = 20


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return PULSE_PAGE


@app.get("/reviews", response_class=HTMLResponse)
def reviews_home() -> str:
    return REVIEWS_PAGE


@app.get("/about", response_class=HTMLResponse)
def about() -> str:
    return ABOUT_PAGE


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/pulse")
def pulse() -> dict[str, Any]:
    try:
        return build_pulse(load_reviews())
    except OSError as error:
        raise HTTPException(status_code=503, detail="The local review snapshot is unavailable.") from error
    except ValueError as error:
        raise HTTPException(status_code=500, detail="The local review snapshot is invalid.") from error


@app.post("/api/reviews")
def review_list(request: ReviewSearchRequest) -> dict[str, Any]:
    if request.source and request.source not in {"Google Play", "Apple App Store"}:
        raise HTTPException(status_code=400, detail="Unknown review source.")
    if request.rating is not None and request.rating not in range(1, 6):
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5.")
    try:
        rows = load_reviews()
    except OSError as error:
        raise HTTPException(status_code=503, detail="The local review snapshot is unavailable.") from error
    except ValueError as error:
        raise HTTPException(status_code=500, detail="The local review snapshot is invalid.") from error
    try:
        return list_reviews(
            rows,
            source=request.source,
            rating=request.rating,
            query=request.query,
            page=request.page,
            page_size=request.page_size,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
