import unittest

from meta_ads_validator.config import load_rules
from meta_ads_validator.validator import validate


def valid_row(**overrides):
    row = {
        "campaign_name": "DEMO_US_PURCHASE_20260725_C01",
        "adset_name": "DEMO_US_PURCHASE_B50D_20260725_AS01",
        "ad_name": "DEMO_US_PURCHASE_20260725_CRVID001_AD01",
        "country": "US",
        "daily_budget": "50",
        "start_date": "2026-07-25",
        "objective": "SALES",
        "creative_id": "VID001",
    }
    row.update(overrides)
    return row


class ValidatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = load_rules()

    def test_valid_row_passes(self):
        result = validate([valid_row()], self.rules)
        self.assertTrue(result.passed)
        self.assertEqual(result.issues, ())

    def test_chinese_headers_are_supported(self):
        row = {
            "广告系列名称": "DEMO_US_PURCHASE_20260725_C01",
            "广告组名称": "DEMO_US_PURCHASE_B50D_20260725_AS01",
            "广告名称": "DEMO_US_PURCHASE_20260725_CRVID001_AD01",
            "国家/地区": "US",
            "日预算USD": "50",
            "排期开始": "20260725",
            "投放目标": "SALES",
            "素材ID": "VID001",
        }
        self.assertTrue(validate([row], self.rules).passed)

    def test_missing_required_value_fails(self):
        result = validate([valid_row(creative_id="")], self.rules)
        self.assertIn("required", {issue.code for issue in result.issues})

    def test_cross_level_country_mismatch_fails(self):
        result = validate(
            [valid_row(adset_name="DEMO_CA_PURCHASE_B50D_20260725_AS01")],
            self.rules,
        )
        self.assertIn("country_mismatch", {issue.code for issue in result.issues})

    def test_budget_range_is_enforced(self):
        result = validate([valid_row(daily_budget="0")], self.rules)
        self.assertIn("budget_range", {issue.code for issue in result.issues})

    def test_invalid_budget_is_reported(self):
        result = validate([valid_row(daily_budget="abc")], self.rules)
        self.assertIn("invalid_budget", {issue.code for issue in result.issues})

    def test_start_date_must_match_campaign(self):
        result = validate([valid_row(start_date="2026-07-26")], self.rules)
        self.assertIn("date_mismatch", {issue.code for issue in result.issues})

    def test_duplicate_ad_is_error(self):
        result = validate([valid_row(), valid_row()], self.rules)
        self.assertIn("duplicate_ad", {issue.code for issue in result.issues})
        self.assertFalse(result.passed)

    def test_duplicate_creative_is_warning(self):
        second = valid_row(
            adset_name="DEMO_US_PURCHASE_B50D_20260725_AS02",
            ad_name="DEMO_US_PURCHASE_20260725_CRVID002_AD02",
        )
        result = validate([valid_row(), second], self.rules)
        duplicate = [issue for issue in result.issues if issue.code == "duplicate_creative"]
        self.assertEqual(duplicate[0].severity, "warning")

    def test_unknown_objective_is_warning_only(self):
        result = validate([valid_row(objective="CUSTOM")], self.rules)
        self.assertTrue(result.passed)
        self.assertEqual(result.warnings, 1)


if __name__ == "__main__":
    unittest.main()

