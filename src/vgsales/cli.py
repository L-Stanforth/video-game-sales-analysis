"""Command-line interface: `vgsales run`."""

import argparse
import logging
import sys
from collections.abc import Sequence

from vgsales import pipeline
from vgsales.extract import DataLoadError
from vgsales.quality import DataQualityError


def main(argv: Sequence[str] | None = None) -> int:
    """Parse arguments and run the chosen subcommand. Returns a process exit code."""
    parser = argparse.ArgumentParser(prog="vgsales", description="Video game sales pipeline")
    parser.add_argument(
        "--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"]
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("run", help="Build the warehouse and write reports")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=args.log_level, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    try:
        if args.command == "run":
            pipeline.run()
    except (DataLoadError, DataQualityError) as exc:
        logging.getLogger(__name__).error("%s: %s", type(exc).__name__, exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
