import json
import unittest
from pathlib import Path

from src.pipeline import load_orders, run_pipeline


class PipelineTests(unittest.TestCase):
    def test_load_orders_splits_accepted_and_rejected_rows(self) -> None:
        accepted, rejected = load_orders(Path("data/orders.csv"))
        self.assertEqual(len(accepted), 8)
        self.assertEqual(len(rejected), 2)

    def test_run_pipeline_writes_summary_file(self) -> None:
        output_path = Path("out/test-summary.json")
        summary = run_pipeline(Path("data/orders.csv"), output_path)
        on_disk = json.loads(output_path.read_text(encoding="utf-8"))
        self.assertEqual(summary["record_count"], 8)
        self.assertEqual(summary["top_product_by_units"], "Desk Lamp")
        self.assertEqual(summary["total_revenue"], on_disk["total_revenue"])
        self.assertEqual(summary["strongest_day"], "2026-03-03")
        self.assertIn("West", summary["region_product_revenue"])


if __name__ == "__main__":
    unittest.main()
