"""Local append-only archive for sanitized live review batches."""

from __future__ import annotations

import csv
import os
from pathlib import Path
from threading import Lock
from typing import Any
from uuid import uuid4

from src.review_intelligence.pulse_data import load_reviews, redact_review_text

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LIVE_ARCHIVE_PATH = PROJECT_ROOT / "data" / "review_snapshot_with_live_reviews.csv"
REVIEW_FIELDS = (
    "platform",
    "rating",
    "review_date",
    "review_title",
    "review_text",
    "source_url",
)
ARCHIVE_FIELDS = REVIEW_FIELDS + ("record_source", "fetch_batch_id", "fetched_at")
_ARCHIVE_LOCK = Lock()


class LiveReviewStoreError(RuntimeError):
    """Raised when a live review batch cannot be persisted locally."""


def ensure_local_archive_available() -> None:
    if not is_local_archive_available():
        raise LiveReviewStoreError(
            "Live review fetching and CSV appends are local-only; Vercel does not retain "
            "local file changes. Run GrowwCG locally to archive a fetched batch."
        )


def is_local_archive_available() -> bool:
    return not bool(os.environ.get("VERCEL"))


def _archive_row(
    review: dict[str, str],
    record_source: str,
    fetch_batch_id: str = "",
    fetched_at: str = "",
) -> dict[str, str]:
    return {
        "platform": review.get("platform", ""),
        "rating": review.get("rating", ""),
        "review_date": review.get("review_date", ""),
        "review_title": redact_review_text(review.get("review_title", "")),
        "review_text": redact_review_text(review.get("review_text", "")),
        "source_url": review.get("source_url", ""),
        "record_source": record_source,
        "fetch_batch_id": fetch_batch_id,
        "fetched_at": fetched_at,
    }


def _read_archive_counts() -> tuple[int, int, str]:
    original_rows = 0
    live_rows = 0
    latest_batch_id = ""
    with LIVE_ARCHIVE_PATH.open(encoding="utf-8-sig", newline="") as archive_file:
        reader = csv.DictReader(archive_file)
        if tuple(reader.fieldnames or ()) != ARCHIVE_FIELDS:
            raise LiveReviewStoreError("The live review CSV has an unexpected schema.")
        for row in reader:
            if row.get("record_source") == "original_snapshot":
                original_rows += 1
            elif row.get("record_source") == "live_fetch":
                live_rows += 1
                latest_batch_id = row.get("fetch_batch_id", "")
    return original_rows, live_rows, latest_batch_id


def append_fetched_reviews(batch: dict[str, Any]) -> dict[str, Any]:
    """Seed a cumulative CSV from the fixed snapshot, then append this sanitized batch."""
    ensure_local_archive_available()
    reviews = batch.get("reviews")
    fetched_at = batch.get("fetched_at")
    if not isinstance(reviews, list) or not isinstance(fetched_at, str):
        raise LiveReviewStoreError("The fetched review batch has an invalid shape.")
    if any(not isinstance(review, dict) for review in reviews):
        raise LiveReviewStoreError("The fetched review batch contains an invalid row.")

    batch_id = uuid4().hex
    live_rows = [
        _archive_row(review, "live_fetch", batch_id, fetched_at)
        for review in reviews
    ]
    with _ARCHIVE_LOCK:
        LIVE_ARCHIVE_PATH.parent.mkdir(parents=True, exist_ok=True)
        if not LIVE_ARCHIVE_PATH.exists():
            original_rows = load_reviews()
            with LIVE_ARCHIVE_PATH.open("w", encoding="utf-8", newline="") as archive_file:
                writer = csv.DictWriter(archive_file, fieldnames=ARCHIVE_FIELDS)
                writer.writeheader()
                writer.writerows(
                    _archive_row(row, "original_snapshot")
                    for row in original_rows
                )
        else:
            _read_archive_counts()

        with LIVE_ARCHIVE_PATH.open("a", encoding="utf-8", newline="") as archive_file:
            writer = csv.DictWriter(archive_file, fieldnames=ARCHIVE_FIELDS)
            writer.writerows(live_rows)

        original_count, live_count, _ = _read_archive_counts()

    return {
        "file": str(LIVE_ARCHIVE_PATH.relative_to(PROJECT_ROOT)).replace("\\", "/"),
        "batch_id": batch_id,
        "appended_reviews": len(reviews),
        "original_reviews": original_count,
        "archived_live_reviews": live_count,
        "total_reviews": original_count + live_count,
    }


def get_archive_status() -> dict[str, Any]:
    if not is_local_archive_available():
        original_count = len(load_reviews())
        return {
            "exists": False,
            "persistence_available": False,
            "file": str(LIVE_ARCHIVE_PATH.relative_to(PROJECT_ROOT)).replace("\\", "/"),
            "original_reviews": original_count,
            "archived_live_reviews": 0,
            "total_reviews": original_count,
            "latest_batch_id": "",
        }

    ensure_local_archive_available()
    if not LIVE_ARCHIVE_PATH.exists():
        original_count = len(load_reviews())
        return {
            "exists": False,
            "persistence_available": True,
            "file": str(LIVE_ARCHIVE_PATH.relative_to(PROJECT_ROOT)).replace("\\", "/"),
            "original_reviews": original_count,
            "archived_live_reviews": 0,
            "total_reviews": original_count,
            "latest_batch_id": "",
        }

    original_count, live_count, latest_batch_id = _read_archive_counts()
    return {
        "exists": True,
        "persistence_available": True,
        "file": str(LIVE_ARCHIVE_PATH.relative_to(PROJECT_ROOT)).replace("\\", "/"),
        "original_reviews": original_count,
        "archived_live_reviews": live_count,
        "total_reviews": original_count + live_count,
        "latest_batch_id": latest_batch_id,
    }


def get_latest_batch(batch_id: str) -> dict[str, Any]:
    """Return sanitized reviews from one fetch batch stored in the cumulative CSV."""
    ensure_local_archive_available()
    if not LIVE_ARCHIVE_PATH.exists():
        raise FileNotFoundError("No live review archive exists yet.")

    rows = []
    with LIVE_ARCHIVE_PATH.open(encoding="utf-8-sig", newline="") as archive_file:
        reader = csv.DictReader(archive_file)
        if tuple(reader.fieldnames or ()) != ARCHIVE_FIELDS:
            raise LiveReviewStoreError("The live review CSV has an unexpected schema.")
        fetched_at = ""
        for row in reader:
            if row.get("record_source") == "live_fetch" and row.get("fetch_batch_id") == batch_id:
                rows.append({field: row.get(field, "") for field in REVIEW_FIELDS})
                fetched_at = row.get("fetched_at", "")

    if not rows:
        raise FileNotFoundError("The requested live review batch was not found.")

    return {"reviews": rows, "fetched_at": fetched_at, "batch_id": batch_id}
