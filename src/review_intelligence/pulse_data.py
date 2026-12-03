"""Local, inspectable review analysis for the Weekly Pulse prototype."""

from __future__ import annotations

import csv
import re
from collections import Counter
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REVIEWS_PATH = PROJECT_ROOT / "data" / "review_snapshot.csv"

MIN_REVIEW_WORDS = 4
GENERIC_PRAISE = {
    "good",
    "good app",
    "great",
    "great app",
    "nice",
    "nice app",
    "very good",
    "very good app",
    "excellent",
    "excellent app",
    "best app",
    "awesome",
    "super",
    "thank you",
    "thanks",
    "good platform",
    "very good platform",
    "its good platform",
    "its very good platform",
    "it is very nice",
    "its very nice",
    "best app to grow",
    "very useful this platform",
    "very useful",
    "awesome experience",
}

THEME_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "Fees and charges",
        ("brokerage", "charge", "charges", "fee", "fees", "dp charge", "stt", "gst", "deduct", "hidden"),
    ),
    (
        "Account and support",
        (
            "customer care", "customer support", "customer service", "support", "help desk",
            "refund", "withdraw", "withdrawal", "deposit", "bank", "kyc", "account",
            "verification", "ticket", "login", "log in", "sign in", "sign up", "signup",
            "register", "otp", "amount deducted", "money deducted", "not credited",
            "amount stuck", "money stuck", "funds stuck", "lost my money", "money lost",
            "amount not deposited", "not deposited", "usd amount", "wallet",
            "wallet balance", "balance not showing", "balance not updated",
        ),
    ),
    (
        "Trading and orders",
        (
            "order", "orders", "trading", "trade", "treading", "stock", "stocks", "f&o",
            "option", "option chain", "stop loss", "stoploss", "execution", "intraday", "ipo",
            "margin", "position",
        ),
    ),
    (
        "App reliability",
        (
            "not working", "crash", "crashes", "freeze", "frozen", "lag", "slow", "loading",
            "not loading", "error", "bug", "bugs", "glitch", "hang", "server", "server down",
            "not responding", "failed", "fail", "freze",
        ),
    ),
    (
        "Mutual funds",
        ("mutual fund", "sip", "nav", "redemption", "redeem", "portfolio", "elss", "scheme"),
    ),
    (
        "Device and notifications",
        (
            "ipad", "iphone", "tablet", "native app", "notification", "notifications",
            "alert sound", "notification sound", "notification volume",
        ),
    ),
    (
        "Feature requests",
        (
            "feature", "please add", "suggestion", "suggest", "would like", "request",
            "add option", "redesign", "optimise", "optimize", "improve", "improvement",
        ),
    ),
    (
        "Investing education",
        (
            "tutorial", "education", "teach", "candle", "chart analysis", "market analysis",
            "how to", "learn", "knowledge",
        ),
    ),
    (
        "Ease of use",
        (
            "easy", "easy to use", "simple", "user interface", "interface", "beginner",
            "clean", "clear", "navigation", "intuitive", "user friendly", "user-friendly",
            "user experience", "ui", "ux", "ui/ux", "design",
        ),
    ),
)
REVIEW_THEMES = tuple(theme for theme, _ in THEME_RULES) + ("Other / unclear",)
REVIEW_MOOD_RATINGS = {
    "critical": (1, 2),
    "mixed": (3,),
    "positive": (4, 5),
    "unrated": (),
}
TONE_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "sarcastic",
        ("yeah right", "as if", "thanks for nothing", "what a joke", "so much for", "sure, why not"),
    ),
    (
        "insulting",
        ("idiot", "idiotic", "stupid", "moron", "dumb", "fool", "useless people"),
    ),
    (
        "genuine",
        ("honestly", "genuinely", "sincerely", "from my experience", "i appreciate", "i am grateful"),
    ),
    (
        "playful",
        ("haha", "hahaha", "lol", "lmao", "😂", "😅"),
    ),
    (
        "frustrated",
        ("frustrated", "fed up", "unacceptable", "annoyed", "disappointed", "tired of", "again and again"),
    ),
    (
        "confused",
        ("confused", "unclear", "don't understand", "do not understand", "not sure", "how do i", "why does"),
    ),
)
REVIEW_TONES = tuple(tone for tone, _ in TONE_RULES) + ("unclear",)

