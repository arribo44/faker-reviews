"""Read real reviews kept locally: .txt (a review per file), .csv, .tsv, .json, .jsonl, also gzipped."""

from __future__ import annotations

import csv
import gzip
import io
import json
import re
import sys
from collections.abc import Iterator
from itertools import chain, islice
from pathlib import Path
from typing import Any

FORMATS = (".txt", ".csv", ".tsv", ".json", ".jsonl", ".ndjson")
RATING = re.compile(r"rating|score|stars?|points?|note|overall|grade", re.IGNORECASE)
Row = dict[str, Any]

csv.field_size_limit(min(sys.maxsize, 2**31 - 1))


def kind_of(path: Path) -> str:
    return Path(path.stem).suffix.lower() if path.suffix.lower() == ".gz" else path.suffix.lower()


def review_files(folder: Path) -> list[Path]:
    paths = [folder] if folder.is_file() else sorted(path for path in folder.rglob("*") if path.is_file())
    return [path for path in paths if kind_of(path) in FORMATS]


def _open(path: Path) -> io.TextIOBase:
    if path.suffix.lower() == ".gz":
        return gzip.open(path, "rt", encoding="utf-8-sig", errors="replace", newline="")  # type: ignore[return-value]
    return open(path, encoding="utf-8-sig", errors="replace", newline="")


def rows(path: Path) -> Iterator[Row]:
    """The records of a file, as they come (a .json file is read whole)."""
    kind = kind_of(path)
    with _open(path) as file:
        if kind == ".txt":
            yield {"text": file.read()}
        elif kind in (".csv", ".tsv"):
            sample = file.read(20_000)
            file.seek(0)
            try:
                dialect: Any = csv.Sniffer().sniff(sample.split("\n", 1)[0], delimiters=",;\t|")
                delimiter = dialect.delimiter
            except csv.Error:
                delimiter = "\t" if kind == ".tsv" else ","
            yield from csv.DictReader(file, delimiter=delimiter)
        else:
            first = file.read(1)
            file.seek(0)
            if kind == ".json" and first == "[":
                yield from (row for row in json.load(file) if isinstance(row, dict))
            else:  # an object per line, whatever the extension
                yield from (json.loads(line) for line in file if line.strip())


def text_column(sample: list[Row]) -> str:
    """The column with the longest texts."""
    sizes: dict[str, int] = {}
    for row in sample:
        for name, value in row.items():
            if isinstance(value, str) and name:
                sizes[name] = sizes.get(name, 0) + len(value)
    if not sizes:
        raise ValueError("no column of text")
    return max(sizes, key=lambda name: sizes[name])


def rating_column(sample: list[Row]) -> str | None:
    """The first column named like a rating and holding numbers."""

    def is_number(value: Any) -> bool:
        try:
            float(value)
        except (TypeError, ValueError):
            return False
        return True

    for name in sample[0] if sample else ():
        if name and RATING.search(name) and sum(is_number(row.get(name)) for row in sample) > len(sample) / 2:
            return name
    return None


def texts(path: Path, column: str | None = None) -> Iterator[str]:
    records = rows(path)
    sample = list(islice(records, 200))
    if not sample:
        return
    name = column or text_column(sample)
    for row in chain(sample, records):
        if isinstance(value := row.get(name), str) and value.strip():
            yield value
