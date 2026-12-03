import unittest
from datetime import datetime, timezone

from src.review_intelligence.weekly_review_fetch import (
    fetch_weekly_reviews,
    normalize_apple_reviews,
    normalize_google_reviews,
)


class WeeklyReviewFetchTests(unittest.TestCase):
    def setUp(self):
        self.end = datetime(2026, 12, 2, 12, tzinfo=timezone.utc)
        self.start = datetime(2026, 11, 25, 12, tzinfo=timezone.utc)

    def test_google_normalizer_filters_window_and_discards_reviewer_fields(self):
        rows = normalize_google_reviews(
            [
                {
                    "at": datetime(2026, 12, 1, 10),
                    "score": 1,
                    "title": "Call 9876543210",
                    "content": "Please email help@example.com about the account issue",
                    "userName": "reviewer name",
                    "reviewId": "private-review-id",
                },
                {
                    "at": datetime(2026, 11, 24, 10, tzinfo=timezone.utc),
                    "score": 5,
                    "content": "Outside the selected week",
                },
            ],
            self.start,
            self.end,
        )

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["platform"], "Google Play")
        self.assertNotIn("9876543210", rows[0]["review_title"])
        self.assertNotIn("help@example.com", rows[0]["review_text"])
        self.assertNotIn("reviewer name", str(rows[0]))
        self.assertNotIn("private-review-id", str(rows[0]))

    def test_apple_normalizer_filters_window_and_discards_author_identity(self):
        rows = normalize_apple_reviews(
            {
                "feed": {
                    "entry": [
                        {
                            "author": {"name": {"label": "reviewer name"}},
                            "id": {"label": "private-review-id"},
                            "updated": {"label": "2026-12-01T10:00:00-07:00"},
                            "im:rating": {"label": "2"},
                            "title": {"label": "Account issue"},
                            "content": {
                                "label": (
                                    "My name is Asha Rao. Please call 9876543210 for support. "
                                    "Account number 12345678, OTP 123456."
                                ),
                            },
                        },
                        {
                            "updated": {"label": "2026-11-24T10:00:00Z"},
                            "im:rating": {"label": "5"},
                            "title": {"label": "Old review"},
                            "content": {"label": "Outside the selected week"},
                        },
                    ],
                },
            },
            self.start,
            self.end,
        )

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["platform"], "Apple App Store")
        self.assertNotIn("9876543210", rows[0]["review_text"])
        self.assertNotIn("Asha Rao", rows[0]["review_text"])
        self.assertNotIn("12345678", rows[0]["review_text"])
        self.assertNotIn("123456", rows[0]["review_text"])
        self.assertNotIn("reviewer name", str(rows[0]))
        self.assertNotIn("private-review-id", str(rows[0]))

    def test_weekly_fetch_returns_capped_counts_and_utc_window(self):
        google_rows = [{
            "platform": "Google Play",
            "rating": "5",
            "review_date": "2026-12-02T11:00:00Z",
            "review_title": "",
            "review_text": "The account screen is easy to use",
            "source_url": "https://play.google.com/store/apps/details?id=com.nextbillion.groww",
        }]
        apple_rows = [{
            "platform": "Apple App Store",
            "rating": "2",
            "review_date": "2026-12-02T10:00:00Z",
            "review_title": "",
            "review_text": "Customer support did not answer my account question",
            "source_url": "https://apps.apple.com/in/app/groww-stocks-mutual-fund-ipo/id1404871703",
        }]

        from unittest.mock import patch

        with (
            patch(
                "src.review_intelligence.weekly_review_fetch._fetch_google_reviews",
                return_value=google_rows,
            ) as google_fetch,
            patch(
                "src.review_intelligence.weekly_review_fetch._fetch_apple_reviews",
                return_value=apple_rows,
            ) as apple_fetch,
        ):
            result = fetch_weekly_reviews(self.end)

        self.assertEqual(result["counts"], {"Google Play": 1, "Apple App Store": 1})
        self.assertEqual(result["caps"], {"Google Play": 100, "Apple App Store": 50})
        self.assertEqual(result["window_start"], "2026-11-25T12:00:00Z")
        self.assertEqual(result["window_end"], "2026-12-02T12:00:00Z")
        self.assertEqual(
            [row["platform"] for row in result["reviews"]],
            ["Google Play", "Apple App Store"],
        )
        google_fetch.assert_called_once()
        apple_fetch.assert_called_once()


if __name__ == "__main__":
    unittest.main()
