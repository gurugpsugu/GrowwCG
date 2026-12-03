"""Best-effort public-store review fetches for the GrowwCG demo."""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from json import JSONDecodeError
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from google_play_scraper import Sort, reviews as google_play_reviews
from google_play_scraper.exceptions import GooglePlayScraperException

from src.review_intelligence.pulse_data import redact_review_text

GOOGLE_PLAY_APP_ID = "com.nextbillion.groww"
APPLE_APP_ID = "1404871703"
GOOGLE_PLAY_URL = "https://play.google.com/store/apps/details?id=com.nextbillion.groww"
APPLE_STORE_URL = "https://apps.apple.com/in/app/groww-stocks-mutual-fund-ipo/id1404871703"
GOOGLE_REVIEW_LIMIT = 100
APPLE_REVIEW_LIMIT = 50
REVIEW_WINDOW = timedelta(days=7)


class ReviewFetchError(RuntimeError):
    """Raised when a public store cannot provide a usable review feed."""


def _parse_datetime(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    else:
        return None

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _in_window(value: Any, start: datetime, end: datetime) -> datetime | None:
    parsed = _parse_datetime(value)
    return parsed if parsed is not None and start <= parsed <= end else None


def _clean_row(
    platform: str,
    rating: Any,
    review_date: datetime,
    title: Any,
    text: Any,
    source_url: str,
) -> dict[str, str]:
    try:
        normalized_rating = int(rating)
    except (TypeError, ValueError):
        normalized_rating = 0

    return {
        "platform": platform,
        "rating": str(normalized_rating) if 1 <= normalized_rating <= 5 else "",
        "review_date": review_date.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "review_title": redact_review_text(str(title or ""))[:300],
        "review_text": redact_review_text(str(text or ""))[:4000],
        "source_url": source_url,
    }


def normalize_google_reviews(
    items: list[dict[str, Any]],
    start: datetime,
    end: datetime,
) -> list[dict[str, str]]:
    rows = []
    for item in items:
        if not isinstance(item, dict):
            raise ReviewFetchError("Google Play returned an unexpected review record.")
        review_date = _in_window(item.get("at"), start, end)
        if review_date is None:
            continue
        rows.append(_clean_row(
            "Google Play",
            item.get("score"),
            review_date,
            item.get("title"),
            item.get("content"),
            GOOGLE_PLAY_URL,
        ))
    return rows


def normalize_apple_reviews(
    payload: dict[str, Any],
    start: datetime,
    end: datetime,
) -> list[dict[str, str]]:
    feed = payload.get("feed")
    if not isinstance(feed, dict):
        raise ReviewFetchError("Apple App Store returned an unexpected review feed.")
    entries = feed.get("entry", [])
    if not isinstance(entries, list):
        raise ReviewFetchError("Apple App Store returned an unexpected review list.")

    rows = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        review_date = _in_window(
            _feed_label(entry.get("updated")),
            start,
            end,
        )
        if review_date is None:
            continue
        rows.append(_clean_row(
            "Apple App Store",
            _feed_label(entry.get("im:rating")),
            review_date,
            _feed_label(entry.get("title")),
            _feed_label(entry.get("content")),
            APPLE_STORE_URL,
        ))
    return rows


def _feed_label(value: Any) -> str:
    return str(value.get("label") or "") if isinstance(value, dict) else ""


def _fetch_google_reviews(start: datetime, end: datetime) -> list[dict[str, str]]:
    try:
        items, _ = google_play_reviews(
            GOOGLE_PLAY_APP_ID,
            lang="en",
            country="in",
            sort=Sort.NEWEST,
            count=GOOGLE_REVIEW_LIMIT,
        )
    except (GooglePlayScraperException, OSError, ValueError) as error:
        raise ReviewFetchError("Google Play review fetch failed.") from error
    if not isinstance(items, list):
        raise ReviewFetchError("Google Play returned an unexpected review list.")
    return normalize_google_reviews(items, start, end)


def _fetch_apple_reviews(start: datetime, end: datetime) -> list[dict[str, str]]:
    url = (
        "https://itunes.apple.com/in/rss/customerreviews/page=1/"
        f"id={APPLE_APP_ID}/sortby=mostrecent/json"
    )
    request = Request(url, headers={"User-Agent": "GrowwCG review demo"})
    try:
        with urlopen(request, timeout=8) as response:
            payload = json.load(response)
    except (HTTPError, URLError, TimeoutError, JSONDecodeError, OSError) as error:
        raise ReviewFetchError("Apple App Store review fetch failed.") from error
    if not isinstance(payload, dict):
        raise ReviewFetchError("Apple App Store returned an invalid response.")
    return normalize_apple_reviews(payload, start, end)


def fetch_weekly_reviews(now: datetime | None = None) -> dict[str, Any]:
    """Fetch at most one page per store and keep reviews from the last seven days."""
    end = _parse_datetime(now or datetime.now(timezone.utc))
    if end is None:
        raise ValueError("The review fetch time must be a valid datetime.")
    start = end - REVIEW_WINDOW

    with ThreadPoolExecutor(max_workers=2) as executor:
        google_future = executor.submit(_fetch_google_reviews, start, end)
        apple_future = executor.submit(_fetch_apple_reviews, start, end)
        rows_by_platform: dict[str, list[dict[str, str]]] = {}
        failures = []
        for platform, future in (
            ("Google Play", google_future),
            ("Apple App Store", apple_future),
        ):
            try:
                rows_by_platform[platform] = future.result()
            except ReviewFetchError as error:
                failures.append(str(error))

    if failures:
        raise ReviewFetchError(" ".join(failures))

    reviews = rows_by_platform["Google Play"] + rows_by_platform["Apple App Store"]
    reviews.sort(key=lambda row: row["review_date"], reverse=True)
    return {
        "reviews": reviews,
        "fetched_at": end.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "window_start": start.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "window_end": end.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "counts": {
            "Google Play": len(rows_by_platform["Google Play"]),
            "Apple App Store": len(rows_by_platform["Apple App Store"]),
        },
        "caps": {
            "Google Play": GOOGLE_REVIEW_LIMIT,
            "Apple App Store": APPLE_REVIEW_LIMIT,
        },
    }