FEE_MENTION_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Brokerage", ("brokerage",)),
    ("DP charges", ("dp charge", "dp charges")),
    ("Taxes and statutory charges", ("stt", "stamp duty", "gst", "sebi charge")),
    ("Expense ratio", ("expense ratio",)),
    ("Exit load", ("exit load",)),
    ("Other fees or charges", ("fee", "fees", "charge", "charges", "deduct")),
)
def _compile_terms(terms: tuple[str, ...]) -> re.Pattern[str]:
    alternatives = "|".join(re.escape(term) for term in sorted(terms, key=len, reverse=True))
    return re.compile(rf"(?<!\w)(?:{alternatives})(?!\w)")


_THEME_PATTERNS = tuple((theme, _compile_terms(terms)) for theme, terms in THEME_RULES)
_TONE_PATTERNS = tuple((tone, _compile_terms(terms)) for tone, terms in TONE_RULES)
_FEE_MENTION_PATTERNS = tuple((label, _compile_terms(terms)) for label, terms in FEE_MENTION_RULES)
PLATFORM_LABELS = {
    "Google Play": "Google Play · Android",
    "Apple App Store": "Apple App Store · iOS",
}

_WORD_RE = re.compile(r"\b[\w'-]+\b", re.UNICODE)
_EMAIL_RE = re.compile(r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+(?![\w-])", re.IGNORECASE)
_PAN_RE = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.IGNORECASE)
_AADHAAR_RE = re.compile(r"(?<!\d)(?:\d[ -]?){11}\d(?!\d)")
_PHONE_RE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)")
_LONG_NUMBER_RE = re.compile(r"(?<!\d)\d{9,18}(?!\d)")
_URL_RE = re.compile(r"\bhttps?://\S+", re.IGNORECASE)
_ACCOUNT_NUMBER_RE = re.compile(
    r"\b((?:account|acct\.?|a/c)\s*(?:number|no\.?|#)?\s*(?:is\s*)?[:#-]?\s*)\d{6,18}\b",
    re.IGNORECASE,
)
_OTP_RE = re.compile(
    r"\b((?:otp|one[- ]time\s+password|verification\s+code)\s*(?:is\s*)?[:#-]?\s*)\d{4,8}\b",
    re.IGNORECASE,
)
_NAME_INTRO_RE = re.compile(
    r"\b(my\s+name\s+is\s+)(?:[\w]\.\s+){0,2}[\w][\w'-]*(?:\s+[\w][\w'-]*){0,2}",
    re.IGNORECASE,
)
_SENSITIVE_SEARCH_RE = re.compile(
    r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|\b[A-Z]{5}\d{4}[A-Z]\b|"
    r"(?<!\d)(?:\d[ -]?){11}\d(?!\d)|(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)|"
    r"(?<!\d)\d{9,18}(?!\d)|"
    r"\b(?:otp|one[- ]time\s+password|verification\s+code)\s*(?:is\s*)?[:#-]?\s*\d{4,8}\b|"
    r"\b(?:account|acct\.?|a/c)\s*(?:number|no\.?|#)?\s*(?:is\s*)?[:#-]?\s*\d{6,18}\b|"
    r"\bmy\s+name\s+is\s+(?:[\w]\.\s+){0,2}[\w][\w'-]*(?:\s+[\w][\w'-]*){0,2}",
    re.IGNORECASE,
)


def load_reviews(path: Path = DEFAULT_REVIEWS_PATH) -> list[dict[str, str]]:
    """Load the checked-in review snapshot; do not make network or model calls."""
    with path.open(encoding="utf-8-sig", newline="") as review_file:
        reader = csv.DictReader(review_file)
        required = {"platform", "rating", "review_date", "review_title", "review_text"}
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Review CSV is missing required columns: {', '.join(sorted(missing))}")
        return [
            {key: str(value or "").strip() for key, value in row.items()}
            for row in reader
        ]


