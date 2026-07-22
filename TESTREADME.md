# Test Suite — Log Parser

Unit tests for `log_parser.py`.

**THE ARZENS Beginner Track — Assignment 2, Task 3**

---

## How to Run

```bash
# Using unittest (no extra install needed)
python test_parser.py

# Using pytest (if installed)
pytest test_parser.py -v
```

## Test Scenarios

| Test | Description |
|------|-------------|
| `test_valid_input_parses_correctly` | All 3 lines parse successfully |
| `test_missing_fields_are_skipped_not_crashed` | Line with fewer than 4 fields is skipped |
| `test_malformed_timestamps_are_skipped_with_accurate_count` | 2 of 4 lines skipped for bad timestamps |
| `test_empty_file_produces_zero_processed_and_zero_skipped` | Empty file returns zero counts |
| `test_duplicate_records_are_preserved_not_deduplicated` | Duplicates are kept as-is |
| `test_writing_to_missing_directory_fails_gracefully` | Bad output path raises error (not traceback) |
| `test_cli_reports_error_for_unsafe_output_path_without_crashing` | CLI exits non-zero, no traceback shown |
| `test_write_csv_creates_file_with_headers_and_rows` | CSV has header row + correct row count |
| `test_dry_run_does_not_create_output_file` | `--dry-run` prints info but writes nothing |

## Fixtures

Test log files are stored in `test_sample_logs/`. Each file covers a specific edge case. Temporary output files are created in `tempfile.mkdtemp()` and removed after each test.
