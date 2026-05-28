#!/usr/bin/env python3
"""
Check Colab pipeline status.
Reads result file from Google Drive to determine if pipeline completed.
"""

import glob
import json
import logging
import os

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
log = logging.getLogger("check_status")

RESULTS_DIR = "/tmp/pipeline_results"


def check_status():
    """Check if the pipeline has completed by looking for result files."""
    result_files = glob.glob(os.path.join(RESULTS_DIR, "*.json"))
    if not result_files:
        log.info("No results found yet. Pipeline still running.")
        return "running"

    latest = max(result_files, key=os.path.getmtime)
    try:
        with open(latest) as f:
            result = json.load(f)
        status = result.get("status", "unknown")
        log.info(f"Pipeline status: {status}")
        return status
    except (json.JSONDecodeError, KeyError) as e:
        log.error(f"Error reading result file: {e}")
        return "failed"


def main():
    status = check_status()
    print(status)


if __name__ == "__main__":
    main()
