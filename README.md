# GrowwCG

GrowwCG is an independent Weekly Pulse prototype built from a minimized snapshot of public app-store reviews. It is not affiliated with Groww.

The app is separate from Chatterbox and contains no M4 mutual-fund FAQ code.

## What it does

- Shows overall and side-by-side Android (Google Play) / iOS (Apple App Store) review signals.
- Restricts platform comparisons to the date-range overlap shared by both stores, then shows the aligned sample sizes and platform-specific denominators.
- Provides a searchable review explorer with platform, theme, exact-star, and rating-based mood filters, plus newest/oldest sorting and common identifier redaction.
- Keeps the supplied-snapshot analysis separate from a dedicated live-fetch and analysis page.
- Shows primary keyword-theme counts, platform breakdowns, observed cross-platform differences, and redacted excerpts from actual included reviews.
- Generates an editable pulse draft from transparent keyword-based counts.
- Demonstrates approve/request-changes controls in the browser session only. Nothing is saved, emailed, or published.

## Analysis limits

- This is a deterministic keyword-based first pass, not an AI-agent workflow or semantic clustering.
- Each included review gets one primary theme; theme shares and cross-platform gaps are descriptive, not statistical significance tests.
- Evidence excerpts are redacted examples from the supplied snapshot, not proof of cause or representative customer sentiment.
- Reviews under four words and exact generic-praise phrases are excluded from theme counts.
- 1–2 star ratings are a triage signal, not proof of cause or representative customer sentiment.
- Review explorer mood labels are rating buckets only: Critical (1–2 stars), Mixed (3 stars), Positive (4–5 stars), and Unrated. They are not inferred from review wording.
- Fee keyword matches do not establish that a fee was misunderstood or charged incorrectly.
- The checked-in snapshot is static. A separate, optional manual demo fetch uses unofficial public-store scraping.
- The snapshot has no app-version field, so review cards cannot show app versions.

## Live-fetch demonstration

The **Fetch reviews** page (`/live-fetch`) has a **Fetch last 7 days** button and displays analysis of that fetched batch only. The Pulse and Reviews pages always continue to use the original `data/review_snapshot.csv`.

Each pull checks at most 100 Google Play and 50 Apple App Store reviews in India, then keeps only reviews in the rolling seven-day UTC window. The Google Play query is English-language only. Reviewer names and review IDs are discarded; common email, phone, PAN, Aadhaar, long-number, URL, labeled account-number, and labeled OTP patterns, as well as explicit “my name is” introductions, are redacted from titles and text. Automated redaction is imperfect and cannot guarantee PII-free output, so review excerpts before sharing.

After a successful fetch, sanitized reviews are appended to `data/review_snapshot_with_live_reviews.csv`, a cumulative copy seeded from `data/review_snapshot.csv`. The original snapshot is never modified. The appended file identifies original rows, live rows, and fetch batches; overlapping reviews from repeat pulls are retained as separate fetch records. Download the cumulative CSV from the Fetch reviews page. The generated archive is ignored by Git.

This append workflow is local-only. Vercel's function filesystem is not persistent, so the endpoint returns a clear error there instead of claiming the batch was saved. The local route also has a 30-second process-local cooldown; neither it nor the scraper is a production-grade data integration.

## Local setup

1. Create and activate a virtual environment:
   - `python -m venv .venv`
   - `.venv\Scripts\activate`
2. Install dependencies:
   - `python -m pip install -r requirements.txt`
3. Run the app:
   - `python -m uvicorn app:app --reload`
   - Open `http://127.0.0.1:8000`

The repository includes `data/review_snapshot.csv`, a minimized public fixture with only platform, rating, date, title, text, and store-listing URL. It has no review IDs, developer replies, or unrelated metadata. Common email, phone, PAN, Aadhaar, long-number, URL, labeled account-number, and labeled OTP patterns, plus explicit “my name is” introductions, are redacted in review text. Automated redaction is imperfect and cannot guarantee PII-free output. Raw review files and intermediate analysis exports are excluded by `.gitignore`.

In the checked-in snapshot, Google Play covers 2026-10-16 through 2026-11-24 (5,000 records), while Apple App Store covers 2026-09-03 through 2026-11-24 (500 records). The dashboard compares only their shared window, 2026-10-16 through 2026-11-24, and displays both the original coverage and aligned counts.

To refresh the snapshot, place the raw input at `data/groww_reviews.csv` and run:

```powershell
python src\review_intelligence\prepare_public_snapshot.py
```

The generator writes only the minimized snapshot. Do not commit the raw input.

## Routes

- `/` — Weekly Pulse dashboard
- `/reviews` — review explorer
- `/live-fetch` — fetch, separately analyze, and append recent reviews
- `/about` — methodology and implementation status
- `/api/pulse` — overall and per-platform aggregates
- `POST /api/reviews` — filtered review page
- `POST /api/fetch-weekly-reviews` — fetch and append the capped last-seven-days batch locally
- `POST /api/live-pulse` — calculate aggregates from a supplied review batch
- `GET /api/live-fetch/archive-status` — local cumulative CSV counts
- `GET /api/live-fetch/archive.csv` — download the original snapshot plus appended batches
- `GET /api/live-fetch/batches/{batch_id}` — reload one saved live-batch analysis
- `/api/health` — health check

## Tests

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

## Vercel

The FastAPI entrypoint is configured in `pyproject.toml`. Set the Vercel project root to this repository root. The static supplied-snapshot dashboard works on Vercel, but local CSV appends are intentionally disabled there; durable hosted storage must be configured before enabling live fetches on Vercel.