def _rating(row: dict[str, str]) -> int | None:
    try:
        rating = int(float(row.get("rating", "")))
    except (TypeError, ValueError):
        return None
    return rating if 1 <= rating <= 5 else None


def review_mood(rating: int | None) -> str:
    if rating is None:
        return "unrated"
    if rating <= 2:
        return "critical"
    if rating == 3:
        return "mixed"
    return "positive"


def _review_text(row: dict[str, str]) -> str:
    return " ".join(
        value for value in (row.get("review_title", "").strip(), row.get("review_text", "").strip())
        if value
    )


@lru_cache(maxsize=16384)
def classify_review(text: str) -> str:
    normalized = re.sub(r"\s+", " ", text.casefold())
    best_theme = "Other / unclear"
    best_score = 0
    for theme, pattern in _THEME_PATTERNS:
        score = len(pattern.findall(normalized))
        if score > best_score:
            best_theme = theme
            best_score = score
    return best_theme


@lru_cache(maxsize=16384)
def classify_tone(text: str) -> str:
    normalized = re.sub(r"\s+", " ", text.casefold())
    scores = [
        (len(pattern.findall(normalized)), tone)
        for tone, pattern in _TONE_PATTERNS
    ]
    score, tone = max(scores, key=lambda item: item[0], default=(0, "unclear"))
    return tone if score else "unclear"


def _is_generic_praise(text: str, rating: int | None) -> bool:
    normalized = re.sub(r"[^\w\s]", "", text.casefold())
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return rating is not None and rating >= 4 and normalized in GENERIC_PRAISE


@lru_cache(maxsize=16384)
def _word_count(text: str) -> int:
    return len(_WORD_RE.findall(text))


@lru_cache(maxsize=16384)
def _normalized_review_date(value: str) -> str:
    if not value:
        return ""
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date().isoformat()
    except ValueError:
        return ""


def _review_date(row: dict[str, str]) -> str:
    return _normalized_review_date(row.get("review_date", "").strip())


def _fee_mentions(text: str) -> list[str]:
    normalized = text.casefold()
    mentions = [
        label for label, pattern in _FEE_MENTION_PATTERNS
        if pattern.search(normalized)
    ]
    return mentions


def _supporting_reviews(
    candidates: list[tuple[dict[str, str], str, int | None]],
) -> list[dict[str, Any]]:
    by_platform: dict[str, list[tuple[dict[str, str], str, int | None]]] = {}
    for candidate in candidates:
        platform = candidate[0].get("platform") or "Unknown"
        by_platform.setdefault(platform, []).append(candidate)

    def rank(candidate: tuple[dict[str, str], str, int | None]) -> tuple[bool, int, str]:
        row, text, rating = candidate
        return (
            rating is not None and rating <= 2,
            _word_count(text),
            _review_date(row),
        )

    platform_order = [platform for platform in PLATFORM_LABELS if platform in by_platform]
    platform_order.extend(sorted(set(by_platform).difference(platform_order)))
    selected = [
        max(by_platform[platform], key=rank)
        for platform in platform_order
    ][:2]
    if len(selected) < 2:
        selected_ids = {id(candidate[0]) for candidate in selected}
        remaining = [
            candidate
            for candidate in candidates
            if id(candidate[0]) not in selected_ids
        ]
        remaining.sort(key=rank, reverse=True)
        selected.extend(remaining[:2 - len(selected)])

    examples = []
    for row, text, rating in selected:
        quote = redact_review_text(text)
        examples.append({
            "platform": row.get("platform") or "Unknown",
            "rating": rating,
            "date": _review_date(row),
            "quote": quote,
        })
    return examples


