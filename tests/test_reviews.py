import csv
import json
import re
from collections import Counter

import pytest
from faker import Faker

from faker_reviews import ReviewProvider
from faker_reviews.__main__ import main
from faker_reviews.engine import LENGTHS, RATINGS, load_content
from faker_reviews.export import FIELDS, write_file


@pytest.fixture(scope="module", params=["fr_FR", "en_US"])
def shared_fake(request):
    fake = Faker(request.param)  # slow to create
    fake.add_provider(ReviewProvider)
    return fake


@pytest.fixture
def fake(shared_fake):
    shared_fake.seed_instance(42)
    return shared_fake


TOPICS = {
    locale: [
        "airline",
        "app",
        "beauty",
        "book",
        "car",
        "clothing",
        "course",
        "electronics",
        "employee",
        "furniture",
        "game",
        "grocery",
        "hotel",
        "instrument",
        "movie",
        "music",
        "office",
        "phone_support",
        "public_service",
        "restaurant",
        "series",
        "software",
        "sport",
        "tool",
        "toy",
        "whisky",
        "wine",
    ]
    for locale in ReviewProvider.SUPPORTED_LOCALES
}
KINDS = {topic: load_content("en_US", topic).kinds for topic in TOPICS["en_US"]}


def topics_of(fake):
    return TOPICS[locale_of(fake)]


def test_same_seed_same_reviews(fake):
    first = fake.reviews(20)
    fake.seed_instance(42)
    assert fake.reviews(20) == first


@pytest.mark.parametrize("rating", RATINGS)
@pytest.mark.parametrize("length", LENGTHS)
@pytest.mark.parametrize("topic, genre", [(topic, genre) for topic in KINDS for genre in (None, *KINDS[topic])])
def test_every_combination_can_be_written(fake, rating, length, topic, genre):
    """Including a given subject of unknown genre, which has the fewest sentences."""
    if topic not in topics_of(fake):
        with pytest.raises(ValueError, match="topic must be one of"):
            fake.review(topic, length=length)
        return
    if length not in fake.all_lengths(topic):
        with pytest.raises(ValueError, match="not available"):
            fake.review(topic, length=length)
        return
    for _ in range(100):
        review = fake.review(topic, rating=rating, length=length, subject="Mon titre", genre=genre)
        assert review["rating"] == rating
        assert not set("{}[]|") & set(review["text"] + review["title"])
        breaks = review["text"].count("\n\n")
        assert breaks >= 2 if length == "detailed" else breaks == (1 if length == "long" else 0)


def test_employees_are_reviewed_by_their_manager(fake):
    """Not by a customer: a full name, no purchase, no votes."""
    for review in fake.reviews(50, topic="employee"):
        assert len(review["author"].split()) >= 2 and not review["author"].endswith(".")
        assert review["verified"] is False and review["helpful_votes"] == 0


def test_a_public_service_is_not_a_purchase(fake):
    assert not any(review["verified"] for review in fake.reviews(50, topic="public_service"))


def test_a_method_by_topic(fake):
    for topic in topics_of(fake):
        assert getattr(fake, f"{topic}_review")()["topic"] == topic


def test_a_genre_alone_picks_its_topics(fake):
    assert {review["topic"] for review in fake.reviews(30, genre="rpg")} == {"game"}
    assert {review["topic"] for review in fake.reviews(60, genre="scifi")} == {"book", "movie", "series"}


def test_one_subject_keeps_one_topic(fake):
    assert len({review["topic"] for review in fake.reviews(30, subject="Mon titre")}) == 1


def test_no_text_twice_in_a_batch(fake):
    texts = [review["text"] for review in fake.reviews(500)]
    assert len(set(texts)) == 500


def test_too_many_short_reviews_are_refused(fake):
    with pytest.raises(ValueError, match="Not enough"):
        fake.reviews(2000, topic="game", length="short", rating=1)


def test_sentences_are_spread_over_a_batch(fake):
    """No sentence comes back in a page of a dozen reviews with the same rating, long ones aside."""
    texts = [review["text"] for review in fake.reviews(8, rating=5, length="medium")]
    sentences = Counter(s for text in texts for s in re.split(r"(?<=[.!?])\s+", text))
    assert max(sentences.values()) == 1


def test_a_sentence_of_another_genre_is_never_used(fake):
    content = load_content("fr_FR", "game")
    others = [f for tone in content.aspects.values() for f in tone if f.kinds and "puzzle" not in f.kinds]
    foreign = [f.text for f in others if "[" not in f.text]
    assert foreign
    text = " ".join(r["text"] for r in fake.reviews(200, topic="game", genre="puzzle"))
    assert not [sentence for sentence in foreign if sentence in text]


@pytest.mark.parametrize("options", [{"rating": 0}, {"rating": 6}, {"length": "huge"}, {"topic": "x"}, {"genre": "x"}])
def test_invalid_options(fake, options):
    with pytest.raises(ValueError):
        fake.review(**options)


@pytest.mark.parametrize("locale", ["de_DE", "bs_BA", "mt_MT"])  # Faker gives American names to the last two
def test_unsupported_locale(locale):
    with pytest.raises(ValueError, match="Unsupported locale"):
        Faker(locale).add_provider(ReviewProvider)


