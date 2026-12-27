#!/usr/bin/env python3
"""
Describe real reviews kept locally, before writing the sentences of a topic:
columns, ratings, lengths, turns of phrase and the words that good and bad
reviews use most. Only statistics are printed, no review.

    python tools/analyze_reviews.py DATAS/wines.csv
    python tools/analyze_reviews.py DATAS/hotels --text Review --rating Score --limit 20000
"""

from __future__ import annotations

import argparse
import re
import statistics
import sys
from collections import Counter
from itertools import islice
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from review_files import kind_of, rating_column, review_files, rows, text_column  # noqa: E402

WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")
FEATURES = {
    "question": r"\?",
    "exclamation": r"!",
    "parenthesis": r"\(",
    "digit": r"\d",
    "capitals": r"\b[A-Z]{4,}\b",
    "first person": r"(?i)\b(I|we|je|nous|on)\b",
    "nuance": r"(?i)\b(but|although|however|though|mais|cependant|pourtant)\b",
}


def analyze(path: Path, text: str | None, rating: str | None, limit: int) -> str:
    records = list(islice(rows(path), limit))
    if not records:
        return f"{path}: empty"
    sample = records[:200]
    text, rating = text or text_column(sample), rating or rating_column(sample)
    lines = [f"== {path} ({len(records)} records read)", f"columns: {', '.join(str(name) for name in records[0])}"]
    lines.append(f"text: {text} | rating: {rating}")
    pairs = []
    for row in records:
        content = row.get(text)
        if isinstance(content, str) and content.strip():
            try:
                score = float(row[rating]) if rating else None
            except (KeyError, TypeError, ValueError):
                score = None
            pairs.append((score, content))
    if not pairs:
        return "\n".join([*lines, "no text"])
    lengths = sorted(len(content.split()) for _, content in pairs)
    sentences = [len(s.split()) for _, c in pairs[:3000] for s in re.split(r"(?<=[.!?])\s+", c) if s.strip()]
    at = [lengths[int(len(lengths) * share)] for share in (0.1, 0.5, 0.9)]
    lines.append(f"words per review: 10% {at[0]}, median {at[1]}, 90% {at[2]}")
    lines.append(f"words per sentence: median {statistics.median(sentences):.0f}")
    for name, pattern in FEATURES.items():
        found = sum(bool(re.search(pattern, content)) for _, content in pairs)
        lines.append(f"  {name:14}{100 * found / len(pairs):4.0f}%")
    scores = sorted(score for score, _ in pairs if score is not None)
    if scores:
        lines.append(f"ratings: {scores[0]:g} to {scores[-1]:g}, median {statistics.median(scores):g}")
        low, high = scores[len(scores) // 4], scores[len(scores) * 3 // 4]
        groups = {
            "worst quarter": Counter[str](),
            "best quarter": Counter[str](),
        }
        for score, content in pairs:
            words = {word.lower() for word in WORD.findall(content) if len(word) > 3}
            if score is not None and score <= low:
                groups["worst quarter"].update(words)
            if score is not None and score >= high:
                groups["best quarter"].update(words)
        worst, best = groups.values()
        if low < high:
            for name, mine, other in (("worst quarter", worst, best), ("best quarter", best, worst)):
                typical = [w for w, n in mine.most_common(3000) if n >= 5]
                typical.sort(key=lambda word: (mine[word] + 1) / (other[word] + 1), reverse=True)
                lines.append(f"{name}, typical words: {', '.join(typical[:40])}")
    common = Counter(word for _, content in pairs for word in {w.lower() for w in WORD.findall(content) if len(w) > 4})
    lines.append(f"most common words: {', '.join(word for word, _ in common.most_common(60))}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Statistics of real reviews kept locally.")
    parser.add_argument("source", type=Path, help="a file, or a folder")
    parser.add_argument("--text", help="column of the review (default: the longest one)")
    parser.add_argument("--rating", help="column of the rating (default: guessed from its name)")
    parser.add_argument("--limit", type=int, default=20_000, help="records read per file (default: 20000)")
    args = parser.parse_args(argv)
    found = review_files(args.source) if args.source.exists() else []
    files = [path for path in found if kind_of(path) != ".txt"]
    if not files:
        parser.error(f"no .csv, .tsv, .json or .jsonl file in {args.source}")
    for path in files:
        print(analyze(path, args.text, args.rating, args.limit), end="\n\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
