"""
Text engine: assembles a review from whole-sentence fragments.

Knows nothing about Faker, games or French: everything comes from a content
file (see ``data/<locale>/<topic>.json``) and a ``random.Random``.

A fragment is a string, or an object restricting its use:

- ``kinds``: only for these kinds of subject (``"rpg"``, ``"puzzle"``...);
- ``except``: for any kind but these;
- ``about``: aspects it already talks about, so that no other sentence of the
  same review comes back to them (or contradicts it).

``[superbe|magnifique]`` in a text is replaced by one of the alternatives.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from functools import cache, cached_property
from pathlib import Path
from random import Random
from typing import Any, TypeVar

T = TypeVar("T")

DATA = Path(__file__).parent / "data"
LENGTHS = ("short", "medium", "long", "detailed")
LONG_SENTENCE = 15  # words
DETAILED_WORDS = (100, 160)  # a detailed review stops growing in this range, before its conclusion
RATINGS = (1, 2, 3, 4, 5)
# Whole sentences, then the noun phrases of the "pros and cons" lists
TONES = ("positive", "negative", "reservation", "concession", "pros", "cons")
ALTERNATIVES = re.compile(r"\[([^\[\]]*)\]")
# How many pros and cons a list gives, by rating
LISTS = {1: (0, 3), 2: (1, 3), 3: (2, 2), 4: (3, 1), 5: (3, 0)}


def expand(text: str) -> tuple[str, ...]:
    """Every sentence a text with alternatives can give."""
    match = ALTERNATIVES.search(text)
    if not match:
        return (text,)
    start, end = text[: match.start()], text[match.end() :]
    return tuple(version for choice in match[1].split("|") for version in expand(start + choice + end))


@dataclass(frozen=True)
class Fragment:
    text: str
    kinds: frozenset[str] = frozenset()
    about: frozenset[str] = frozenset()
    excluded: frozenset[str] = frozenset()

    @classmethod
    def load(cls, raw: Any, kinds: Iterable[str] = (), about: Iterable[str] = ()) -> Fragment:
        data = {"text": raw} if isinstance(raw, str) else raw
        return cls(
            data["text"],
            frozenset(data.get("kinds", kinds)),
            frozenset(data.get("about", ())) | frozenset(about),
            frozenset(data.get("except", ())),
        )

    @cached_property
    def versions(self) -> tuple[str, ...]:
        return expand(self.text)

    def suits(self, kind: str | None) -> bool:
        """An unknown kind only accepts the sentences that suit every kind."""
        return (not self.kinds or kind in self.kinds) and kind not in self.excluded


@dataclass(frozen=True)
class Content:
    """The content file of one topic in one locale."""

    subjects: dict[str, dict[str, list[str]]]
    titles: dict[int, tuple[Fragment, ...]]
    shorts: dict[int, tuple[Fragment, ...]]
    openings: dict[int, tuple[Fragment, ...]]
    conclusions: dict[int, tuple[Fragment, ...]]
    contrasts: tuple[str, ...]
    lists: dict[str, tuple[str, ...]]  # "pros" and "cons": how each list is introduced
    aspects: dict[str, tuple[Fragment, ...]]  # by tone, each fragment being "about" its aspect
    # Only for the detailed reviews; a topic without them has none
    contexts: tuple[Fragment, ...] = ()  # where, when or with whom
    premises: tuple[Fragment, ...] = ()  # what it is about
    upturns: tuple[str, ...] = ()  # like the contrasts, before something good

    @property
    def kinds(self) -> tuple[str, ...]:
        return tuple(self.subjects)

    @property
    def lengths(self) -> tuple[str, ...]:
        return LENGTHS if self.premises else LENGTHS[:-1]

    def fragments(self) -> Iterator[Fragment]:
        for part in (self.titles, self.shorts, self.openings, self.conclusions):
            for by_rating in part.values():
                yield from by_rating
        for by_tone in self.aspects.values():
            yield from by_tone
        yield from self.contexts
        yield from self.premises

    def names(self, kind: str) -> tuple[str, ...]:
        """Every name that can be invented for a kind of subject."""
        parts = self.subjects[kind]
        return (*parts["names"], *(f"{head} {end}" for head in parts["heads"] for end in parts["complements"]))


@cache
def load_content(locale: str, topic: str) -> Content:
    raw = json.loads((DATA / locale / f"{topic}.json").read_text(encoding="utf-8"))

    def by_rating(key: str) -> dict[int, tuple[Fragment, ...]]:
        return {rating: tuple(Fragment.load(item) for item in raw[key][str(rating)]) for rating in RATINGS}

    aspects = {
        tone: tuple(
            Fragment.load(item, aspect.get("kinds", ()), (name,))
            for name, aspect in raw["aspects"].items()
            for item in aspect[tone]
        )
        for tone in TONES
    }
    return Content(
        subjects=raw["subjects"],
        titles=by_rating("titles"),
        shorts=by_rating("shorts"),
        openings=by_rating("openings"),
        conclusions=by_rating("conclusions"),
        contrasts=tuple(raw["contrasts"]),
        lists={key: tuple(raw["lists"][key]) for key in ("pros", "cons")},
        aspects=aspects,
        contexts=tuple(Fragment.load(item) for item in raw.get("contexts", ())),
        premises=tuple(Fragment.load(item) for item in raw.get("premises", ())),
        upturns=tuple(raw.get("upturns", ())),
    )


def available_topics(locale: str) -> tuple[str, ...]:
    return tuple(sorted(path.stem for path in (DATA / locale).glob("*.json")))


class Composer:
    """
    Writes reviews from a content. Prefers the fragments it has used least:
    keep one composer for a batch to spread the repetitions, use a new one for
    an independent draw.
    """

    def __init__(self, content: Content, random: Random) -> None:
        self.content = content
        self.random = random
        self.uses: dict[str, int] = {}  # by fragment
        self.written: dict[str, int] = {}  # by sentence, once its alternatives are chosen
        self._long_pools: dict[str, tuple[Fragment, ...]] = {}  # by tone
        self._suited: dict[tuple[int, str | None], list[Fragment]] = {}  # by pool and kind of subject

    def _pick(self, pool: tuple[Fragment, ...], kind: str | None, used: set[str]) -> str:
        key = (id(pool), kind)  # the pools belong to the content, which outlives the composer
        if key not in self._suited:
            self._suited[key] = [fragment for fragment in pool if fragment.suits(kind)]
        candidates = [fragment for fragment in self._suited[key] if used.isdisjoint(fragment.about)]
        if not candidates:
            raise LookupError("No fragment left for this review")
        fragment = self._least(candidates, [self.uses.get(fragment.text, 0) for fragment in candidates])
        self.uses[fragment.text] = self.uses.get(fragment.text, 0) + 1
        used |= fragment.about
        versions = fragment.versions
        text = self._least(versions, [self.written.get(version, 0) for version in versions])
        self.written[text] = self.written.get(text, 0) + 1
        return text

    def _optional(self, pool: tuple[Fragment, ...], kind: str | None, used: set[str]) -> str | None:
        """A sentence the review can do without, when all of them would come back to something already said."""
        try:
            return self._pick(pool, kind, used)
        except LookupError:
            return None

    def _least(self, items: Sequence[T], counts: list[int]) -> T:
        """One of the least used items."""
        least = min(counts)
        return self.random.choice([item for item, count in zip(items, counts, strict=True) if count == least])

    def subject(self, kind: str) -> str:
        """An invented name: a whole one, or a head and its complement."""
        names = self.content.subjects[kind]
        if self.random.random() < 0.3:
            return self.random.choice(names["names"])
        return f"{self.random.choice(names['heads'])} {self.random.choice(names['complements'])}"

    def write(self, rating: int, length: str, subject: str, kind: str | None) -> tuple[str, str]:
        """The title and the text of a review."""
        used: set[str] = set()
        title = self._pick(self.content.titles[rating], kind, used)
        paragraphs = self._paragraphs(rating, length, kind, used)
        text = "\n\n".join(" ".join(sentences) for sentences in paragraphs)
        return title.replace("{subject}", subject), text.replace("{subject}", subject)

    def _paragraphs(self, rating: int, length: str, kind: str | None, used: set[str]) -> list[list[str]]:
        content = self.content
        main = "positive" if rating >= 4 else "negative"
        # What balances the review: nothing at 1 and 5, a detail at 2 and 4, as much at 3
        balance = {2: "concession", 4: "reservation"}.get(rating)

        def aspect(tone: str) -> str:
            return self._pick(content.aspects[tone], kind, used)

        def opening() -> str:
            return self._pick(content.openings[rating], kind, used)

        def conclusion() -> str:
            return self._pick(content.conclusions[rating], kind, used)

        def body() -> list[str]:
            if rating == 3:
                return [aspect("positive"), self._contrast(aspect("negative"), content.contrasts)]
            if balance:
                return [aspect(main), aspect(balance)]
            return [aspect(main) for _ in range(self.random.randint(1, 2))]

        def lists() -> list[str]:
            return [
                self.random.choice(content.lists[key]).format(", ".join(aspect(key) for _ in range(count)))
                for key, count in zip(("pros", "cons"), LISTS[rating], strict=True)
                if count
            ]

        chance = self.random.random()
        if length == "detailed":
            return self._detailed(rating, kind, used)

        if length == "short":
            if rating != 3 and chance < 0.35:
                return [[aspect(main)]]
            return [[self._pick(content.shorts[rating], kind, used)]]

        if length == "medium":
            if chance < 0.25:
                return [[opening(), *body()]]
            if chance < 0.45:
                return [[opening(), *body(), conclusion()]]
            if chance < 0.65:
                return [[*body(), conclusion()]]
            if chance < 0.8:
                return [[aspect("positive" if rating >= 3 else "negative"), *body()]]
            if chance < 0.9:
                return [[opening(), *lists()]]
            return [[*lists(), conclusion()]]

        if chance < 0.25:
            return [[opening(), aspect("positive" if rating >= 3 else "negative")], [*lists(), conclusion()]]
        # Drawn before the aspects, which could use up all its themes
        start = [opening()] if chance >= 0.5 else []
        if rating == 3:
            first = [aspect("positive"), aspect("positive")]
            second = [self._contrast(aspect("negative"), content.contrasts), aspect("negative")]
        else:
            first = [aspect(main), aspect(main)]
            second = [aspect(main)]
            if balance:
                second.append(aspect(balance))
        return [[*start, *first], [*second, conclusion()]]

    def _detailed(self, rating: int, kind: str | None, used: set[str]) -> list[list[str]]:
        """
        A long review: context and premise, one or two paragraphs for each
        side, then the conclusion. The minor side is there at every rating but
        1 and 5, and equal to the other at 3.
        """
        content = self.content
        positive = rating >= 4 or (rating == 3 and self.random.random() < 0.5)
        major, minor = ("positive", "negative") if positive else ("negative", "positive")
        minor_tone = {2: "concession", 4: "reservation"}.get(rating, minor)

        first = [self._pick(content.openings[rating], kind, used)]
        if self.random.random() < 0.6:
            context = self._optional(content.contexts, kind, used)
            if context:
                first.insert(self.random.randint(0, 1), context)
        if self.random.random() < 0.7:
            premise = self._optional(content.premises, kind, used)
            if premise:
                first.append(premise)

        others: list[str] = []
        if rating in (2, 3, 4):
            others = [self._pick(content.aspects[minor_tone], kind, used) for _ in range(3 if rating == 3 else 2)]
            good = minor_tone in ("positive", "concession")
            others[0] = self._contrast(others[0], content.upturns if good else content.contrasts)
        conclusion = [self._pick(content.conclusions[rating], kind, used)]

        # The major side fills the review up to its length
        target = self.random.randint(*DETAILED_WORDS)
        words = sum(len(sentence.split()) for sentence in (*first, *others, *conclusion))
        main: list[str] = []
        while words < target or len(main) < 3:
            # Without this, the short sentences, more numerous, would read like a list
            pool = self._long(major) if self.random.random() < 0.5 else content.aspects[major]
            # The long sentences run out before the others
            sentence = self._optional(pool, kind, used) or self._optional(content.aspects[major], kind, used)
            if sentence is None:  # every aspect was mentioned
                break
            main.append(sentence)
            words += len(sentence.split())
        half = len(main) // 2 if len(main) > 4 else len(main)
        return [part for part in (first, main[:half], main[half:], others, conclusion) if part]

    def _long(self, tone: str) -> tuple[Fragment, ...]:
        if tone not in self._long_pools:
            self._long_pools[tone] = tuple(
                fragment
                for fragment in self.content.aspects[tone]
                if len(fragment.versions[0].split()) >= LONG_SENTENCE
            )
        return self._long_pools[tone]

    def _contrast(self, sentence: str, links: tuple[str, ...]) -> str:
        # The English "I" keeps its capital
        start = sentence[0] if re.match(r"I\b", sentence) else sentence[0].lower()
        return f"{self.random.choice(links)} {start}{sentence[1:]}"
