import argparse
import datetime as dt
import sys
from pathlib import Path

if __package__ in (None, ""):
    _repo_root = Path(__file__).resolve().parents[3]
    if str(_repo_root) not in sys.path:
        sys.path.insert(0, str(_repo_root))

from data_pipeline.jobs.raw.fetch_nifty_data import main as run_fetch_nifty_data
from data_pipeline.jobs.raw.fetch_nifty_fundamental_data import (
    main as run_fetch_fundamental_data,
)
from utils.constants import Index
from utils.helpers import DEFAULT_DATA_DIR, IST, parse_date


def run_raw_pipeline(
    date: str | dt.date | dt.datetime | None = None,
    index_name: str | Index = Index.NIFTY_50,
    *,
    base_dir: str | Path = DEFAULT_DATA_DIR,
    max_workers: int = 8,
) -> tuple[Path, Path]:
    """Run raw index constituents and fundamental ingestion jobs in sequence.

    Args:
        date: Snapshot date (YYYY-MM-DD, ``date``, or ``datetime``). Defaults to
            today's date in IST.
        index_name: NSE index name or ``Index`` enum member.
        base_dir: Base directory for raw CSV outputs (default: ``data/raw``).
        max_workers: Thread pool size for Yahoo Finance fundamental requests.

    Returns:
        Tuple of ``(constituents_csv_path, fundamental_csv_path)``.
    """
    if max_workers < 1:
        raise ValueError(f"max_workers must be >= 1, got {max_workers}")

    target_date = parse_date(date) if date is not None else dt.datetime.now(IST).date()

    constituents_path = run_fetch_nifty_data(
        index_name=index_name,
        date=target_date,
        base_dir=base_dir,
    )
    fundamental_path = run_fetch_fundamental_data(
        date=target_date,
        index_name=index_name,
        base_dir=base_dir,
        max_workers=max_workers,
    )
    return constituents_path, fundamental_path


def _build_parser() -> argparse.ArgumentParser:
    default_date = dt.datetime.now(IST).date().isoformat()
    parser = argparse.ArgumentParser(
        description="Run raw NSE constituents and fundamental ingestion jobs."
    )
    parser.add_argument(
        "--date",
        default=default_date,
        help=f"Target date in YYYY-MM-DD format (default: today IST, {default_date}).",
    )
    parser.add_argument(
        "--index",
        default=Index.NIFTY_50.value,
        help=f"NSE index name (default: {Index.NIFTY_50.value!r}).",
    )
    parser.add_argument(
        "--base-dir",
        default=str(DEFAULT_DATA_DIR),
        help="Base raw data directory (default: data/raw).",
    )
    parser.add_argument(
        "--max-workers",
        type=int,
        default=8,
        help="Concurrent workers for fundamental data fetching (default: 8).",
    )
    return parser


def main(argv: list[str] | None = None) -> tuple[Path, Path]:
    """Parse CLI arguments, run the raw pipeline, and print written CSV paths."""
    args = _build_parser().parse_args(argv)
    constituents_csv, fundamental_csv = run_raw_pipeline(
        date=args.date,
        index_name=args.index,
        base_dir=args.base_dir,
        max_workers=args.max_workers,
    )
    print(f"Wrote constituents CSV to {constituents_csv}")
    print(f"Wrote fundamental CSV to {fundamental_csv}")
    return constituents_csv, fundamental_csv


if __name__ == "__main__":
    main()
