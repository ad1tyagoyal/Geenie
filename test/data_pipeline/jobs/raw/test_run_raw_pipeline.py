import datetime as dt
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from data_pipeline.jobs.raw.run_raw_pipeline import main, run_raw_pipeline
from utils.constants import Index
from utils.helpers import IST


class TestRunRawPipeline(unittest.TestCase):
    @patch("data_pipeline.jobs.raw.run_raw_pipeline.run_fetch_fundamental_data")
    @patch("data_pipeline.jobs.raw.run_raw_pipeline.run_fetch_nifty_data")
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

        result = run_raw_pipeline(
            date="2026-12-05",
            index_name=Index.NIFTY_50,
            base_dir="tmp",
            max_workers=4,
        )

        self.assertEqual(call_order, ["nifty_data", "fundamental"])
        self.assertEqual(result, (Path("c.csv"), Path("f.csv")))
        mock_nifty_data.assert_called_once_with(
            index_name=Index.NIFTY_50,
            date=dt.date(2026, 12, 5),
            base_dir="tmp",
        )
        mock_fundamental.assert_called_once_with(
            date=dt.date(2026, 12, 5),
            index_name=Index.NIFTY_50,
            base_dir="tmp",
            max_workers=4,
        )

    @patch("data_pipeline.jobs.raw.run_raw_pipeline.run_fetch_fundamental_data")
    @patch("data_pipeline.jobs.raw.run_raw_pipeline.run_fetch_nifty_data")
    def test_run_raw_pipeline_defaults_to_today_ist(
        self, mock_nifty_data, mock_fundamental
    ) -> None:
        mock_nifty_data.return_value = Path("c.csv")
        mock_fundamental.return_value = Path("f.csv")

        expected_today = dt.datetime.now(IST).date()
        run_raw_pipeline()

        mock_nifty_data.assert_called_once_with(
            index_name=Index.NIFTY_50,
            date=expected_today,
            base_dir=mock_nifty_data.call_args.kwargs["base_dir"],
        )
        self.assertEqual(
            mock_fundamental.call_args.kwargs["date"],
            expected_today,
        )

    def test_invalid_max_workers_raises(self) -> None:
        with self.assertRaises(ValueError):
            run_raw_pipeline(date="2026-12-05", max_workers=0)

    @patch("data_pipeline.jobs.raw.run_raw_pipeline.run_raw_pipeline")
    def test_main_parses_cli_args_and_prints_paths(self, mock_run) -> None:
        mock_run.return_value = (Path("out_c.csv"), Path("out_f.csv"))
        buf = io.StringIO()

        with redirect_stdout(buf):
            result = main(
                [
                    "--date",
                    "2026-12-05",
                    "--index",
                    "NIFTY 100",
                    "--base-dir",
                    "custom_raw",
                    "--max-workers",
                    "4",
                ]
            )

        self.assertEqual(result, (Path("out_c.csv"), Path("out_f.csv")))
        mock_run.assert_called_once_with(
            date="2026-12-05",
            index_name="NIFTY 100",
            base_dir="custom_raw",
            max_workers=4,
        )
        output = buf.getvalue()
        self.assertIn("Wrote constituents CSV to out_c.csv", output)
        self.assertIn("Wrote fundamental CSV to out_f.csv", output)


if __name__ == "__main__":
    unittest.main()
