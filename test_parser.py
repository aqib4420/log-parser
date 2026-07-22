#!/usr/bin/env python3
"""
test_parser.py
--------------
Unit tests for log_parser.py (THE ARZENS Beginner Track, Assignment 2, Task 3).

How to run:
    python test_parser.py
    (or, if pytest is installed:)  pytest test_parser.py -v

Test fixture log files live in the test_sample_logs/ folder next to this file,
one per scenario. setUp() creates a temporary directory for each test's CSV
output; tearDown() removes it, so tests never leave junk files behind and
never touch the real output_parsed.csv.
"""

import csv
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import log_parser  # the module under test (log_parser.py must be in the same folder)

FIXTURES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_sample_logs")


class TestLogParser(unittest.TestCase):

    def setUp(self):
        """Create a fresh temp directory for output files before each test."""
        self.tmp_dir = tempfile.mkdtemp()
        self.output_path = os.path.join(self.tmp_dir, "output.csv")

    def tearDown(self):
        """Remove the temp directory (and anything the test wrote into it)."""
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def fixture(self, filename):
        return os.path.join(FIXTURES_DIR, filename)

    # ---- Scenario 1: Valid input -----------------------------------------
    def test_valid_input_parses_correctly(self):
        result = log_parser.parse_log_file(self.fixture("valid_input.txt"))
        self.assertEqual(result["total_lines"], 3)
        self.assertEqual(len(result["records"]), 3)
        self.assertEqual(result["skipped_count"], 0)

        first = result["records"][0]
        self.assertEqual(first["source_ip"], "192.168.1.100")
        self.assertEqual(first["event_type"], "LOGIN")
        self.assertEqual(first["status"], "SUCCESS")
        self.assertEqual(first["timestamp"], "2026-07-15T10:23:45Z")

    # ---- Scenario 2: Missing fields ---------------------------------------
    def test_missing_fields_are_skipped_not_crashed(self):
        result = log_parser.parse_log_file(self.fixture("missing_fields.txt"))
        # 3 total lines, 1 of them has only 3 fields instead of 4
        self.assertEqual(result["total_lines"], 3)
        self.assertEqual(len(result["records"]), 2)
        self.assertEqual(result["skipped_count"], 1)
        self.assertEqual(result["skip_reasons"]["missing_fields"], 1)

    # ---- Scenario 3: Malformed timestamps ---------------------------------
    def test_malformed_timestamps_are_skipped_with_accurate_count(self):
        result = log_parser.parse_log_file(self.fixture("malformed_timestamps.txt"))
        # 4 total lines, 2 of them have unparseable timestamps
        self.assertEqual(result["total_lines"], 4)
        self.assertEqual(len(result["records"]), 2)
        self.assertEqual(result["skipped_count"], 2)
        self.assertEqual(result["skip_reasons"]["malformed_timestamp"], 2)

    # ---- Scenario 4: Empty file --------------------------------------------
    def test_empty_file_produces_zero_processed_and_zero_skipped(self):
        result = log_parser.parse_log_file(self.fixture("empty_file.txt"))
        self.assertEqual(result["total_lines"], 0)
        self.assertEqual(len(result["records"]), 0)
        self.assertEqual(result["skipped_count"], 0)

    # ---- Scenario 5: Duplicate records --------------------------------------
    def test_duplicate_records_are_preserved_not_deduplicated(self):
        result = log_parser.parse_log_file(self.fixture("duplicate_records.txt"))
        # File has the exact same log line twice on purpose.
        self.assertEqual(result["total_lines"], 3)
        self.assertEqual(len(result["records"]), 3)
        duplicate_matches = [
            r for r in result["records"]
            if r["source_ip"] == "192.168.1.100" and r["timestamp"] == "2026-07-15T10:23:45Z"
        ]
        self.assertEqual(len(duplicate_matches), 2)  # both copies kept

    # ---- Scenario 6: Unsafe output path ------------------------------------
    def test_writing_to_missing_directory_fails_gracefully(self):
        bad_path = os.path.join(self.tmp_dir, "no_such_directory", "output.csv")
        records = [{"timestamp": "2026-07-15T10:23:45Z", "source_ip": "192.168.1.100",
                    "event_type": "LOGIN", "status": "SUCCESS"}]
        with self.assertRaises((FileNotFoundError, OSError)):
            log_parser.write_csv(records, bad_path)

    def test_cli_reports_error_for_unsafe_output_path_without_crashing(self):
        # Run the script end-to-end as a subprocess to make sure main() itself
        # never lets a traceback reach the user, even on a bad output path.
        bad_path = os.path.join(self.tmp_dir, "missing_dir", "out.csv")
        completed = subprocess.run(
            [sys.executable, _log_parser_path(), self.fixture("valid_input.txt"), "-o", bad_path],
            capture_output=True, text=True,
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertNotIn("Traceback", completed.stdout + completed.stderr)

    # ---- CSV writing -------------------------------------------------------
    def test_write_csv_creates_file_with_headers_and_rows(self):
        result = log_parser.parse_log_file(self.fixture("valid_input.txt"))
        log_parser.write_csv(result["records"], self.output_path)

        with open(self.output_path, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))

        self.assertEqual(rows[0], ["timestamp", "source_ip", "event_type", "status"])
        self.assertEqual(len(rows) - 1, len(result["records"]))  # header + data rows

    # ---- --dry-run behaviour -------------------------------------------------
    def test_dry_run_does_not_create_output_file(self):
        completed = subprocess.run(
            [sys.executable, _log_parser_path(), self.fixture("valid_input.txt"),
             "-o", self.output_path, "--dry-run"],
            capture_output=True, text=True,
        )
        self.assertEqual(completed.returncode, 0)
        self.assertIn("DRY RUN", completed.stdout)
        self.assertFalse(os.path.exists(self.output_path))


def _log_parser_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "log_parser.py")


if __name__ == "__main__":
    unittest.main()
