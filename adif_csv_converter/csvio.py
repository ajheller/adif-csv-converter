"""CSV helpers for spreadsheet-friendly ADIF conversion."""

from __future__ import annotations

import csv
from pathlib import Path

from .adif import collect_fieldnames


def read_csv(path: str | Path) -> list[dict[str, str]]:
    """Read a CSV spreadsheet and normalize column names to ADIF uppercase."""
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        records: list[dict[str, str]] = []
        for row in reader:
            record = {
                (key or "").strip().upper(): (value or "").strip()
                for key, value in row.items()
                if key and key.strip()
            }
            if any(record.values()):
                records.append(record)
        return records


def write_csv(path: str | Path, records: list[dict[str, str]]) -> None:
    """Write records as UTF-8 CSV readable by Excel, Google Sheets, and Numbers."""
    fieldnames = collect_fieldnames(records)
    with Path(path).open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            normalized = {field.upper(): value for field, value in record.items()}
            writer.writerow(normalized)
