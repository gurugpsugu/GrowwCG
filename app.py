"""Vercel/FastAPI entrypoint for the independent GrowwCG prototype."""

from __future__ import annotations

from collections import Counter
from datetime import datetime
from threading import Lock
from time import monotonic
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

from src.review_intelligence.pulse_data import (
    REVIEW_MOOD_RATINGS,
    REVIEW_TONES,
    REVIEW_THEMES,
    build_pulse,
    list_reviews,
    load_reviews,
    redact_review_text,
)
from src.review_intelligence.live_review_store import (
    LIVE_ARCHIVE_PATH,
    LiveReviewStoreError,
    append_fetched_reviews,
    ensure_local_archive_available,
    get_archive_status,
    get_latest_batch,
    is_local_archive_available,
)
from src.review_intelligence.weekly_review_fetch import (
    APPLE_REVIEW_LIMIT,
    GOOGLE_REVIEW_LIMIT,
    REVIEW_WINDOW,
    ReviewFetchError,
    fetch_weekly_reviews,
)
from src.ui.review_pulse_page import ABOUT_PAGE, LIVE_FETCH_PAGE, PULSE_PAGE, REVIEWS_PAGE

app = FastAPI(title="GrowwCG", description="Independent Weekly Pulse review prototype")

_FETCH_COOLDOWN_SECONDS = 30
_last_fetch_started: float | None = None
_fetch_lock = Lock()


class LiveReview(BaseModel):
    platform: Literal["Google Play", "Apple App Store"]
    rating: int | None = Field(default=None, ge=1, le=5)
    review_date: str = Field(max_length=40)
    review_title: str = Field(max_length=300)
    review_text: str = Field(max_length=4000)
    source_url: str = Field(max_length=500)


class ReviewSearchRequest(BaseModel):
    source: str = ""
    rating: int | None = None
    mood: str = ""
    tone: str = ""
    theme: str = ""
    query: str = ""
    sort: str = "newest"
    page: int = 1
    page_size: int = 20
    live_reviews: list[LiveReview] | None = Field(default=None, max_length=150)


class LiveReviewBatch(BaseModel):
    reviews: list[LiveReview] = Field(max_length=150)


def _review_rows(reviews: list[LiveReview]) -> list[dict[str, str]]:
    return [
        {
            "platform": review.platform,
            "rating": str(review.rating) if review.rating is not None else "",
            "review_date": review.review_date,
            "review_title": redact_review_text(review.review_title),
            "review_text": redact_review_text(review.review_text),
            "source_url": review.source_url,
        }
        for review in reviews
    ]


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return PULSE_PAGE


@app.get("/reviews", response_class=HTMLResponse)
def reviews_home() -> str:
    return REVIEWS_PAGE


@app.get("/live-fetch", response_class=HTMLResponse)
def live_fetch_home() -> str:
    return LIVE_FETCH_PAGE


@app.get("/about", response_class=HTMLResponse)
def about() -> str:
    return ABOUT_PAGE


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/live-fetch/archive-status")
def live_archive_status() -> dict[str, Any]:
    try:
        return get_archive_status()
    except LiveReviewStoreError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except OSError as error:
        raise HTTPException(status_code=503, detail="The local review archive is unavailable.") from error
    except ValueError as error:
        raise HTTPException(status_code=500, detail="The supplied review snapshot is invalid.") from error


@app.get("/api/live-fetch/archive.csv")
def download_live_archive() -> FileResponse:
    try:
        ensure_local_archive_available()
    except LiveReviewStoreError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    if not LIVE_ARCHIVE_PATH.exists():
        raise HTTPException(status_code=404, detail="No appended review CSV exists yet.")
    return FileResponse(
        LIVE_ARCHIVE_PATH,
        media_type="text/csv",
        filename="review_snapshot_with_live_reviews.csv",
    )


