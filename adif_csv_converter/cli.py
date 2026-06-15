"""Command-line interface for ADIF CSV Converter."""

from __future__ import annotations

import argparse
from pathlib import Path

from .adif import parse_adif_header
from .converter import adif_to_csv, csv_to_adif


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert ham radio ADIF logs to and from CSV.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    to_csv = subparsers.add_parser("to-csv", help="Convert ADIF/ADI to CSV")
    to_csv.add_argument("source", type=Path)
    to_csv.add_argument("destination", type=Path)
    to_csv.add_argument("-s", "--silent", action="store_true", help="Suppress normal terminal output")

    to_adif = subparsers.add_parser("to-adif", help="Convert CSV to ADIF/ADI")
    to_adif.add_argument("source", type=Path)
    to_adif.add_argument("destination", type=Path)
    to_adif.add_argument("-s", "--silent", action="store_true", help="Suppress normal terminal output")

    args = parser.parse_args(argv)
    if args.command == "to-csv":
        header = parse_adif_header(args.source.read_text(encoding="utf-8-sig"))
        count = adif_to_csv(args.source, args.destination)
        if not args.silent and header:
            print("ADIF header:")
            for name, value in header.items():
                print(f"  {name}: {value}")
    else:
        count = csv_to_adif(args.source, args.destination)

    if not args.silent:
        print(f"Converted {count} record(s) to {args.destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
