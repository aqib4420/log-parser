#!/usr/bin/env python3
"""
log_parser.py
-------------
A small command-line tool for THE ARZENS Beginner Track (Assignment 2, Task 2).

What it does:
    Reads a plain-text security log file (one event per line, in the format
    timestamp,source_ip,event_type,status), extracts the four fields,
    normalizes the timestamp to ISO 8601, and writes the results to a CSV
    file. Malformed lines are skipped (never crash) and counted.

Usage:
    python log_parser.py sample_logs.txt
    python log_parser.py sample_logs.txt -o output_parsed.csv
    python log_parser.py sample_logs.txt --dry-run

Author: <YOUR NAME HERE>
"""

import argparse
import csv
import os
import sys
from datetime import datetime, timezone

# The expected columns in the log file, in order.
FIELDNAMES = ["timestamp", "source_ip", "event_type", "status"]

# Timestamp formats we know how to read. We try each one in order until
# one of them successfully parses the string.
KNOWN_TIMESTAMP_FORMATS = [
    "%Y-%m-%dT%H:%M:%SZ",   # 2026-07-15T10:23:45Z  (already ISO 8601, Zulu time)
    "%Y-%m-%d %H:%M:%S",    # 2026-07-15 10:23:45
    "%Y-%m-%dT%H:%M:%S",    # 2026-07-15T10:23:45  (no trailing Z)
    "%m/%d/%Y %H:%M:%S",    # 07/15/2026 10:23:45
]


def normalize_timestamp(raw_timestamp):
    """
    Try to parse raw_timestamp using each known format.
    Returns an ISO 8601 string on success, or None if every format fails.
    """
    raw_timestamp = raw_timestamp.strip()
    for fmt in KNOWN_TIMESTAMP_FORMATS:
        try:
            if fmt.endswith("Z"):
                # Strip the trailing Z, parse as UTC, then re-add it via isoformat.
                dt = datetime.strptime(raw_timestamp, fmt)
                dt = dt.replace(tzinfo=timezone.utc)
            else:
                dt = datetime.strptime(raw_timestamp, fmt)
            return dt.isoformat().replace("+00:00", "Z")
        except ValueError:
            continue
    return None


def parse_line(line):
    """
    Parse a single raw log line into a record dict.

    Returns a tuple: (record_or_None, skip_reason_or_None)
    skip_reason is one of: None, "missing_fields", "malformed_timestamp"
    """
    line = line.strip()
    if not line:
        return None, "empty_line"

    parts = [p.strip() for p in line.split(",")]

    if len(parts) != len(FIELDNAMES):
        return None, "missing_fields"

    raw_timestamp, source_ip, event_type, status = parts

    iso_timestamp = normalize_timestamp(raw_timestamp)
    if iso_timestamp is None:
        return None, "malformed_timestamp"

    record = {
        "timestamp": iso_timestamp,
        "source_ip": source_ip,
        "event_type": event_type,
        "status": status,
    }
    return record, None


def parse_log_file(input_path):
    """
    Read input_path line by line and parse each one.

    Returns a dict with:
        records:        list of successfully parsed record dicts
        total_lines:    total non-blank lines processed
        skipped_count:  number of lines skipped
        skip_reasons:   dict counting each skip reason
    """
    records = []
    total_lines = 0
    skipped_count = 0
    skip_reasons = {"missing_fields": 0, "malformed_timestamp": 0}

    with open(input_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            if raw_line.strip() == "":
                # Blank lines don't count as processed log lines.
                continue

            total_lines += 1
            record, reason = parse_line(raw_line)

            if record is not None:
                records.append(record)
            else:
                skipped_count += 1
                if reason in skip_reasons:
                    skip_reasons[reason] += 1

    return {
        "records": records,
        "total_lines": total_lines,
        "skipped_count": skipped_count,
        "skip_reasons": skip_reasons,
    }


def write_csv(records, output_path):
    """
    Write records (list of dicts) to output_path as CSV with headers.
    Lets FileNotFoundError / PermissionError / OSError propagate so the
    caller can print a clean error message instead of a raw traceback.
    """
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        for record in records:
            writer.writerow(record)


def build_arg_parser():
    parser = argparse.ArgumentParser(
        description="Parse a plain-text security log file and export the results to CSV."
    )
    parser.add_argument(
        "input_file",
        help="Path to the log file to parse (one event per line).",
    )
    parser.add_argument(
        "-o", "--output",
        default="output_parsed.csv",
        help="Path to the CSV file to write (default: output_parsed.csv).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would happen without writing any output file.",
    )
    return parser


def main():
    args = build_arg_parser().parse_args()

    # --- Safety feature: validate the input file exists before processing ---
    if not os.path.isfile(args.input_file):
        print(f"Error: input file not found: {args.input_file}")
        sys.exit(1)

    try:
        result = parse_log_file(args.input_file)
    except PermissionError:
        print(f"Error: permission denied reading '{args.input_file}'.")
        sys.exit(1)
    except OSError as e:
        print(f"Error: could not read '{args.input_file}': {e}")
        sys.exit(1)

    records = result["records"]
    total_lines = result["total_lines"]
    skipped_count = result["skipped_count"]

    if args.dry_run:
        print("DRY RUN — no files were written.")
        print(f"Would process: {total_lines} line(s)")
        print(f"Would extract: {len(records)} record(s)")
        print(f"Would skip:    {skipped_count} line(s)")
        print(f"Would write to: {args.output}")
        return

    # --- Safety feature: handle permission / path errors gracefully ---
    try:
        write_csv(records, args.output)
    except PermissionError:
        print(f"Error: permission denied writing to '{args.output}'.")
        sys.exit(1)
    except FileNotFoundError:
        print(f"Error: the output directory for '{args.output}' does not exist.")
        sys.exit(1)
    except OSError as e:
        print(f"Error: could not write to '{args.output}': {e}")
        sys.exit(1)

    # --- Console summary ---
    print("Log parsing complete.")
    print(f"Total lines processed: {total_lines}")
    print(f"Successful extractions: {len(records)}")
    print(f"Skipped lines: {skipped_count}")
    print(f"Output written to: {args.output}")


if __name__ == "__main__":
    main()
