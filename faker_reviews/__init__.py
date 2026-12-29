"""A Faker provider for believable reviews."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date, timedelta
from typing import Any

from faker.providers import BaseProvider

from .engine import LENGTHS, RATINGS, Composer, Content, available_topics, load_content

__all__ = ["ReviewProvider"]
__version__ = "0.1.0.dev0"

Review = dict[str, Any]

# Like on a real site: mostly happy customers, and more 1s than 2s
RATING_WEIGHTS = {1: 9, 2: 6, 3: 12, 4: 28, 5: 45}
LENGTH_WEIGHTS = {"short": 25, "medium": 55, "long": 20}
# Written by a manager about a colleague: a full name, and neither purchase nor votes
MANAGER_TOPICS = {"employee"}
# Nobody buys these: never a verified purchase
UNPURCHASED_TOPICS = MANAGER_TOPICS | {"public_service"}
# Attempts at a new text: before giving up in reviews(), before repeating one in iter_reviews()
MAX_ATTEMPTS = 50
SOFT_ATTEMPTS = 5


class ReviewProvider(BaseProvider):
    """Reviews whose rating, title and text agree. Games, movies, series, music, books, restaurants, wines..."""

    SUPPORTED_LOCALES = ("en_US", "fr_FR")

    def __init__(self, generator: Any) -> None:
        super().__init__(generator)
        self._locale = self._resolve_locale()

    @property
    def provider_locale(self) -> str:
        """The locale of the texts."""
        return self._locale

    def _resolve_locale(self) -> str:
        """Regional variants fall back on their language, other locales are refused."""
        locale = self._faker_locale()
        for supported in self.SUPPORTED_LOCALES:
            if locale.split("_")[0] == supported.split("_")[0]:
                return supported
        raise ValueError(f"Unsupported locale {locale!r}, expected one of {', '.join(self.SUPPORTED_LOCALES)}")

    def _faker_locale(self) -> str:
        """The generator does not keep its locale, but its localized providers do."""
        languages = {
            getattr(provider, "__provider__", ""): getattr(provider, "__lang__", None)
            for provider in self.generator.get_providers()
        }
        locale = languages.get("faker.providers.person") or "en_US"
        if locale.startswith("en"):
            # Faker replaces what a locale lacks by American English (and Latin): look for another language
            others = {str(lang) for lang in languages.values() if lang and not str(lang).startswith(("en", "la"))}
            locale = min(others, default=locale)
        return str(locale)

    @classmethod
    def register(cls, fake: Any) -> None:
        """Add the provider to every locale of ``fake``: ``add_provider()`` refuses several locales."""
        for factory in fake.factories:
            factory.add_provider(cls)

    def all_topics(self) -> list[str]:
        """The values accepted by ``topic``."""
        return list(available_topics(self.provider_locale))

    def all_lengths(self, topic: str | None = None) -> list[str]:
        """The values accepted by ``length``, for one topic or at least one of them."""
        available = {length for content in self._contents(topic) for length in content.lengths}
        return [length for length in LENGTHS if length in available]

    def all_genres(self, topic: str | None = None) -> list[str]:
        """The values accepted by ``genre``, for one topic or all of them."""
        return sorted({kind for content in self._contents(topic) for kind in content.kinds})

    def all_subjects(self, topic: str | None = None, genre: str | None = None) -> list[str]:
        """Every subject that can be invented, for one topic or genre or all of them."""
        genres = self.all_genres(topic)
        if genre is not None and genre not in genres:
            raise ValueError(f"genre must be one of {', '.join(genres)}, not {genre!r}")
        return sorted(
            {
                name
                for content in self._contents(topic)
                for kind in content.kinds
                if genre in (None, kind)
                for name in content.names(kind)
            }
        )

    def _contents(self, topic: str | None) -> list[Content]:
        topics = self.all_topics()
        if topic is not None and topic not in topics:
            raise ValueError(f"topic must be one of {', '.join(topics)}, not {topic!r}")
        return [load_content(self.provider_locale, name) for name in ([topic] if topic else topics)]

    def review(
        self,
        topic: str | None = None,
        rating: int | None = None,
        length: str | None = None,
        subject: str | None = None,
        genre: str | None = None,
    ) -> Review:
        """
        One coherent review.

        ``subject`` is invented unless given. ``genre`` picks the vocabulary
        (``"rpg"``, ``"puzzle"``...): give it along with your own subject,
        otherwise only the sentences that suit any genre are used. Without a
        ``topic``, your subject may be taken for a game, a movie, a book...
        """
        return self.reviews(1, topic, rating, length, subject, genre)[0]

    def game_review(self, **options: Any) -> Review:
        """``review()`` of a video game."""
        return self.review(topic="game", **options)

    def movie_review(self, **options: Any) -> Review:
        """``review()`` of a movie."""
        return self.review(topic="movie", **options)

    def series_review(self, **options: Any) -> Review:
        """``review()`` of a TV series."""
        return self.review(topic="series", **options)

    def music_review(self, **options: Any) -> Review:
        """``review()`` of a music album."""
        return self.review(topic="music", **options)

    def instrument_review(self, **options: Any) -> Review:
        """``review()`` of a musical instrument, or of the gear around it."""
        return self.review(topic="instrument", **options)

    def electronics_review(self, **options: Any) -> Review:
        """``review()`` of an electronic device, or of its accessories."""
        return self.review(topic="electronics", **options)

    def clothing_review(self, **options: Any) -> Review:
        """``review()`` of a piece of clothing, shoes or an accessory."""
        return self.review(topic="clothing", **options)

    def beauty_review(self, **options: Any) -> Review:
        """``review()`` of a beauty product or appliance."""
        return self.review(topic="beauty", **options)

    def furniture_review(self, **options: Any) -> Review:
        """``review()`` of a piece of furniture."""
        return self.review(topic="furniture", **options)

    def grocery_review(self, **options: Any) -> Review:
        """``review()`` of food or drink."""
        return self.review(topic="grocery", **options)

    def app_review(self, **options: Any) -> Review:
        """``review()`` of a mobile app."""
        return self.review(topic="app", **options)

    def toy_review(self, **options: Any) -> Review:
        """``review()`` of a toy or a board game."""
        return self.review(topic="toy", **options)

    def sport_review(self, **options: Any) -> Review:
        """``review()`` of sports or outdoor gear."""
        return self.review(topic="sport", **options)

    def car_review(self, **options: Any) -> Review:
        """``review()`` of a car part or accessory."""
        return self.review(topic="car", **options)

    def office_review(self, **options: Any) -> Review:
        """``review()`` of an office supply."""
        return self.review(topic="office", **options)

    def tool_review(self, **options: Any) -> Review:
        """``review()`` of a tool."""
        return self.review(topic="tool", **options)

    def software_review(self, **options: Any) -> Review:
        """``review()`` of computer software."""
        return self.review(topic="software", **options)

    def airline_review(self, **options: Any) -> Review:
        """``review()`` of an airline."""
        return self.review(topic="airline", **options)

    def course_review(self, **options: Any) -> Review:
        """``review()`` of an online course."""
        return self.review(topic="course", **options)

    def employee_review(self, **options: Any) -> Review:
        """``review()`` of an employee, written by a manager."""
        return self.review(topic="employee", **options)

    def public_service_review(self, **options: Any) -> Review:
        """``review()`` of a public service: an office, its website, its phone line."""
        return self.review(topic="public_service", **options)

    def phone_support_review(self, **options: Any) -> Review:
        """``review()`` of the phone support of a company."""
        return self.review(topic="phone_support", **options)

    def book_review(self, **options: Any) -> Review:
        """``review()`` of a book."""
        return self.review(topic="book", **options)

    def restaurant_review(self, **options: Any) -> Review:
        """``review()`` of a restaurant, a café or a bar."""
        return self.review(topic="restaurant", **options)

    def wine_review(self, **options: Any) -> Review:
        """``review()`` of a wine."""
        return self.review(topic="wine", **options)

    def whisky_review(self, **options: Any) -> Review:
        """``review()`` of a whisky or a bourbon."""
        return self.review(topic="whisky", **options)

    def hotel_review(self, **options: Any) -> Review:
        """``review()`` of a hotel, a guesthouse or a motel."""
        return self.review(topic="hotel", **options)

    def reviews(
        self,
        n: int,
        topic: str | None = None,
        rating: int | None = None,
        length: str | None = None,
        subject: str | None = None,
        genre: str | None = None,
    ) -> list[Review]:
        """``n`` reviews with different texts, sharing as few sentences as possible."""
        return list(self._draw(n, topic, rating, length, subject, genre, strict=True))

    def iter_reviews(
        self,
        n: int,
        topic: str | None = None,
        rating: int | None = None,
        length: str | None = None,
        subject: str | None = None,
        genre: str | None = None,
    ) -> Iterator[Review]:
        """
        Like ``reviews()``, one at a time, for large volumes.

        A text comes back when no new one is found, instead of a ``ValueError``.
        """
        return self._draw(n, topic, rating, length, subject, genre, strict=False)

    def _draw(
        self,
        n: int,
        topic: str | None,
        rating: int | None,
        length: str | None,
        subject: str | None,
        genre: str | None,
        strict: bool,
    ) -> Iterator[Review]:
        """Check the options now, not at the first review."""
        if rating is not None and rating not in RATINGS:
            raise ValueError(f"rating must be between 1 and 5, not {rating!r}")
        if length is not None and length not in LENGTHS:
            raise ValueError(f"length must be one of {', '.join(LENGTHS)}, not {length!r}")
        genres = self.all_genres(topic)
        if genre is not None and genre not in genres:
            raise ValueError(f"genre must be one of {', '.join(genres)}, not {genre!r}")
        # Without a topic, those which have the genre and the length
        topics = [topic] if topic else [name for name in self.all_topics() if genre in (None, *self.all_genres(name))]
        topics = [name for name in topics if length in (None, *self.all_lengths(name))]
        if not topics:
            raise ValueError(f"length {length!r} is not available yet for these options in {self.provider_locale}")
        return self._generate(n, topics, rating, length, subject, genre, strict)

    def _generate(
        self,
        n: int,
        topics: list[str],
        rating: int | None,
        length: str | None,
        subject: str | None,
        genre: str | None,
        strict: bool,
    ) -> Iterator[Review]:
        random = self.generator.random
        if subject is not None:
            topics = [random.choice(topics)]  # the same subject is not a game, then a book
        composers = {name: Composer(load_content(self.provider_locale, name), random) for name in topics}
        ratings, rating_weights = list(RATING_WEIGHTS), list(RATING_WEIGHTS.values())
        lengths, length_weights = list(LENGTH_WEIGHTS), list(LENGTH_WEIGHTS.values())
        texts: set[int] = set()  # hashes: a large volume would not fit in memory
        for _ in range(n):
            chosen = random.choice(topics)
            composer = composers[chosen]
            kinds = composer.content.kinds
            for attempt in range(MAX_ATTEMPTS if strict else SOFT_ATTEMPTS):
                if strict or not attempt:  # otherwise the short reviews, soon exhausted, would become rare
                    kind = genre or (random.choice(kinds) if subject is None else None)
                    name = subject if subject is not None else composer.subject(kind or kinds[0])
                    stars = rating or random.choices(ratings, rating_weights)[0]
                    size = length or random.choices(lengths, length_weights)[0]
                title, text = composer.write(stars, size, name, kind)
                if hash(text) not in texts:
                    break
            else:
                if strict:
                    raise ValueError(f"Not enough different texts for {n} reviews with these options")
            texts.add(hash(text))
            by_manager = chosen in MANAGER_TOPICS
            yield {
                "topic": chosen,
                "subject": name,
                "rating": stars,
                "title": title,
                "text": text,
                "author": self._full_name() if by_manager else self._author(),
                "date": self._date(),
                "verified": chosen not in UNPURCHASED_TOPICS and random.random() < 0.8,
                # Most reviews get no or few votes, a few get many
                "helpful_votes": 0 if by_manager or random.random() >= 0.6 else int(random.paretovariate(0.9)) - 1,
            }

    def _date(self) -> str:
        """A day of the last two years. Not Faker's: on Windows, it would shift the texts of a same seed."""
        return (date.today() - timedelta(days=int(self.generator.random.random() * 730))).isoformat()

    def _full_name(self) -> str:
        return f"{self.generator.first_name()} {self.generator.last_name()}"

    def _author(self) -> str:
        """A pseudonym, or a first name and an initial."""
        if self.generator.random.random() < 0.5:
            return str(self.generator.user_name())
        return f"{self.generator.first_name()} {self.generator.last_name()[0].upper()}."
