import argparse
import datetime as dt
from pathlib import Path

from data_pipeline.jobs.raw.fetch_nifty_constituents import (
    main as run_fetch_constituents,
)
from data_pipeline.jobs.raw.fundamental.fetch_nifty_constituents_fundamental_data import (
    main as run_fetch_fundamental_data,
)
from data_pipeline.jobs.raw.pricing.fetch_nifty_constituents_pricing_data import (
    main as run_fetch_pricing_data,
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
) -> tuple[Path, Path, Path]:
    """Run all three raw ingestion jobs in order for a given date and index."""
    constituents_path = run_fetch_constituents(
        index_name=index_name,
        date=date,
        base_dir=base_dir,
    )
    pricing_path = run_fetch_pricing_data(
        date=date,
        index_name=index_name,
        base_dir=base_dir,
    )
    fundamental_path = run_fetch_fundamental_data(
        date=date,
        index_name=index_name,
        base_dir=base_dir,
    )
    return constituents_path, pricing_path, fundamental_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run all raw NSE ingestion jobs in order.")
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

    constituents_csv, pricing_csv, fundamental_csv = run_raw_pipeline(
        date=args.date,
        index_name=args.index,
        base_dir=args.base_dir,
    )
    print(f"Wrote constituents CSV to {constituents_csv}")
    print(f"Wrote pricing CSV to {pricing_csv}")
    print(f"Wrote fundamental CSV to {fundamental_csv}")
