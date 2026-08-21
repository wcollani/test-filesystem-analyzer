# File System Analyzer

A simple, self-contained Python tool that analyzes directory structures and generates statistics about files.

## Overview

This tool walks a directory tree and collects metadata about files to help you understand your codebase structure. It generates statistics including:

- File count and size by file type (extension)
- Total size and depth of directory hierarchy
- Recently modified files (10 most recent)
- File size distribution (small/medium/large)
- Optional JSON report export

Perfect for understanding project organization, identifying large files, and analyzing codebase composition.

## Requirements

- Python 3.6 or higher
- Standard library only (no pip install needed)

Uses only built-in modules: `os`, `pathlib`, `json`, `datetime`, `argparse`, `collections`

## Usage

### Basic usage

Analyze the current directory:

```bash
python main.py .
```

Analyze a specific directory:

```bash
python main.py /path/to/analyze
```

### With JSON output

Export results to a JSON file:

```bash
python main.py /path/to/analyze --output report.json
```

### With depth limit

Limit how deep the analysis goes:

```bash
python main.py /path/to/analyze --depth 3
```

### Analyze the tool itself

From the `filesystem_analyzer_poc/` directory:

```bash
python main.py .
```

## How It Works

1. **Directory Walking**: Recursively traverses the directory tree starting from the specified path
2. **Metadata Collection**: For each file, captures:
   - File extension/type
   - File size in bytes
   - Last modification time
3. **Statistics Generation**: Aggregates data to compute:
   - Total file counts by extension
   - Total bytes by file type
   - Directory depth
   - Recently modified files
   - File size categories
4. **Report Output**: Displays a formatted human-readable report to console
5. **Optional Export**: Saves detailed results as JSON if `--output` is specified

## Example Output

This is illustrative output showing what the tool produces. (Actual output will vary based on the directory being analyzed):

```
============================================================
FILE SYSTEM ANALYSIS REPORT
============================================================
Directory: /workspace/filesystem_analyzer_poc
Analyzed: 2026-08-21T02:50:00.123456

OVERALL STATISTICS
------------------------------------------------------------
Total Files: 3
Total Size: 5.2 KB
Directory Depth: 2

FILES BY TYPE
------------------------------------------------------------
  .md                 :      1 files,          1.5 KB
  .py                 :      2 files,          3.7 KB

FILE SIZE DISTRIBUTION
------------------------------------------------------------
  Small (<1KB)        :      0 files (  0.0%)
  Medium (1KB-1MB)    :      3 files (100.0%)
  Large (>1MB)        :      0 files (  0.0%)

10 MOST RECENTLY MODIFIED FILES
------------------------------------------------------------
   1. main.py                                   (2026-08-21 02:50:00)
   2. README.md                                 (2026-08-21 02:49:30)
============================================================
```

## Testing

To verify the tool works correctly:

1. Run it on itself from the `filesystem_analyzer_poc/` directory:
   ```bash
   python main.py .
   ```

2. Check that output includes:
   - A report header with the directory path
   - Overall statistics (file count, total size, depth)
   - File counts grouped by extension
   - File size distribution
   - Recently modified files list

3. Test JSON export:
   ```bash
   python main.py . --output sample_report.json
   cat sample_report.json
   ```

4. Test with depth limit:
   ```bash
   python main.py . --depth 1
   ```

## Exit Codes

- **0**: Success
- **1**: Error (invalid path, permission issue, etc.)

## Notes

- The tool gracefully skips files it cannot read (permission denied, etc.)
- Empty directories do not affect file counts
- File sizes are calculated in bytes
- Times are based on last modification time (`mtime`) from the filesystem
