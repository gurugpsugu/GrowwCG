import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app as web_app
from src.review_intelligence import live_review_store


class ReviewPulseApiTests(unittest.TestCase):
    def test_live_fetch_has_its_own_page_and_archive_does_not_replace_original_page(self):
        self.assertIn("Fetch reviews", web_app.home())
        self.assertNotIn('id="fetch-live"', web_app.home())
        self.assertIn('id="fetch-live"', web_app.live_fetch_home())
        self.assertIn("live analysis stays separate from the baseline", web_app.live_fetch_home())
        self.assertIn('id="preview-live-email"', web_app.live_fetch_home())
        self.assertIn("function weeklyReviewDraft", web_app.live_fetch_home())
        self.assertIn('id="preview-draft"', web_app.home())
        self.assertIn("openEmailPreview", web_app.home())
        self.assertNotIn("🤖", web_app.reviews_home())

    def test_tone_filter_returns_wording_cues_without_replacing_star_filter(self):
        rows = [
            {
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-11-24",
                "review_title": "",
                "review_text": "Honestly, customer support solved my issue and I appreciate this.",
            },
            {
                "platform": "Apple App Store",
                "rating": "5",
                "review_date": "2026-11-23",
                "review_title": "",
                "review_text": "Yeah right, what a joke this support is.",
            },
        ]
        with patch.object(web_app, "load_reviews", return_value=rows):
            genuine = web_app.review_list(web_app.ReviewSearchRequest(tone="genuine"))
            one_star_genuine = web_app.review_list(web_app.ReviewSearchRequest(tone="genuine", rating=1))
            sarcastic = web_app.review_list(web_app.ReviewSearchRequest(tone="sarcastic"))

        self.assertEqual(genuine["items"][0]["tone"], "genuine")
        self.assertEqual(one_star_genuine["total"], 1)
        self.assertEqual(sarcastic["items"][0]["tone"], "sarcastic")

    def test_pulse_endpoint_exposes_balanced_platform_segments(self):
        result = web_app.pulse()

        self.assertEqual(sum(result["platform_counts"].values()), result["dataset_reviews"])
        self.assertEqual(
            result["platform_segments"]["Google Play"]["label"],
            "Google Play · Android",
        )
        self.assertEqual(
            result["platform_segments"]["Apple App Store"]["label"],
            "Apple App Store · iOS",
        )
        self.assertEqual(
            sum(segment["analyzed_reviews"] for segment in result["platform_segments"].values()),
            result["analyzed_reviews"],
        )

    def test_pulse_endpoint_returns_aggregates_from_the_local_snapshot(self):
        rows = [{
            "platform": "Google Play",
            "rating": "1",
            "review_date": "2026-11-24",
            "review_title": "",
            "review_text": "Orders fail after stop loss trigger",
        }]
        with patch.object(web_app, "load_reviews", return_value=rows):
            result = web_app.pulse()

        self.assertEqual(result["dataset_reviews"], 1)
        self.assertEqual(result["top_issues"][0]["theme"], "Trading and orders")

    def test_review_endpoint_filters_by_source_and_rating(self):
        rows = [
            {
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-11-24",
                "review_title": "",
                "review_text": "Orders fail after stop loss trigger",
            },
            {
                "platform": "Apple App Store",
                "rating": "5",
                "review_date": "2026-11-23",
                "review_title": "",
                "review_text": "A useful review about easy account management",
            },
        ]
        with patch.object(web_app, "load_reviews", return_value=rows):
            result = web_app.review_list(
                web_app.ReviewSearchRequest(source="Google Play", rating=1),
            )

        self.assertEqual(result["total"], 1)
        self.assertEqual(result["items"][0]["platform"], "Google Play")
        self.assertEqual(result["items"][0]["mood"], "critical")

    def test_review_endpoint_combines_mood_and_theme_filters(self):
        rows = [
            {
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-11-24",
                "review_title": "",
                "review_text": "Brokerage charges and fees are too high",
            },
            {
                "platform": "Apple App Store",
                "rating": "3",
                "review_date": "2026-11-23",
                "review_title": "",
                "review_text": "Brokerage charges and fees are still confusing",
            },
            {
                "platform": "Google Play",
                "rating": "5",
                "review_date": "2026-11-22",
                "review_title": "",
                "review_text": "Simple clean interface is easy to use",
            },
            {
                "platform": "Google Play",
                "rating": "",
                "review_date": "2026-11-21",
                "review_title": "",
                "review_text": "A review without a rating",
            },
        ]
        with patch.object(web_app, "load_reviews", return_value=rows):
            critical_fees = web_app.review_list(web_app.ReviewSearchRequest(
                mood="critical",
                theme="Fees and charges",
            ))
            mixed_fees = web_app.review_list(web_app.ReviewSearchRequest(
                mood="mixed",
                theme="Fees and charges",
            ))
            positive_ease = web_app.review_list(web_app.ReviewSearchRequest(
                mood="positive",
                theme="Ease of use",
            ))
            unrated = web_app.review_list(web_app.ReviewSearchRequest(mood="unrated"))
            oldest = web_app.review_list(web_app.ReviewSearchRequest(sort="oldest"))

        self.assertEqual(critical_fees["total"], 1)
        self.assertEqual(critical_fees["items"][0]["mood"], "critical")
        self.assertEqual(mixed_fees["total"], 1)
        self.assertEqual(mixed_fees["items"][0]["mood"], "mixed")
        self.assertEqual(positive_ease["total"], 1)
        self.assertEqual(positive_ease["items"][0]["mood"], "positive")
        self.assertEqual(unrated["total"], 1)
        self.assertEqual(unrated["items"][0]["mood"], "unrated")
        self.assertEqual(oldest["items"][0]["date"], "2026-11-21")

    def test_review_endpoint_rejects_personal_search_and_invalid_source(self):
        with self.assertRaises(web_app.HTTPException) as personal_search:
            web_app.review_list(web_app.ReviewSearchRequest(query="person@example.com"))
        self.assertEqual(personal_search.exception.status_code, 400)

        with self.assertRaises(web_app.HTTPException) as invalid_source:
            web_app.review_list(web_app.ReviewSearchRequest(source="Unknown Store"))
        self.assertEqual(invalid_source.exception.status_code, 400)

        with self.assertRaises(web_app.HTTPException) as invalid_mood:
            web_app.review_list(web_app.ReviewSearchRequest(mood="angry"))
        self.assertEqual(invalid_mood.exception.status_code, 400)

        with self.assertRaises(web_app.HTTPException) as invalid_tone:
            web_app.review_list(web_app.ReviewSearchRequest(tone="angry"))
        self.assertEqual(invalid_tone.exception.status_code, 400)

        with self.assertRaises(web_app.HTTPException) as invalid_theme:
            web_app.review_list(web_app.ReviewSearchRequest(theme="Unclassified"))
        self.assertEqual(invalid_theme.exception.status_code, 400)

        with self.assertRaises(web_app.HTTPException) as invalid_sort:
            web_app.review_list(web_app.ReviewSearchRequest(sort="random"))
        self.assertEqual(invalid_sort.exception.status_code, 400)

    def test_live_review_payload_is_analyzed_and_redacted(self):
        batch = web_app.LiveReviewBatch(reviews=[web_app.LiveReview(
            platform="Google Play",
            rating=1,
            review_date="2026-12-01T10:00:00Z",
            review_title="Account issue",
            review_text="Customer support cannot solve my account issue email help@example.com",
            source_url="https://play.google.com/store/apps/details?id=com.nextbillion.groww",
        )])

        result = web_app.live_pulse(batch)

        self.assertEqual(result["dataset_reviews"], 1)
        quote = result["themes"][0]["supporting_reviews"][0]["quote"]
        self.assertNotIn("help@example.com", quote)

    def test_review_endpoint_can_filter_live_session_reviews(self):
        request = web_app.ReviewSearchRequest(
            source="Apple App Store",
            live_reviews=[web_app.LiveReview(
                platform="Apple App Store",
                rating=2,
                review_date="2026-12-01T10:00:00Z",
                review_title="Account issue",
                review_text="Support did not help with the account problem",
                source_url="https://apps.apple.com/in/app/groww-stocks-mutual-fund-ipo/id1404871703",
            )],
        )

        result = web_app.review_list(request)

        self.assertEqual(result["total"], 1)
        self.assertEqual(result["items"][0]["platform"], "Apple App Store")

    def test_fetch_endpoint_returns_the_scraped_batch(self):
        batch = {
            "reviews": [{
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-12-01",
                "review_title": "Account issue",
                "review_text": "Support cannot solve my account problem",
                "source_url": "https://play.google.com/store/apps/details?id=com.nextbillion.groww",
            }],
            "fetched_at": "2026-12-02T12:00:00Z",
            "window_start": "2026-11-25T12:00:00Z",
            "window_end": "2026-12-02T12:00:00Z",
            "counts": {"Google Play": 0, "Apple App Store": 0},
            "caps": {"Google Play": 100, "Apple App Store": 50},
        }
        archive = {
            "file": "data/review_snapshot_with_live_reviews.csv",
            "batch_id": "batch-id",
            "appended_reviews": 1,
            "original_reviews": 1,
            "archived_live_reviews": 1,
            "total_reviews": 2,
        }
        with (
            patch.object(web_app, "_last_fetch_started", None),
            patch.object(web_app, "fetch_weekly_reviews", return_value=batch),
            patch.object(web_app, "append_fetched_reviews", return_value=archive),
        ):
            result = web_app.fetch_weekly_review_batch()

        self.assertEqual(result["archive"], archive)
        self.assertEqual(result["analysis"]["dataset_reviews"], 1)
        self.assertEqual(result["reviews"], batch["reviews"])

    def test_latest_saved_batch_is_reanalyzed_separately(self):
        stored_batch = {
            "batch_id": "batch-id",
            "fetched_at": "2026-12-02T12:00:00Z",
            "reviews": [{
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-12-01",
                "review_title": "Account issue",
                "review_text": "Support cannot solve my account problem",
                "source_url": "https://play.google.com/store/apps/details?id=com.nextbillion.groww",
            }],
        }
        archive = {"file": "data/review_snapshot_with_live_reviews.csv", "archived_live_reviews": 1}
        with (
            patch.object(web_app, "get_latest_batch", return_value=stored_batch),
            patch.object(web_app, "get_archive_status", return_value=archive),
        ):
            result = web_app.live_fetch_batch("batch-id")

        self.assertEqual(result["window_start"], "2026-11-25T12:00:00Z")
        self.assertEqual(result["counts"], {"Google Play": 1, "Apple App Store": 0})
        self.assertEqual(result["archive"], archive)
        self.assertEqual(result["analysis"]["dataset_reviews"], 1)

    def test_fetch_appends_live_rows_without_changing_original_pulse(self):
        baseline = [{
            "platform": "Google Play",
            "rating": "5",
            "review_date": "2026-11-24",
            "review_title": "",
            "review_text": "The original snapshot review",
            "source_url": "https://play.google.com/store/apps/details?id=com.nextbillion.groww",
        }]
        batch = {
            "reviews": [{
                "platform": "Apple App Store",
                "rating": "1",
                "review_date": "2026-12-01",
                "review_title": "",
                "review_text": "Support cannot solve the account issue",
                "source_url": "https://apps.apple.com/in/app/groww-stocks-mutual-fund-ipo/id1404871703",
            }],
            "fetched_at": "2026-12-02T12:00:00Z",
            "window_start": "2026-11-25T12:00:00Z",
            "window_end": "2026-12-02T12:00:00Z",
            "counts": {"Google Play": 0, "Apple App Store": 1},
            "caps": {"Google Play": 100, "Apple App Store": 50},
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            archive_path = Path(temp_dir) / "review_snapshot_with_live_reviews.csv"
            with (
                patch.object(live_review_store, "LIVE_ARCHIVE_PATH", archive_path),
                patch.object(live_review_store, "PROJECT_ROOT", Path(temp_dir)),
                patch.object(live_review_store, "load_reviews", return_value=baseline),
                patch.object(web_app, "load_reviews", return_value=baseline),
                patch.object(web_app, "_last_fetch_started", None),
                patch.object(web_app, "fetch_weekly_reviews", return_value=batch),
            ):
                fetched = web_app.fetch_weekly_review_batch()
                original_pulse = web_app.pulse()

            self.assertTrue(archive_path.exists())
            self.assertEqual(fetched["archive"]["appended_reviews"], 1)
            self.assertEqual(fetched["analysis"]["dataset_reviews"], 1)
            self.assertEqual(original_pulse["dataset_reviews"], 1)
            self.assertEqual(original_pulse["platform_counts"], {"Google Play": 1})

    def test_fetch_endpoint_surfaces_provider_failure_and_cooldown(self):
        with (
            patch.object(web_app, "_last_fetch_started", None),
            patch.object(
                web_app,
                "fetch_weekly_reviews",
                side_effect=web_app.ReviewFetchError("Apple App Store review fetch failed."),
            ),
        ):
            with self.assertRaises(web_app.HTTPException) as provider_error:
                web_app.fetch_weekly_review_batch()
        self.assertEqual(provider_error.exception.status_code, 502)
        self.assertIn("Apple App Store", provider_error.exception.detail)

        with (
            patch.object(web_app, "_last_fetch_started", 100.0),
            patch.object(web_app, "monotonic", return_value=110.0),
            patch.object(web_app, "fetch_weekly_reviews") as fetch,
        ):
            with self.assertRaises(web_app.HTTPException) as cooldown_error:
                web_app.fetch_weekly_review_batch()
        self.assertEqual(cooldown_error.exception.status_code, 429)
        fetch.assert_not_called()

    def test_fetch_endpoint_analyzes_batch_without_archive_on_vercel(self):
        batch = {
            "reviews": [],
            "fetched_at": "2026-12-02T12:00:00Z",
            "window_start": "2026-11-25T12:00:00Z",
            "window_end": "2026-12-02T12:00:00Z",
            "counts": {"Google Play": 0, "Apple App Store": 0},
            "caps": {"Google Play": 100, "Apple App Store": 50},
        }
        with (
            patch.dict(os.environ, {"VERCEL": "1"}),
            patch.object(web_app, "_last_fetch_started", None),
            patch.object(web_app, "fetch_weekly_reviews", return_value=batch),
            patch.object(web_app, "append_fetched_reviews") as append,
        ):
            result = web_app.fetch_weekly_review_batch()

        self.assertFalse(result["persistence_available"])
        self.assertIsNone(result["archive"])
        self.assertEqual(result["analysis"]["dataset_reviews"], 0)
        append.assert_not_called()

    def test_vercel_archive_status_keeps_fetch_page_available(self):
        with patch.dict(os.environ, {"VERCEL": "1"}):
            result = web_app.live_archive_status()

        self.assertFalse(result["persistence_available"])
        self.assertFalse(result["exists"])
        self.assertEqual(result["archived_live_reviews"], 0)


if __name__ == "__main__":
    unittest.main()
