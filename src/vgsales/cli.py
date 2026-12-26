"""Command-line interface: `vgsales download | run | publish`."""

import argparse
import logging
import sys
from collections.abc import Sequence

from vgsales import pipeline
from vgsales.download import download_raw, verify_raw
from vgsales.extract import DataLoadError
from vgsales.publish import PublishError, publish
from vgsales.quality import DataQualityError


def main(argv: Sequence[str] | None = None) -> int:
    """Parse arguments and run the chosen subcommand. Returns a process exit code."""
    parser = argparse.ArgumentParser(prog="vgsales", description="Video game sales pipeline")
    parser.add_argument(
        "--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"]
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    download = subparsers.add_parser("download", help="Download and verify the Kaggle CSV")
    download.add_argument("--force", action="store_true", help="Replace an existing CSV")
    subparsers.add_parser("run", help="Build the warehouse and write reports")
    subparsers.add_parser("publish", help="Copy the gold layer to SQL Server or Azure SQL")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=args.log_level, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    try:
        if args.command == "download":
            download_raw(force=args.force)
        elif args.command == "run":
            verify_raw()
            pipeline.run()
        elif args.command == "publish":
            publish()
    except (DataLoadError, DataQualityError, PublishError) as exc:
        logging.getLogger(__name__).error("%s: %s", type(exc).__name__, exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
