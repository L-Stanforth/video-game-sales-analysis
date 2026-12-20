"""Orchestrates extract -> transform -> quality -> load -> report."""

import logging

from vgsales import extract, load, quality, report, transform

logger = logging.getLogger(__name__)


def run() -> None:
    """Run the full pipeline end to end. Raises on bad data rather than carrying on."""
    bronze = extract.load_raw()
    silver = transform.clean(bronze)
    quality.validate(silver)
    load.build_warehouse(bronze, silver)
    report.generate_report()
    logger.info("Pipeline finished")
