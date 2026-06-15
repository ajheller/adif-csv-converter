"""File-level conversion API."""

from __future__ import annotations

from pathlib import Path

from .adif import dumps_adif, parse_adif
from .csvio import read_csv, write_csv


def adif_to_csv(source: str | Path, destination: str | Path) -> int:
    text = Path(source).read_text(encoding="utf-8-sig")
    records = parse_adif(text)
    write_csv(destination, records)
    return len(records)


def csv_to_adif(source: str | Path, destination: str | Path) -> int:
    records = read_csv(source)
    Path(destination).write_text(dumps_adif(records), encoding="utf-8")
    return len(records)
