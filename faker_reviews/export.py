"""Reviews as JSON, JSON Lines or CSV: a whole text, or pieces of a large file."""

from __future__ import annotations

import csv
import io
import json
from collections.abc import Callable, Iterable, Iterator, Sequence
from itertools import islice
from pathlib import Path
from typing import Any

FIELDS = ("topic", "subject", "rating", "title", "text", "author", "date", "verified", "helpful_votes")


def to_json(reviews: Sequence[dict[str, Any]]) -> str:
    return json.dumps(list(reviews), ensure_ascii=False, indent=2) + "\n"


def to_csv(reviews: Sequence[dict[str, Any]]) -> str:
    """A header, then a record per review; the text of a long one spans several lines, in quotes."""
    return "".join(csv_chunks(reviews))


def _batches(reviews: Iterable[dict[str, Any]], size: int = 500) -> Iterator[list[dict[str, Any]]]:
    iterator = iter(reviews)
    while batch := list(islice(iterator, size)):
        yield batch


def csv_chunks(reviews: Iterable[dict[str, Any]]) -> Iterator[str]:
    yield ",".join(FIELDS) + "\n"
    for batch in _batches(reviews):
        output = io.StringIO()
        csv.DictWriter(output, FIELDS, lineterminator="\n").writerows(batch)
        yield output.getvalue()


def jsonl_chunks(reviews: Iterable[dict[str, Any]]) -> Iterator[str]:
    """A JSON object per line."""
    for batch in _batches(reviews):
        yield "".join(json.dumps(review, ensure_ascii=False) + "\n" for review in batch)


def json_chunks(reviews: Iterable[dict[str, Any]]) -> Iterator[str]:
    """A JSON array, with a review per line."""
    before = "[\n"
    for batch in _batches(reviews):
        yield before + ",\n".join(json.dumps(review, ensure_ascii=False) for review in batch)
        before = ",\n"
    yield "[]\n" if before == "[\n" else "\n]\n"


CHUNKS: dict[str, Callable[[Iterable[dict[str, Any]]], Iterator[str]]] = {
    "csv": csv_chunks,
    "json": json_chunks,
    "jsonl": jsonl_chunks,
}
# With a byte order mark, Excel reads the accents of a CSV file
ENCODINGS = {"csv": "utf-8-sig", "json": "utf-8", "jsonl": "utf-8"}


def write_file(path: str | Path, reviews: Iterable[dict[str, Any]], form: str) -> None:
    """Write the reviews as they come: a generator of any length fits in memory."""
    with open(path, "w", encoding=ENCODINGS[form], newline="") as file:
        file.writelines(CHUNKS[form](reviews))
