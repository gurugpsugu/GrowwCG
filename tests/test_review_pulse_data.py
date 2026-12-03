import csv
import tempfile
import unittest
from pathlib import Path

from src.review_intelligence.pulse_data import (
    _fee_mentions,
    build_pulse,
    classify_review,
    classify_tone,
    list_reviews,
    redact_review_text,
    validate_search_term,
)
from src.review_intelligence.prepare_public_snapshot import prepare_public_snapshot


class ReviewPulseDataTests(unittest.TestCase):
    def test_pulse_excludes_short_and_generic_praise_and_counts_actionable_themes(self):
        rows = [
            {
                "platform": "Google Play",
                "rating": "5",
                "review_date": "2026-11-24",
                "review_title": "",
                "review_text": "Good app",
            },
            {
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-11-24",
                "review_title": "",
                "review_text": "Orders fail after stop loss trigger",
            },
            {
                "platform": "Apple App Store",
                "rating": "2",
                "review_date": "2026-11-24",
                "review_title": "",
                "review_text": "Brokerage charges are unclear to users",
            },
        ]

        result = build_pulse(rows)

        self.assertEqual(result["dataset_reviews"], 3)
        self.assertEqual(result["analyzed_reviews"], 2)
        self.assertEqual(result["excluded"], {"too_short": 0, "generic_praise": 1})
        self.assertEqual(result["top_themes"][0]["theme"], "Trading and orders")
        self.assertEqual(result["top_themes"][0]["negative_count"], 1)
        self.assertIn("Trading and orders", {item["theme"] for item in result["top_issues"]})

    def test_search_rejects_personal_identifiers_and_page_size_is_bounded(self):
        for term in (
            "name@example.com",
            "OTP is 123456",
            "account number 12345678",
            "my name is Kavya Narayan",
        ):
            with self.subTest(term=term):
                with self.assertRaisesRegex(ValueError, "personal or account identifiers"):
                    validate_search_term(term)
        with self.assertRaisesRegex(ValueError, "Page size"):
            list_reviews([], page_size=51)

    def test_tone_filter_uses_wording_separately_from_star_rating(self):
        rows = [
            {
                "platform": "Google Play",
                "rating": rating,
                "review_date": "2026-11-24",
                "review_title": "",
                "review_text": "Honestly, customer support solved my issue and I appreciate this.",
            }
            for rating in ("1", "5")
        ] + [{
            "platform": "Apple App Store",
            "rating": "5",
            "review_date": "2026-11-23",
            "review_title": "",
            "review_text": "Yeah right, what a joke this support is.",
        }]

        genuine = list_reviews(rows, tone="genuine")
        genuine_one_star = list_reviews(rows, tone="genuine", rating=1)
        sarcastic = list_reviews(rows, tone="sarcastic")

        self.assertEqual(classify_tone(rows[0]["review_text"]), "genuine")
        self.assertEqual([item["rating"] for item in genuine["items"]], [1, 5])
        self.assertEqual(genuine_one_star["total"], 1)
        self.assertEqual(sarcastic["items"][0]["tone"], "sarcastic")

    def test_supporting_review_popup_quotes_are_not_truncated(self):
        review_text = "Customer support ignored my account question. " + "Please help resolve this issue. " * 12
        result = build_pulse([{
            "platform": "Google Play",
            "rating": "1",
            "review_date": "2026-11-24",
            "review_title": "",
            "review_text": review_text,
        }])

        quote = result["top_issues"][0]["supporting_reviews"][0]["quote"]
        self.assertEqual(quote, review_text.strip())

    def test_platform_segments_use_independent_denominators_and_shared_rules(self):
        rows = [
            {
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-11-24",
                "review_title": "",
                "review_text": "Orders fail after stop loss trigger",
            },
            {
                "platform": "Google Play",
                "rating": "4",
                "review_date": "2026-11-23",
                "review_title": "",
                "review_text": "Simple interface for beginner investors",
            },
            {
                "platform": "Google Play",
                "rating": "5",
                "review_date": "2026-11-23",
                "review_title": "",
                "review_text": "Easy clean interface for new investors",
            },
            {
                "platform": "Apple App Store",
                "rating": "1",
                "review_date": "2026-11-24",
                "review_title": "",
                "review_text": "Customer support cannot solve account login problem",
            },
            {
                "platform": "Apple App Store",
                "rating": "5",
                "review_date": "2026-11-23",
                "review_title": "",
                "review_text": "Easy clean interface for new investors",
            },
        ]

        result = build_pulse(rows)
        android = result["platform_segments"]["Google Play"]
        ios = result["platform_segments"]["Apple App Store"]

        self.assertEqual(android["dataset_reviews"], 3)
        self.assertEqual(ios["dataset_reviews"], 2)
        self.assertEqual(android["low_star_share_pct"], 33.3)
        self.assertEqual(ios["low_star_share_pct"], 50.0)
        self.assertEqual(android["top_issues"][0]["theme"], "Trading and orders")
        self.assertEqual(android["top_issues"][0]["negative_share_of_analyzed_pct"], 33.3)
        self.assertEqual(ios["top_issues"][0]["theme"], "Account and support")
        self.assertEqual(android["label"], "Google Play · Android")
        self.assertEqual(ios["label"], "Apple App Store · iOS")

    def test_platform_comparison_uses_only_the_shared_date_window(self):
        rows = [
            {
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-10-16",
                "review_title": "",
                "review_text": "Android order failed after placing it",
            },
            {
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-11-24",
                "review_title": "",
                "review_text": "Android order failed again after placing it",
            },
            {
                "platform": "Apple App Store",
                "rating": "2",
                "review_date": "2026-09-03",
                "review_title": "",
                "review_text": "Older iOS review about support not responding",
            },
            {
                "platform": "Apple App Store",
                "rating": "2",
                "review_date": "2026-10-16",
                "review_title": "",
                "review_text": "iOS support has not responded to my ticket",
            },
            {
                "platform": "Apple App Store",
                "rating": "2",
                "review_date": "2026-11-24",
                "review_title": "",
                "review_text": "iOS support has not resolved this account issue",
            },
        ]

        result = build_pulse(rows)

        self.assertEqual(result["source_dataset_reviews"], 5)
        self.assertEqual(result["source_platform_counts"], {"Google Play": 2, "Apple App Store": 3})
        self.assertEqual(result["comparison_window"]["from"], "2026-10-16")
        self.assertEqual(result["comparison_window"]["to"], "2026-11-24")
        self.assertEqual(result["comparison_window"]["excluded_reviews"], 1)
        self.assertEqual(result["platform_counts"], {"Google Play": 2, "Apple App Store": 2})
        self.assertEqual(result["dataset_reviews"], 4)

    def test_non_overlapping_dates_do_not_produce_a_comparable_platform_summary(self):
        rows = [
            {
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-10-01",
                "review_title": "",
                "review_text": "Android order failed after placing it",
            },
            {
                "platform": "Apple App Store",
                "rating": "2",
                "review_date": "2026-10-03",
                "review_title": "",
                "review_text": "iOS support has not responded to my ticket",
            },
        ]

        result = build_pulse(rows)

        self.assertEqual(result["comparison_window"]["status"], "no-overlap")
        self.assertEqual(result["dataset_reviews"], 0)
        self.assertFalse(result["cross_platform_divergence"]["available"])

        sparse_rows = [
            {
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-10-01",
                "review_title": "",
                "review_text": "Android order failed after placing it",
            },
            {
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-10-10",
                "review_title": "",
                "review_text": "Android order failed again after placing it",
            },
            {
                "platform": "Apple App Store",
                "rating": "2",
                "review_date": "2026-10-05",
                "review_title": "",
                "review_text": "iOS support has not responded to my ticket",
            },
        ]
        sparse_result = build_pulse(sparse_rows)

        self.assertEqual(sparse_result["comparison_window"]["status"], "no-overlap")
        self.assertEqual(sparse_result["dataset_reviews"], 0)

    def test_theme_evidence_includes_platform_breakdown_and_redacted_quotes(self):
        rows = [
            {
                "platform": "Google Play",
                "rating": "1",
                "review_date": "2026-10-16",
                "review_title": "App crash",
                "review_text": "The app crashes often contact tester@example.com for details",
            },
            {
                "platform": "Apple App Store",
                "rating": "2",
                "review_date": "2026-10-16",
                "review_title": "App crash",
                "review_text": "The app crashes often and stops working",
            },
        ]

        result = build_pulse(rows)
        theme = next(item for item in result["themes"] if item["theme"] == "App reliability")

        self.assertEqual(theme["platform_counts"], {"Google Play": 1, "Apple App Store": 1})
        self.assertEqual(len(theme["supporting_reviews"]), 2)
        self.assertEqual(
            {example["platform"] for example in theme["supporting_reviews"]},
            {"Google Play", "Apple App Store"},
        )
        self.assertTrue(all("tester@example.com" not in example["quote"] for example in theme["supporting_reviews"]))
        self.assertTrue(result["cross_platform_divergence"]["available"])

    def test_targeted_theme_rules_cover_access_devices_and_investing_education(self):
        self.assertEqual(classify_review("I cannot sign up to my account"), "Account and support")
        self.assertEqual(classify_review("Please create an iPad native app"), "Device and notifications")
        self.assertEqual(classify_review("Teach me how to read a candle chart"), "Investing education")
        self.assertEqual(classify_review("Good app for treading"), "Trading and orders")
        self.assertEqual(classify_review("Fake appa lost my money"), "Account and support")
        self.assertEqual(classify_review("Basic good but improvement hona hai aapko"), "Feature requests")
        self.assertEqual(classify_review("Freze app"), "App reliability")
        self.assertEqual(
            classify_review("Fund balance not showing while my wallet is delayed"),
            "Account and support",
        )
        self.assertEqual(classify_review("My mutual fund SIP NAV is not updated"), "Mutual funds")
        self.assertEqual(
            classify_review("Trading app is good, but the user interface and design are confusing"),
            "Ease of use",
        )
        self.assertEqual(_fee_mentions("Coffee is nice, but the app is easy to use"), [])

    def test_review_results_redact_identifiers_and_only_allow_known_store_links(self):
        rows = [{
            "platform": "Google Play",
            "rating": "1",
            "review_date": "2026-11-24",
            "review_title": "",
            "review_text": (
                "My name is Kavya Narayan. Please call 9876543210 or email person@example.com. "
                "My account number is 12345678 and OTP is 123456."
            ),
            "source_url": "https://play.google.com/store/apps/details?id=com.example",
        }]

        result = list_reviews(rows)
        text = result["items"][0]["text"]

        self.assertNotIn("Kavya Narayan", text)
        self.assertNotIn("9876543210", text)
        self.assertNotIn("person@example.com", text)
        self.assertNotIn("12345678", text)
        self.assertNotIn("123456", text)
        self.assertIn("My name is [redacted]", text)
        self.assertEqual(result["items"][0]["source_url"], rows[0]["source_url"])

    def test_redact_review_text_handles_name_introductions_and_labeled_secrets(self):
        redacted = redact_review_text(
            "My name is Asha Rao. Account no. 12345678. Verification code: 123456."
        )

        self.assertEqual(
            redacted,
            "My name is [redacted]. Account no. [redacted]. Verification code: [redacted].",
        )

    def test_untrusted_review_urls_are_not_returned_as_links(self):
        rows = [{
            "platform": "Google Play",
            "rating": "4",
            "review_date": "2026-11-24",
            "review_title": "",
            "review_text": "A useful review about easy account management",
            "source_url": "javascript:alert(1)",
        }]

        self.assertIsNone(list_reviews(rows)["items"][0]["source_url"])

    def test_public_snapshot_keeps_only_minimized_redacted_fields(self):
        source_fields = [
            "review_id",
            "platform",
            "rating",
            "review_date",
            "review_title",
            "review_text",
            "developer_reply",
            "source_url",
        ]
        with tempfile.TemporaryDirectory() as temp_dir:
            source_path = Path(temp_dir) / "raw.csv"
            output_path = Path(temp_dir) / "public.csv"
            with source_path.open("w", encoding="utf-8", newline="") as source_file:
                writer = csv.DictWriter(source_file, fieldnames=source_fields)
                writer.writeheader()
                writer.writerow({
                    "review_id": "private-review-id",
                    "platform": "Google Play",
                    "rating": "1",
                    "review_date": "2026-11-24",
                    "review_title": "Contact me",
                    "review_text": "My number is 9876543210 and email is test@example.com",
                    "developer_reply": "Private response",
                    "source_url": "https://play.google.com/store/apps/details?id=com.example",
                })

            self.assertEqual(prepare_public_snapshot(source_path, output_path), 1)

            with output_path.open(encoding="utf-8-sig", newline="") as snapshot_file:
                reader = csv.DictReader(snapshot_file)
                rows = list(reader)
                self.assertEqual(
                    reader.fieldnames,
                    ["platform", "rating", "review_date", "review_title", "review_text", "source_url"],
                )
            self.assertNotIn("9876543210", rows[0]["review_text"])
            self.assertNotIn("test@example.com", rows[0]["review_text"])
            self.assertNotIn("private-review-id", output_path.read_text(encoding="utf-8-sig"))
            self.assertNotIn("Private response", output_path.read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
