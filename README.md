# GrowwCG

GrowwCG is an independent Weekly Pulse prototype built from a minimized snapshot of public app-store reviews. It is not affiliated with Groww.

The app is separate from Chatterbox and contains no M4 mutual-fund FAQ code.

## What it does

- Shows overall and side-by-side Android (Google Play) / iOS (Apple App Store) review signals.
- Uses the same inclusion rules for each platform and shows each platform's own sample size and denominators.
- Provides a searchable, filterable review explorer with common identifier redaction.
- Generates an editable pulse draft from transparent keyword-based counts.
- Demonstrates approve/request-changes controls in the browser session only. Nothing is saved, emailed, or published.

## Analysis limits

- This is a deterministic keyword-based first pass, not an AI-agent workflow or semantic clustering.
- Reviews under four words and exact generic-praise phrases are excluded from theme counts.
- 1–2 star ratings are a triage signal, not proof of cause or representative customer sentiment.
- Fee keyword matches do not establish that a fee was misunderstood or charged incorrectly.
- The included snapshot is static; the app does not fetch new reviews.

## Local setup

1. Create and activate a virtual environment:
   - `python -m venv .venv`
   - `.venv\Scripts\activate`
2. Install dependencies:
   - `python -m pip install -r requirements.txt`
3. Run the app:
   - `python -m uvicorn app:app --reload`
   - Open `http://127.0.0.1:8000`

The repository includes `data/review_snapshot.csv`, a minimized public fixture with only platform, rating, date, title, text, and store-listing URL. It has no review IDs, developer replies, or unrelated metadata. Common email, phone, PAN, Aadhaar, long-number, and URL patterns in review text are redacted. Raw review files and intermediate analysis exports are excluded by `.gitignore`.

To refresh the snapshot, place the raw input at `data/groww_reviews.csv` and run:

```powershell
python src\review_intelligence\prepare_public_snapshot.py
```

The generator writes only the minimized snapshot. Do not commit the raw input.

## Routes

- `/` — Weekly Pulse dashboard
- `/reviews` — review explorer
- `/about` — methodology and implementation status
- `/api/pulse` — overall and per-platform aggregates
- `POST /api/reviews` — filtered review page
- `/api/health` — health check

## Tests

```powershell
python -m unittest discover -s tests -p "test_review_pulse*.py"
```

## Vercel

The FastAPI entrypoint is configured in `pyproject.toml`. Set the Vercel project root to this repository root; the production app uses the checked-in minimized snapshot.
