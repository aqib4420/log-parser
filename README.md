# Log Parser

A command-line tool for parsing plain-text security log files and exporting results to CSV.

**THE ARZENS Beginner Track — Assignment 2, Task 2**

---

## Features

- Parses log files with format: `timestamp,source_ip,event_type,status`
- Normalizes timestamps to ISO 8601 format
- Skips malformed lines gracefully (no crashes)
- Outputs a clean CSV with headers
- Prints a summary to the console
- Supports `--dry-run` mode

## Usage

```bash
python log_parser.py sample_logs.txt
python log_parser.py sample_logs.txt -o output_parsed.csv
python log_parser.py sample_logs.txt --dry-run
```

## Input Format

One log event per line, comma-separated:

```
2026-07-15T10:23:45Z,192.168.1.100,LOGIN,SUCCESS
```

Supported timestamp formats:
- `2026-07-15T10:23:45Z`
- `2026-07-15 10:23:45`
- `2026-07-15T10:23:45`
- `07/15/2026 10:23:45`

## Output

A CSV file (`output_parsed.csv` by default) with columns:

| timestamp | source_ip | event_type | status |
|-----------|-----------|------------|--------|

## Requirements

- Python 3.7+
- No external dependencies (standard library only)
