import unittest
from pathlib import Path
from unittest.mock import patch

import app
from utils.constants import Index


class TestApp(unittest.TestCase):
    @patch("app.run_fetch_fundamental_data")
    @patch("app.run_fetch_nifty_data")
    def test_run_raw_pipeline_runs_jobs_in_order(
        self, mock_nifty_data, mock_fundamental
    ) -> None:
        call_order: list[str] = []

        def record_nifty_data(**kwargs):
            call_order.append("nifty_data")
            return Path("c.csv")

        def record_fundamental(**kwargs):
            call_order.append("fundamental")
            return Path("f.csv")

        mock_nifty_data.side_effect = record_nifty_data
        mock_fundamental.side_effect = record_fundamental

        result = app.run_raw_pipeline(
            date="2026-11-28", index_name=Index.NIFTY_50, base_dir="tmp"
        )

        self.assertEqual(call_order, ["nifty_data", "fundamental"])
        self.assertEqual(result, (Path("c.csv"), Path("f.csv")))
        mock_nifty_data.assert_called_once_with(
            index_name=Index.NIFTY_50,
            date="2026-11-28",
            base_dir="tmp",
        )
        mock_fundamental.assert_called_once_with(
            date="2026-11-28",
            index_name=Index.NIFTY_50,
            base_dir="tmp",
        )


if __name__ == "__main__":
    unittest.main()
