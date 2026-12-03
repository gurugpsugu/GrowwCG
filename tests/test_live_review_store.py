import csv
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.review_intelligence import live_review_store


class LiveReviewStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.archive_path = Path(self.temp_dir.name) / "review_snapshot_with_live_reviews.csv"
        self.baseline = [{
            "platform": "Google Play",
            "rating": "5",
            "review_date": "2026-11-24",
            "review_title": "",
            "review_text": "The original snapshot review",
            "source_url": "https://play.google.com/store/apps/details?id=com.nextbillion.groww",
        }]

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_append_seeds_cumulative_csv_and_redacts_live_rows(self):
        batch = {
            "fetched_at": "2026-12-02T12:00:00Z",
            "reviews": [{
                "platform": "Apple App Store",
                "rating": "1",
                "review_date": "2026-12-01",
                "review_title": "My name is Asha Rao.",
                "review_text": "OTP is 123456 and account number 12345678",
                "source_url": "https://apps.apple.com/in/app/groww-stocks-mutual-fund-ipo/id1404871703",
            }],
        }
        with (
            patch.object(live_review_store, "LIVE_ARCHIVE_PATH", self.archive_path),
            patch.object(live_review_store, "PROJECT_ROOT", Path(self.temp_dir.name)),
            patch.object(live_review_store, "load_reviews", return_value=self.baseline),
        ):
            result = live_review_store.append_fetched_reviews(batch)
            with self.archive_path.open(encoding="utf-8", newline="") as archive_file:
                rows = list(csv.DictReader(archive_file))
            latest = live_review_store.get_latest_batch(result["batch_id"])
            status = live_review_store.get_archive_status()

        self.assertEqual(result["appended_reviews"], 1)
        self.assertEqual(result["original_reviews"], 1)
        self.assertEqual(result["archived_live_reviews"], 1)
        self.assertEqual(result["total_reviews"], 2)
        self.assertEqual(rows[0]["record_source"], "original_snapshot")
        self.assertEqual(rows[1]["record_source"], "live_fetch")
        self.assertNotIn("Asha Rao", rows[1]["review_title"])
        self.assertNotIn("123456", rows[1]["review_text"])
        self.assertEqual(latest["fetched_at"], batch["fetched_at"])
        self.assertEqual(latest["reviews"][0]["review_text"], "OTP is [redacted] and account number [redacted]")
        self.assertTrue(status["exists"])
        self.assertEqual(status["archived_live_reviews"], 1)
        self.assertEqual(status["latest_batch_id"], result["batch_id"])

    def test_each_successful_pull_is_kept_as_a_separate_batch(self):
        batch = {
            "fetched_at": "2026-12-02T12:00:00Z",
            "reviews": [self.baseline[0]],
        }
        with (
            patch.object(live_review_store, "LIVE_ARCHIVE_PATH", self.archive_path),
            patch.object(live_review_store, "PROJECT_ROOT", Path(self.temp_dir.name)),
            patch.object(live_review_store, "load_reviews", return_value=self.baseline),
        ):
            first = live_review_store.append_fetched_reviews(batch)
            second = live_review_store.append_fetched_reviews(batch)
            latest = live_review_store.get_latest_batch(second["batch_id"])

        self.assertNotEqual(first["batch_id"], second["batch_id"])
        self.assertEqual(second["archived_live_reviews"], 2)
        self.assertEqual(len(latest["reviews"]), 1)

    def test_vercel_runtime_rejects_local_file_appends(self):
        with (
            patch.dict(os.environ, {"VERCEL": "1"}),
            patch.object(live_review_store, "LIVE_ARCHIVE_PATH", self.archive_path),
            patch.object(live_review_store, "load_reviews") as load_reviews,
        ):
            with self.assertRaisesRegex(live_review_store.LiveReviewStoreError, "local-only"):
                live_review_store.append_fetched_reviews({
                    "fetched_at": "2026-12-02T12:00:00Z",
                    "reviews": [],
                })

        self.assertFalse(self.archive_path.exists())
        load_reviews.assert_not_called()


if __name__ == "__main__":
    unittest.main()
