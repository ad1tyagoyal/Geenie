import argparse
import datetime as dt
from pathlib import Path

from data_pipeline.jobs.raw.fetch_nifty_data import (
    main as run_fetch_nifty_data,
)
from data_pipeline.jobs.raw.fetch_nifty_fundamental_data import (
    main as run_fetch_fundamental_data,
)
from utils.constants import Index
from utils.helpers import DEFAULT_DATA_DIR

# Custom run parameters (YYYY-MM-DD trading date)
DATE = "2026-11-28"
INDEX = Index.NIFTY_50


def run_raw_pipeline(
    date: str | dt.date | dt.datetime = DATE,
    index_name: str | Index = INDEX,
    *,
    base_dir: str | Path = DEFAULT_DATA_DIR,
) -> tuple[Path, Path]:
    """Run raw constituents and fundamental ingestion jobs in order."""
    constituents_path = run_fetch_nifty_data(
        index_name=index_name,
        date=date,
        base_dir=base_dir,
    )
    fundamental_path = run_fetch_fundamental_data(
        date=date,
        index_name=index_name,
        base_dir=base_dir,
    )
    return constituents_path, fundamental_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run raw NSE ingestion jobs in order.")
    parser.add_argument(
        "--date",
        default=DATE,
        help=f"Target date in YYYY-MM-DD format (default: {DATE}).",
    )
    parser.add_argument(
        "--index",
        default=INDEX.value,
        help=f"NSE index name (default: {INDEX.value!r}).",
    )
    parser.add_argument(
        "--base-dir",
        default=str(DEFAULT_DATA_DIR),
        help="Base raw data directory (default: data/raw).",
    )
    args = parser.parse_args()

    constituents_csv, fundamental_csv = run_raw_pipeline(
        date=args.date,
        index_name=args.index,
        base_dir=args.base_dir,
    )
    print(f"Wrote constituents CSV to {constituents_csv}")
    print(f"Wrote fundamental CSV to {fundamental_csv}")
