#!/usr/bin/env python3
"""
Compare the English sentences of the package with real reviews kept locally
(``DATAS/``, never published), to be sure that none was copied.

    python tools/check_originality.py            # every English topic
    python tools/check_originality.py movie -n 7

Lists every run of ``n`` words (8 by default) that a sentence shares with a
real review, and in how many reviews it is found. A run found in many reviews
is a common phrase; one found in a few deserves a rewrite. Fails if any is found.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from review_files import review_files, texts  # noqa: E402

from faker_reviews.engine import DATA, load_content  # noqa: E402

WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
Run = tuple[str, ...]


def words_of(text: str) -> list[str]:
    return WORD.findall(text.replace("<br />", " ").lower().replace("’", "'"))


def runs(text: str, n: int) -> set[Run]:
    words = words_of(text)
    return {tuple(words[i : i + n]) for i in range(len(words) - n + 1)}


def package_runs(topics: list[str], n: int) -> dict[Run, str]:
    """The runs of every sentence, with the sentence they come from."""
    found: dict[Run, str] = {}
    for topic in topics:
        for fragment in load_content("en_US", topic).fragments():
            for text in fragment.versions:
                # The name splits the sentence: a run never crosses it
                for part in text.split("{subject}"):
                    for run in runs(part, n):
                        found.setdefault(run, f"{topic}: {text}")
    return found


def scan(paths: list[Path], wanted: set[Run], n: int) -> Counter[Run]:
    seen: Counter[Run] = Counter()
    pairs = {run[:2] for run in wanted}  # far fewer runs to build
    for path in paths:
        for text in texts(path):
            words = words_of(text)
            starts = (i for i, pair in enumerate(zip(words, words[1:], strict=False)) if pair in pairs)
            seen.update({tuple(words[i : i + n]) for i in starts} & wanted)
    return seen


def compare(topics: list[str], folder: Path, n: int) -> list[tuple[int, str, str]]:
    """(number of reviews, shared words, sentence), the rarest first."""
    paths = review_files(folder)
    if not paths:
        raise ValueError(f"no review in {folder}")
    ours = package_runs(topics, n)
    workers = max(1, min(4, (os.cpu_count() or 2) - 1))
    size = len(paths) // (workers * 4) + 1
    parts = [paths[i : i + size] for i in range(0, len(paths), size)]
    seen: Counter[Run] = Counter()
    with ProcessPoolExecutor(workers) as pool:
        for part in pool.map(scan, parts, [set(ours)] * len(parts), [n] * len(parts)):
            seen.update(part)
    return sorted((count, " ".join(run), ours[run]) for run, count in seen.items())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Find sentences too close to real reviews.")
    parser.add_argument("topics", nargs="*", help="default: every English topic")
    parser.add_argument("-n", type=int, default=8, help="length of the shared runs of words (default: 8)")
    parser.add_argument("--reviews", type=Path, default=ROOT / "DATAS", help="folder of .txt, .csv, .json... reviews")
    args = parser.parse_args(argv)
    topics = args.topics or sorted(path.stem for path in (DATA / "en_US").glob("*.json"))
    try:
        found = compare(topics, args.reviews, args.n)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    for count, run, sentence in found:
        print(f"{count:5}  {run}\n       {sentence}")
    print(f"{len(found)} runs of {args.n} words shared with real reviews")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