@app.get("/api/live-fetch/batches/{batch_id}")
def live_fetch_batch(batch_id: str) -> dict[str, Any]:
    try:
        batch = get_latest_batch(batch_id)
        end = datetime.fromisoformat(batch["fetched_at"].replace("Z", "+00:00"))
        start = end - REVIEW_WINDOW
        counts = Counter(review["platform"] for review in batch["reviews"])
        batch["window_start"] = start.isoformat(timespec="seconds").replace("+00:00", "Z")
        batch["window_end"] = end.isoformat(timespec="seconds").replace("+00:00", "Z")
        batch["counts"] = {
            "Google Play": counts.get("Google Play", 0),
            "Apple App Store": counts.get("Apple App Store", 0),
        }
        batch["caps"] = {
            "Google Play": GOOGLE_REVIEW_LIMIT,
            "Apple App Store": APPLE_REVIEW_LIMIT,
        }
        batch["archive"] = get_archive_status()
        batch["analysis"] = build_pulse(batch["reviews"])
        return batch
    except LiveReviewStoreError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except OSError as error:
        raise HTTPException(status_code=503, detail="The local review archive is unavailable.") from error
    except ValueError as error:
        raise HTTPException(status_code=500, detail="The saved live review batch is invalid.") from error


@app.get("/api/pulse")
def pulse() -> dict[str, Any]:
    try:
        return build_pulse(load_reviews())
    except OSError as error:
        raise HTTPException(status_code=503, detail="The local review snapshot is unavailable.") from error
    except ValueError as error:
        raise HTTPException(status_code=500, detail="The local review snapshot is invalid.") from error


@app.post("/api/live-pulse")
def live_pulse(request: LiveReviewBatch) -> dict[str, Any]:
    return build_pulse(_review_rows(request.reviews))


@app.post("/api/fetch-weekly-reviews")
def fetch_weekly_review_batch() -> dict[str, Any]:
    global _last_fetch_started
    if is_local_archive_available():
        try:
            ensure_local_archive_available()
        except LiveReviewStoreError as error:
            raise HTTPException(status_code=503, detail=str(error)) from error

    with _fetch_lock:
        now = monotonic()
        if (
            _last_fetch_started is not None
            and now - _last_fetch_started < _FETCH_COOLDOWN_SECONDS
        ):
            raise HTTPException(
                status_code=429,
                detail="A demo review pull was triggered recently. Please wait 30 seconds and try again.",
            )
        _last_fetch_started = now

    try:
        batch = fetch_weekly_reviews()
    except ReviewFetchError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error

    if not is_local_archive_available():
        batch["archive"] = None
        batch["persistence_available"] = False
        batch["analysis"] = build_pulse(batch["reviews"])
        return batch

    try:
        batch["archive"] = append_fetched_reviews(batch)
        batch["persistence_available"] = True
        batch["analysis"] = build_pulse(batch["reviews"])
        return batch
    except LiveReviewStoreError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except (OSError, ValueError) as error:
        raise HTTPException(
            status_code=503,
            detail="The fetched reviews could not be appended to the local CSV archive.",
        ) from error


@app.post("/api/reviews")
def review_list(request: ReviewSearchRequest) -> dict[str, Any]:
    if request.source and request.source not in {"Google Play", "Apple App Store"}:
        raise HTTPException(status_code=400, detail="Unknown review source.")
    if request.rating is not None and request.rating not in range(1, 6):
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5.")
    if request.mood and request.mood not in REVIEW_MOOD_RATINGS:
        raise HTTPException(status_code=400, detail="Unknown mood filter.")
    if request.tone and request.tone not in REVIEW_TONES:
        raise HTTPException(status_code=400, detail="Unknown tone filter.")
    if request.theme and request.theme not in REVIEW_THEMES:
        raise HTTPException(status_code=400, detail="Unknown review theme.")
    if request.sort not in {"newest", "oldest"}:
        raise HTTPException(status_code=400, detail="Sort must be newest or oldest.")
    if request.live_reviews is not None:
        rows = _review_rows(request.live_reviews)
    else:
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
            mood=request.mood,
            tone=request.tone,
            theme=request.theme,
            query=request.query,
            sort=request.sort,
            page=request.page,
            page_size=request.page_size,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
