#!/usr/bin/env python3
"""
Local web page to try the ReviewProvider: pick a rating, a length, a genre or
a subject, and see the reviews as cards, JSON, CSV or the equivalent Python
code. A second tab exports up to a million reviews as CSV, JSON or JSON Lines:
the file is written as the reviews are generated, never kept in memory.

    python playground/app.py            # http://127.0.0.1:8001
    python playground/app.py --port 8080

Standard library only (plus faker and faker_reviews). Nothing is written.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from collections import Counter
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from faker import Faker  # noqa: E402

from faker_reviews import ReviewProvider  # noqa: E402
from faker_reviews.engine import RATINGS  # noqa: E402
from faker_reviews.export import CHUNKS, ENCODINGS, to_csv, to_json  # noqa: E402

MAX_COUNT = 500
MAX_EXPORT = 1_000_000
SAMPLE = 400  # reviews generated to estimate the size of a file and its duration
TYPES = {"csv": "text/csv", "json": "application/json", "jsonl": "application/x-ndjson"}
MAX_BODY = 64 * 1024
OPTIONS = ("topic", "rating", "length", "subject", "genre")


def make_fake(locale):
    if locale not in ReviewProvider.SUPPORTED_LOCALES:
        raise ValueError(f"unknown locale {locale!r}")
    fake = Faker(locale)
    fake.add_provider(ReviewProvider)
    return fake


def page_options():
    """The topics may differ from a locale to another, like their genres and lengths."""
    locales = {}
    for locale in ReviewProvider.SUPPORTED_LOCALES:
        fake = make_fake(locale)
        locales[locale] = {
            topic: {"genres": fake.all_genres(topic), "lengths": fake.all_lengths(topic)} for topic in fake.all_topics()
        }
    return {
        "locales": locales,
        "ratings": list(RATINGS),
        "max_count": MAX_COUNT,
        "max_export": MAX_EXPORT,
        "formats": list(CHUNKS),
    }


def repeated_share(reviews):
    """The percentage of sentences already seen in a previous review."""
    seen = Counter(s for review in reviews for s in re.split(r"(?<=[.!?])\s+", review["text"]))
    return round(100 * (1 - len(seen) / seen.total()))


def setup_code(locale, seed):
    return f"fake = Faker({locale!r})\nfake.add_provider(ReviewProvider)\nfake.seed_instance({seed})\n\n"


def arguments(count, options):
    return ", ".join([str(count), *(f"{name}={value!r}" for name, value in options.items())])


def read_query(query, maximum):
    """The fields of a form; without a seed one is drawn, so that every result can be found again."""
    if not isinstance(query, dict):
        raise ValueError("a JSON object is expected")
    locale = query.get("locale") or "fr_FR"
    count = int(query.get("count", 12))
    if not 1 <= count <= maximum:
        raise ValueError(f"count must be between 1 and {maximum}")
    seed = int(query["seed"]) if query.get("seed") not in (None, "") else random.randrange(1_000_000)
    options = {name: query[name] for name in OPTIONS if query.get(name) not in (None, "")}
    if "rating" in options:
        options["rating"] = int(options["rating"])
    return locale, count, seed, options


def generate(query):
    """The answer to the form of the first tab."""
    locale, count, seed, options = read_query(query, MAX_COUNT)
    fake = make_fake(locale)
    fake.seed_instance(seed)
    reviews = fake.reviews(count, **options)
    return {
        "seed": seed,
        "reviews": reviews,
        "json": to_json(reviews),
        "csv": to_csv(reviews),
        "code": "from faker import Faker\nfrom faker_reviews import ReviewProvider\n\n"
        f"{setup_code(locale, seed)}reviews = fake.reviews({arguments(count, options)})\n",
        "average": round(sum(review["rating"] for review in reviews) / count, 1),
        "repeated": repeated_share(reviews),
    }


def open_export(query):
    """The name of the file, its format and its pieces of text."""
    locale, count, seed, options = read_query(query, MAX_EXPORT)
    form = query.get("format")
    if form not in CHUNKS:
        raise ValueError(f"format must be one of {', '.join(CHUNKS)}")
    fake = make_fake(locale)
    fake.seed_instance(seed)
    name = f"reviews_{locale}_{count}.{form}"
    return name, form, CHUNKS[form](fake.iter_reviews(count, **options))


def preview(query):
    """What an export will give: its first records, and its size and duration according to a sample."""
    locale, count, seed, options = read_query(query, MAX_EXPORT)
    name, form, _ = open_export({**query, "seed": seed})
    fake = make_fake(locale)
    fake.seed_instance(seed)
    size = min(count, SAMPLE)
    start = time.perf_counter()
    reviews = list(fake.iter_reviews(size, **options))
    text = "".join(CHUNKS[form](reviews))
    seconds = time.perf_counter() - start
    return {
        "seed": seed,
        "count": count,
        "name": name,
        "head": "".join(CHUNKS[form](reviews[:5])),
        "bytes": round(len(text.encode()) * count / size),
        "seconds": round(seconds * count / size, 1),
        "code": "from faker import Faker\nfrom faker_reviews import ReviewProvider\n"
        "from faker_reviews.export import write_file\n\n"
        f"{setup_code(locale, seed)}write_file({name!r}, fake.iter_reviews({arguments(count, options)}), {form!r})\n",
    }


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # for the chunked exports: the browser sees an interrupted file as failed

    def send(self, status, body, content_type="application/json; charset=utf-8"):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, status, value):
        self.send(status, json.dumps(value, ensure_ascii=False))

    def send_export(self, query):
        try:
            name, form, chunks = open_export(query)
        except (ValueError, TypeError) as error:
            return self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{TYPES[form]}; charset=utf-8")
        self.send_header("Content-Disposition", f'attachment; filename="{name}"')
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        encoding = ENCODINGS[form]
        try:
            for chunk in chunks:
                data = chunk.encode(encoding)
                encoding = "utf-8"  # the byte order mark comes only once
                self.wfile.write(b"%x\r\n%s\r\n" % (len(data), data))
            self.wfile.write(b"0\r\n\r\n")
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True  # download cancelled in the browser

    def do_GET(self):
        if self.path == "/":
            self.send(HTTPStatus.OK, (HERE / "index.html").read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif self.path == "/api/options":
            self.send_json(HTTPStatus.OK, page_options())
        elif self.path.startswith("/api/export?"):
            self.send_export(dict(parse_qsl(urlsplit(self.path).query)))
        else:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})

    def do_POST(self):
        action = {"/api/generate": generate, "/api/preview": preview}.get(self.path)
        self.close_connection = True  # the body may be left unread
        if action is None:
            return self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
        try:
            size = int(self.headers.get("Content-Length") or 0)
            if not 0 < size <= MAX_BODY:
                raise ValueError("empty or too large request")
            result = action(json.loads(self.rfile.read(size)))
        except (ValueError, TypeError) as error:
            return self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
        self.send_json(HTTPStatus.OK, result)

    def log_message(self, format, *args):
        pass


def main():
    parser = argparse.ArgumentParser(description="Local web page to try the ReviewProvider.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"faker-reviews playground: http://{args.host}:{args.port}  (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
