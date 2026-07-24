import json
import tempfile
import unittest
from pathlib import Path

from meta_ads_validator.cli import main


ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_valid_example_returns_zero(self):
        code = main([str(ROOT / "examples" / "valid_plan.csv")])
        self.assertEqual(code, 0)

    def test_invalid_example_returns_one_and_writes_json(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            code = main(
                [
                    str(ROOT / "examples" / "invalid_plan.csv"),
                    "--format",
                    "json",
                    "--output",
                    str(output),
                ]
            )
            payload = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(code, 1)
        self.assertGreater(payload["errors"], 0)

    def test_missing_file_returns_two(self):
        self.assertEqual(main(["does-not-exist.csv"]), 2)


if __name__ == "__main__":
    unittest.main()