def locale_of(fake):
    return next(p.provider_locale for p in fake.get_providers() if isinstance(p, ReviewProvider))


@pytest.mark.parametrize("locale, used", [("fr_CA", "fr_FR"), ("en_GB", "en_US"), ("en_AU", "en_US"), (None, "en_US")])
def test_regional_variants_and_default(locale, used):
    fake = Faker(locale)
    fake.add_provider(ReviewProvider)
    assert locale_of(fake) == used


def test_detailed_reviews():
    fake = Faker("en_US")
    fake.add_provider(ReviewProvider)
    fake.seed_instance(1)
    assert fake.all_lengths() == list(LENGTHS)
    reviews = fake.reviews(300, length="detailed")
    assert {review["topic"] for review in reviews} == set(topics_of(fake))
    for review in reviews:
        assert 90 <= len(review["text"].split()) <= 200
        sentences = re.split(r"(?<=[.!?])\s+", review["text"])
        assert len(sentences) == len(set(sentences))


def test_several_locales():
    fake = Faker(["fr_FR", "en_US"])
    ReviewProvider.register(fake)
    assert locale_of(fake["fr_FR"]) == "fr_FR" and locale_of(fake["en_US"]) == "en_US"
    assert fake["en_US"].review()["text"]


def test_english_contrasts_keep_the_capital_of_i():
    fake = Faker("en_US")
    fake.add_provider(ReviewProvider)
    fake.seed_instance(1)
    text = " ".join(review["text"] for review in fake.reviews(600, rating=3, length="medium"))
    assert re.search(r"(However|Sadly|That said|Unfortunately), I\b", text)
    assert not re.search(r"\bi\b", text)


def test_iter_reviews_repeats_rather_than_failing(fake):
    options = {"topic": "game", "length": "short", "rating": 1}
    reviews = list(fake.iter_reviews(2000, **options))
    assert len(reviews) == 2000 and len({review["text"] for review in reviews}) < 2000
    assert {(review["topic"], review["rating"]) for review in reviews} == {("game", 1)}


def test_iter_reviews_checks_its_options_at_once(fake):
    with pytest.raises(ValueError, match="rating"):
        fake.iter_reviews(5, rating=9)


def test_command_line(capsys):
    main(["-n", "2", "--rating", "2", "--json"])
    assert [review["rating"] for review in json.loads(capsys.readouterr().out)] == [2, 2]


def test_command_line_reports_invalid_options(capsys):
    with pytest.raises(SystemExit):
        main(["--genre", "x"])
    assert "genre must be one of" in capsys.readouterr().err


def test_lists_are_the_accepted_values(fake):
    assert fake.all_topics() == topics_of(fake)
    usual = ["short", "medium", "long"]
    assert fake.all_lengths("game") in (usual, [*usual, "detailed"])
    assert fake.all_genres("game") == sorted(KINDS["game"])
    assert set(fake.all_genres()) == {genre for topic in topics_of(fake) for genre in KINDS[topic]}
    for genre in fake.all_genres():
        subjects = set(fake.all_subjects(genre=genre))
        assert {review["subject"] for review in fake.reviews(50, genre=genre)} <= subjects <= set(fake.all_subjects())


def test_lists_refuse_unknown_values(fake):
    with pytest.raises(ValueError, match="topic must be"):
        fake.all_genres("x")
    with pytest.raises(ValueError, match="genre must be"):
        fake.all_subjects(genre="x")


def test_command_line_list(capsys):
    main(["--list", "genres", "--topic", "game"])
    assert capsys.readouterr().out.split() == sorted(KINDS["game"])


def test_export_fields_are_those_of_a_review(fake):
    assert tuple(fake.review()) == FIELDS


def test_command_line_writes_files(tmp_path, capsys):
    main(["-n", "4", "--length", "long", "-o", str(tmp_path / "a.csv")])
    main(["-n", "4", "-o", str(tmp_path / "a.json")])
    assert (tmp_path / "a.csv").read_bytes().startswith(b"\xef\xbb\xbf")
    with open(tmp_path / "a.csv", encoding="utf-8-sig", newline="") as file:
        assert len(list(csv.DictReader(file))) == 4
    assert len(json.loads((tmp_path / "a.json").read_text(encoding="utf-8"))) == 4


def test_csv_records_fit_on_one_line(tmp_path):
    """The paragraphs of a text become spaces: the file holds no empty line."""
    fake = Faker("en_US")
    fake.add_provider(ReviewProvider)
    fake.seed_instance(42)
    path = tmp_path / "reviews.csv"
    write_file(path, fake.iter_reviews(50, length="detailed"), "csv")
    assert len(path.read_text(encoding="utf-8-sig").splitlines()) == 51  # the header, then 50 reviews
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == 50 and all("\n" not in row["text"] for row in rows)


def test_a_seed_gives_the_same_texts_on_windows(monkeypatch):
    """There, Faker draws its dates with ``randint()``, which may take more than one random number."""

    def reviews():
        fake = Faker("en_US")
        fake.add_provider(ReviewProvider)
        fake.seed_instance(2026)
        return [review["text"] for review in fake.reviews(50)]

    expected = reviews()
    monkeypatch.setattr(
        "faker.providers.date_time.Provider._rand_seconds",
        lambda self, start, end: self.generator.random.randint(int(start), int(end)),
    )
    assert reviews() == expected
