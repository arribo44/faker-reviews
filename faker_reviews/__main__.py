"""Print reviews in the terminal: python -m faker_reviews -n 5 --rating 2"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from faker import Faker

from . import ReviewProvider, __version__
from .engine import LENGTHS, RATINGS
from .export import CHUNKS, to_json, write_file


def to_text(review: dict[str, Any]) -> str:
    stars = "★" * review["rating"] + "☆" * (5 - review["rating"])
    return (
        f"{stars}  {review['subject']}: {review['title']}\n{review['text']}\n({review['author']}, {review['date']})\n\n"
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m faker_reviews", description="Print generated reviews.")
    parser.add_argument("--version", action="version", version=f"faker-reviews {__version__}")
    parser.add_argument("-n", type=int, default=3, help="number of reviews (default: 3)")
    parser.add_argument(
        "--topic", help="game, movie, series, music, book, restaurant, wine, whisky or hotel (see --list; default: any)"
    )
    parser.add_argument("--rating", type=int, choices=RATINGS)
    parser.add_argument("--length", choices=LENGTHS)
    parser.add_argument("--subject", help="name of the reviewed work (default: invented)")
    parser.add_argument("--genre", help="see --list genres")
    parser.add_argument("--locale", default="fr_FR", help="fr_FR (default) or en_US")
    parser.add_argument("--seed", type=int, help="same seed, same reviews")
    parser.add_argument("--format", choices=("text", *CHUNKS), help="default: from the --output name, or text")
    parser.add_argument("--json", action="store_const", const="json", dest="format", help="same as --format json")
    parser.add_argument("-o", "--output", type=Path, help="write to this file instead of the terminal")
    parser.add_argument("--list", choices=("topics", "genres", "lengths", "subjects"), help="print the possible values")
    args = parser.parse_args(argv)
    suffix = args.output.suffix[1:].lower() if args.output else ""
    form = args.format or (suffix if suffix in CHUNKS else "text")

    try:
        fake = Faker(args.locale)
        fake.add_provider(ReviewProvider)
        if args.list:
            values = {
                "topics": fake.all_topics,
                "lengths": fake.all_lengths,
                "genres": lambda: fake.all_genres(args.topic),
                "subjects": lambda: fake.all_subjects(args.topic, args.genre),
            }[args.list]()
            print(json.dumps(values, ensure_ascii=False, indent=2) if form == "json" else "\n".join(values))
            return
        if args.seed is not None:
            fake.seed_instance(args.seed)
        reviews = fake.iter_reviews(args.n, args.topic, args.rating, args.length, args.subject, args.genre)
    except (AttributeError, ValueError) as error:  # Faker raises AttributeError for an invalid locale
        parser.error(str(error))

    if args.output is None:
        if form == "json":
            print(to_json(list(reviews)), end="")
        else:
            for chunk in CHUNKS[form](reviews) if form in CHUNKS else map(to_text, reviews):
                print(chunk, end="")
        return
    try:
        if form in CHUNKS:
            write_file(args.output, reviews, form)
        else:
            args.output.write_text("".join(map(to_text, reviews)), encoding="utf-8")
    except OSError as error:
        parser.error(str(error))
    print(f"{args.n} reviews written to {args.output}")


if __name__ == "__main__":
    main()