def _build_segment(rows: list[dict[str, str]]) -> dict[str, Any]:
    ratings = [_rating(row) for row in rows]
    valid_ratings = [rating for rating in ratings if rating is not None]
    dates = sorted(date for date in (_review_date(row) for row in rows) if date)

    excluded_short = 0
    excluded_praise = 0
    themes: Counter[str] = Counter()
    negative_by_theme: Counter[str] = Counter()
    platform_by_theme: dict[str, Counter[str]] = {}
    examples_by_theme: dict[str, list[tuple[dict[str, str], str, int | None]]] = {}
    fee_mentions: Counter[str] = Counter()

    for row in rows:
        text = _review_text(row)
        rating = _rating(row)
        if _is_generic_praise(text, rating):
            excluded_praise += 1
            continue
        if _word_count(text) < MIN_REVIEW_WORDS:
            excluded_short += 1
            continue

        theme = classify_review(text)
        themes[theme] += 1
        platform = row.get("platform") or "Unknown"
        platform_by_theme.setdefault(theme, Counter()).update([platform])
        examples_by_theme.setdefault(theme, []).append((row, text, rating))
        if rating is not None and rating <= 2:
            negative_by_theme[theme] += 1
        fee_mentions.update(_fee_mentions(text))

    analyzed = sum(themes.values())
    theme_rows = []
    for theme, count in themes.most_common():
        negative_count = negative_by_theme[theme]
        theme_rows.append({
            "theme": theme,
            "review_count": count,
            "share_pct": round(count / analyzed * 100, 1) if analyzed else 0,
            "negative_count": negative_count,
            "negative_share_pct": round(negative_count / count * 100, 1) if count else 0,
            "negative_share_of_analyzed_pct": round(negative_count / analyzed * 100, 1) if analyzed else 0,
            "platform_counts": dict(platform_by_theme[theme]),
            "supporting_reviews": _supporting_reviews(examples_by_theme[theme]),
        })
    top_themes = [item for item in theme_rows if item["theme"] != "Other / unclear"][:3]
    top_issues = sorted(
        (
            item for item in theme_rows
            if item["negative_count"] > 0 and item["theme"] != "Other / unclear"
        ),
        key=lambda item: (-item["negative_count"], item["theme"]),
    )[:3]
    rating_counts = {
        str(star): sum(rating == star for rating in valid_ratings)
        for star in range(1, 6)
    }
    low_star_count = rating_counts["1"] + rating_counts["2"]

    return {
        "dataset_reviews": len(rows),
        "analyzed_reviews": analyzed,
        "low_star_count": low_star_count,
        "low_star_share_pct": round(low_star_count / len(valid_ratings) * 100, 1) if valid_ratings else 0,
        "excluded": {
            "too_short": excluded_short,
            "generic_praise": excluded_praise,
        },
        "date_range": {
            "from": dates[0] if dates else None,
            "to": dates[-1] if dates else None,
        },
        "average_rating": round(sum(valid_ratings) / len(valid_ratings), 2) if valid_ratings else None,
        "rating_counts": rating_counts,
        "themes": theme_rows,
        "top_themes": top_themes,
        "top_issues": top_issues,
        "fee_mentions": [
            {"label": label, "count": count}
            for label, count in fee_mentions.most_common()
        ],
    }


