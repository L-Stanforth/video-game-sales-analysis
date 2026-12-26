"""Orchestrates extract -> bronze -> transform -> quality -> silver and gold -> report."""

import logging
from pathlib import Path

from vgsales import extract, load, quality, report, transform
from vgsales.config import WAREHOUSE

logger = logging.getLogger(__name__)


def run(db_path: Path = WAREHOUSE) -> None:
    """Run the full pipeline end to end. Raises on bad data rather than carrying on."""
    bronze = extract.load_raw()
    load.load_bronze(bronze, db_path)
    silver = transform.clean(bronze)
    quality.validate(silver)
    load.build_warehouse(silver, db_path)
    report.generate_report(db_path)
    logger.info("Pipeline finished")
