#!/usr/bin/env python3
"""
File System Analyzer - Analyzes directory structure and generates statistics.
Uses standard library only: os, pathlib, json, datetime, argparse, collections
"""

import os
import json
import argparse
from pathlib import Path
from datetime import datetime
from collections import defaultdict


def analyze_directory(root_path, max_depth=None):
    """
    Walk directory recursively and collect file metadata.

    Args:
        root_path: Path to directory to analyze
        max_depth: Maximum directory depth to traverse (None = unlimited)

    Returns:
        Dictionary containing file statistics
    """
    root = Path(root_path).resolve()

    if not root.exists():
        raise FileNotFoundError(f"Path does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {root}")

    stats = {
        'root': str(root),
        'analyzed_at': datetime.now().isoformat(),
        'file_count_by_type': defaultdict(int),
        'size_by_type': defaultdict(int),
        'total_files': 0,
        'total_size': 0,
        'max_depth': 0,
        'recent_files': [],
        'all_files': []
    }

    for dirpath, dirnames, filenames in os.walk(root):
        # Calculate depth
        current_depth = len(Path(dirpath).relative_to(root).parts)
        if max_depth is not None and current_depth > max_depth:
            dirnames.clear()
            continue

        stats['max_depth'] = max(stats['max_depth'], current_depth)

        # Process files
        for filename in filenames:
            filepath = Path(dirpath) / filename

            try:
                stat_info = filepath.stat()
                size = stat_info.st_size
                mtime = stat_info.st_mtime

                # Get file extension
                ext = filepath.suffix if filepath.suffix else '.no_extension'

                # Update counters
                stats['file_count_by_type'][ext] += 1
                stats['size_by_type'][ext] += size
                stats['total_files'] += 1
                stats['total_size'] += size

                # Store file info for recent/size analysis
                rel_path = filepath.relative_to(root)
                file_info = {
                    'path': str(rel_path),
                    'extension': ext,
                    'size': size,
                    'mtime': mtime
                }
                stats['all_files'].append(file_info)

            except (OSError, IOError):
                # Skip files we can't read
                continue

    # Sort files by modification time to find recent files
    stats['all_files'].sort(key=lambda x: x['mtime'], reverse=True)
    stats['recent_files'] = stats['all_files'][:10]

    # Convert defaultdicts to regular dicts
    stats['file_count_by_type'] = dict(stats['file_count_by_type'])
    stats['size_by_type'] = dict(stats['size_by_type'])

    return stats


def categorize_file_size(size):
    """Categorize file size into small/medium/large."""
    if size < 1024:
        return 'small'
    elif size < 1024 * 1024:
        return 'medium'
    else:
        return 'large'


def generate_report(stats):
    """
    Produce human-readable summary of statistics.

    Args:
        stats: Dictionary containing file statistics

    Returns:
        Formatted string report
    """
    lines = []
    lines.append("=" * 60)
    lines.append("FILE SYSTEM ANALYSIS REPORT")
    lines.append("=" * 60)
    lines.append(f"Directory: {stats['root']}")
    lines.append(f"Analyzed: {stats['analyzed_at']}")
    lines.append("")

    # Overall statistics
    lines.append("OVERALL STATISTICS")
    lines.append("-" * 60)
    lines.append(f"Total Files: {stats['total_files']}")
    lines.append(f"Total Size: {format_bytes(stats['total_size'])}")
    lines.append(f"Directory Depth: {stats['max_depth']}")
    lines.append("")

    # Files by type
    lines.append("FILES BY TYPE")
    lines.append("-" * 60)
    for ext in sorted(stats['file_count_by_type'].keys()):
        count = stats['file_count_by_type'][ext]
        size = stats['size_by_type'][ext]
        lines.append(f"  {ext:20s} : {count:6d} files, {format_bytes(size):>12s}")
    lines.append("")

    # File size distribution
    lines.append("FILE SIZE DISTRIBUTION")
    lines.append("-" * 60)
    size_dist = defaultdict(int)
    for file_info in stats['all_files']:
        category = categorize_file_size(file_info['size'])
        size_dist[category] += 1

    for category in ['small', 'medium', 'large']:
        count = size_dist.get(category, 0)
        percentage = (count / stats['total_files'] * 100) if stats['total_files'] > 0 else 0
        label = "Small (<1KB)" if category == 'small' else \
                "Medium (1KB-1MB)" if category == 'medium' else \
                "Large (>1MB)"
        lines.append(f"  {label:20s} : {count:6d} files ({percentage:5.1f}%)")
    lines.append("")

    # Recently modified files
    if stats['recent_files']:
        lines.append("10 MOST RECENTLY MODIFIED FILES")
        lines.append("-" * 60)
        for i, file_info in enumerate(stats['recent_files'], 1):
            mtime_str = datetime.fromtimestamp(file_info['mtime']).strftime('%Y-%m-%d %H:%M:%S')
            lines.append(f"  {i:2d}. {file_info['path']:40s} ({mtime_str})")

    lines.append("=" * 60)
    return "\n".join(lines)


def format_bytes(size):
    """Format bytes into human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def export_json(stats, output_file):
    """
    Save results as JSON.

    Args:
        stats: Dictionary containing file statistics
        output_file: Path to output JSON file
    """
    # Clean stats for JSON serialization
    json_stats = {
        'root': stats['root'],
        'analyzed_at': stats['analyzed_at'],
        'total_files': stats['total_files'],
        'total_size': stats['total_size'],
        'max_depth': stats['max_depth'],
        'file_count_by_type': stats['file_count_by_type'],
        'size_by_type': stats['size_by_type'],
        'recent_files': stats['recent_files']
    }

    with open(output_file, 'w') as f:
        json.dump(json_stats, f, indent=2)


def main():
    """CLI argument parsing and orchestration."""
    parser = argparse.ArgumentParser(
        description='Analyze directory structure and generate statistics',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python main.py /path/to/analyze
  python main.py . --output report.json
  python main.py . --depth 3
        '''
    )

    parser.add_argument('directory', help='Directory path to analyze')
    parser.add_argument('--output', '-o', help='Output JSON file (optional)')
    parser.add_argument('--depth', '-d', type=int, help='Maximum directory depth to traverse')

    args = parser.parse_args()

    try:
        # Analyze directory
        stats = analyze_directory(args.directory, max_depth=args.depth)

        # Generate and print report
        report = generate_report(stats)
        print(report)

        # Export to JSON if requested
        if args.output:
            export_json(stats, args.output)
            print(f"\nJSON report exported to: {args.output}")

        return 0

    except FileNotFoundError as e:
        print(f"Error: {e}", file=__import__('sys').stderr)
        return 1
    except NotADirectoryError as e:
        print(f"Error: {e}", file=__import__('sys').stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=__import__('sys').stderr)
        return 1


if __name__ == '__main__':
    import sys
    sys.exit(main())