def _cross_platform_divergence(
    platform_segments: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    platforms = [platform for platform in PLATFORM_LABELS if platform in platform_segments]
    if len(platforms) != 2:
        return {"available": False, "reason": "Two platform samples are needed for comparison."}

    left_platform, right_platform = platforms
    left = platform_segments[left_platform]
    right = platform_segments[right_platform]
    if not left["analyzed_reviews"] or not right["analyzed_reviews"]:
        return {"available": False, "reason": "Both platforms need analyzed reviews for comparison."}

    themes_by_platform = {
        left_platform: {item["theme"]: item for item in left["themes"]},
        right_platform: {item["theme"]: item for item in right["themes"]},
    }
    theme_names = sorted(set(themes_by_platform[left_platform]) | set(themes_by_platform[right_platform]))
    differences = []
    common_themes = []
    for theme in theme_names:
        left_theme = themes_by_platform[left_platform].get(theme)
        right_theme = themes_by_platform[right_platform].get(theme)
        left_count = left_theme["review_count"] if left_theme else 0
        right_count = right_theme["review_count"] if right_theme else 0
        left_share = round(left_count / left["analyzed_reviews"] * 100, 1)
        right_share = round(right_count / right["analyzed_reviews"] * 100, 1)
        difference = {
            "theme": theme,
            "left_share_pct": left_share,
            "right_share_pct": right_share,
            "difference_pp": round(abs(left_share - right_share), 1),
        }
        if theme != "Other / unclear":
            differences.append(difference)
        if theme != "Other / unclear" and left_count and right_count:
            common_themes.append(difference)

    leading_complaints = {}
    for platform, segment in ((left_platform, left), (right_platform, right)):
        leading = max(
            (item for item in segment["themes"] if item["theme"] != "Other / unclear"),
            key=lambda item: item["negative_share_of_analyzed_pct"],
            default=None,
        )
        leading_complaints[platform] = (
            {
                "theme": leading["theme"],
                "negative_count": leading["negative_count"],
                "negative_share_of_analyzed_pct": leading["negative_share_of_analyzed_pct"],
            }
            if leading and leading["negative_count"]
            else None
        )

    return {
        "available": True,
        "platforms": platforms,
        "leading_low_star_themes": leading_complaints,
        "unclassified_share_pct": {
            left_platform: next(
                (item["share_pct"] for item in left["themes"] if item["theme"] == "Other / unclear"),
                0,
            ),
            right_platform: next(
                (item["share_pct"] for item in right["themes"] if item["theme"] == "Other / unclear"),
                0,
            ),
        },
        "common_themes": sorted(
            common_themes,
            key=lambda item: (-max(item["left_share_pct"], item["right_share_pct"]), item["theme"]),
        )[:5],
        "largest_share_differences": sorted(
            differences,
            key=lambda item: (-item["difference_pp"], item["theme"]),
        )[:3],
        "share_basis": "Percentage of analyzed reviews in each platform's aligned sample.",
    }


def build_pulse(rows: list[dict[str, str]]) -> dict[str, Any]:
    """Build evidence-backed aggregates using the date overlap shared by platforms."""
    source_platform_rows: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        platform = row.get("platform") or "Unknown"
        source_platform_rows.setdefault(platform, []).append(row)

    source_date_ranges = {}
    for platform, platform_items in source_platform_rows.items():
        dates = sorted(date for date in (_review_date(row) for row in platform_items) if date)
        source_date_ranges[platform] = {
            "from": dates[0] if dates else None,
            "to": dates[-1] if dates else None,
        }

    has_dates_for_all = bool(source_platform_rows) and all(
        date_range["from"] is not None
        for date_range in source_date_ranges.values()
    )
    comparison_from = None
    comparison_to = None
    status = "missing-dates"
    if has_dates_for_all:
        comparison_from = max(date_range["from"] for date_range in source_date_ranges.values())
        comparison_to = min(date_range["to"] for date_range in source_date_ranges.values())
        status = "available" if comparison_from <= comparison_to else "no-overlap"

    comparison_rows = [
        row for row in rows
        if status == "available"
        and comparison_from <= _review_date(row) <= comparison_to
    ]
    aligned_platforms = {row.get("platform") or "Unknown" for row in comparison_rows}
    if status == "available" and aligned_platforms != set(source_platform_rows):
        status = "no-overlap"
        comparison_from = None
        comparison_to = None
        comparison_rows = []

    platform_rows: dict[str, list[dict[str, str]]] = {}
    for row in comparison_rows:
        platform = row.get("platform") or "Unknown"
        platform_rows.setdefault(platform, []).append(row)

    platform_segments = {
        platform: {
            "label": PLATFORM_LABELS.get(platform, platform),
            **_build_segment(items),
        }
        for platform, items in platform_rows.items()
    }
    overview = _build_segment(comparison_rows)
    overview["source_dataset_reviews"] = len(rows)
    overview["source_platform_counts"] = {
        platform: len(items)
        for platform, items in source_platform_rows.items()
    }
    overview["source_date_ranges"] = source_date_ranges
    overview["comparison_window"] = {
        "from": comparison_from if status == "available" else None,
        "to": comparison_to if status == "available" else None,
        "status": status,
        "excluded_reviews": len(rows) - len(comparison_rows),
    }
    overview["platform_counts"] = {
        platform: len(items)
        for platform, items in platform_rows.items()
    }
    overview["platform_segments"] = platform_segments
    overview["cross_platform_divergence"] = _cross_platform_divergence(platform_segments)
    overview["methodology"] = (
        "Platform comparisons use only the overlapping date window shared by every source. "
        "Reviews under four words and exact generic praise are excluded from theme counts using "
        "the same rules for each platform. One primary keyword theme is assigned per included "
        "review; examples are redacted excerpts from this snapshot. Theme shares are descriptive "
        "signals, not proof of cause or representative sentiment. No LLM is used."
    )
    return overview


def redact_review_text(text: str) -> str:
    """Redact common contact and financial identifiers before review text is returned."""
    redacted = _URL_RE.sub("[link removed]", text)
    redacted = _EMAIL_RE.sub("[redacted]", redacted)
    redacted = _PAN_RE.sub("[redacted]", redacted)
    redacted = _AADHAAR_RE.sub("[redacted]", redacted)
    redacted = _PHONE_RE.sub("[redacted]", redacted)
    redacted = _OTP_RE.sub(r"\1[redacted]", redacted)
    redacted = _ACCOUNT_NUMBER_RE.sub(r"\1[redacted]", redacted)
    redacted = _LONG_NUMBER_RE.sub("[redacted]", redacted)
    redacted = _NAME_INTRO_RE.sub(r"\1[redacted]", redacted)
    return re.sub(r"\s+", " ", redacted).strip()


def validate_search_term(query: str) -> str:
    term = query.strip()
    if len(term) > 80:
        raise ValueError("Search terms must be 80 characters or fewer.")
    if _SENSITIVE_SEARCH_RE.search(term):
        raise ValueError("Do not search for personal or account identifiers.")
    return term


def _safe_source_url(value: str) -> str | None:
    parsed = urlparse(value)
    if parsed.scheme != "https" or parsed.hostname not in {"play.google.com", "apps.apple.com"}:
        return None
    return value


def list_reviews(
    rows: list[dict[str, str]],
    *,
    source: str = "",
    rating: int | None = None,
    mood: str = "",
    tone: str = "",
    theme: str = "",
    query: str = "",
    sort: str = "newest",
    page: int = 1,
    page_size: int = 20,
) -> dict[str, Any]:
    if page < 1:
        raise ValueError("Page must be at least 1.")
    if page_size < 1 or page_size > 50:
        raise ValueError("Page size must be between 1 and 50.")
    if mood and mood not in REVIEW_MOOD_RATINGS:
        raise ValueError("Unknown mood filter.")
    if tone and tone not in REVIEW_TONES:
        raise ValueError("Unknown tone filter.")
    if theme and theme not in REVIEW_THEMES:
        raise ValueError("Unknown review theme.")
    if sort not in {"newest", "oldest"}:
        raise ValueError("Sort must be newest or oldest.")
    safe_query = validate_search_term(query).casefold()

    matches = []
    for row in rows:
        if source and row.get("platform") != source:
            continue
        row_rating = _rating(row)
        if rating is not None and row_rating != rating:
            continue
        text = _review_text(row)
        if safe_query and safe_query not in text.casefold():
            continue
        row_tone = classify_tone(text)
        if tone and row_tone != tone:
            continue
        row_theme = classify_review(text)
        if theme and row_theme != theme:
            continue
        if mood == "unrated" and row_rating is not None:
            continue
        if mood and mood != "unrated" and row_rating not in REVIEW_MOOD_RATINGS[mood]:
            continue
        matches.append((row, text, row_rating, row_theme))

    matches.sort(key=lambda item: _review_date(item[0]), reverse=sort == "newest")
    total = len(matches)
    start = (page - 1) * page_size
    items = []
    for row, text, rating_value, theme_value in matches[start:start + page_size]:
        items.append({
            "platform": row.get("platform") or "Unknown",
            "rating": rating_value,
            "mood": review_mood(rating_value),
            "tone": classify_tone(text),
            "date": _review_date(row),
            "text": redact_review_text(text),
            "theme": theme_value,
            "fee_mentions": _fee_mentions(text),
            "source_url": _safe_source_url(row.get("source_url", "")),
        })
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size,
    }
