#!/usr/bin/env python3
"""
Log pipeline run results for monitoring and analytics.
"""

import argparse
import json
import os
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(description="Log pipeline result")
    parser.add_argument("--status", required=True, help="Pipeline status")
    parser.add_argument("--date", required=True, help="Run date")
    parser.add_argument("--video-url", help="Published video URL")
    parser.add_argument("--error", help="Error message if failed")
    args = parser.parse_args()

    log_entry = {
        "date": args.date,
        "status": args.status,
        "video_url": args.video_url,
        "error": args.error,
        "timestamp": datetime.utcnow().isoformat(),
    }

    log_dir = "data/pipeline_logs"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, f"run_{args.date}.json")

    with open(log_file, "w") as f:
        json.dump(log_entry, f, indent=2)

    print(f"✅ Pipeline log saved to {log_file}")
    print(f"   Status: {args.status}")
    if args.error:
        print(f"   Error: {args.error}")


if __name__ == "__main__":
    main()
