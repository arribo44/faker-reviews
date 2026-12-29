# Faker Reviews Provider

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://opensource.org/licenses/MIT)

**A custom [Faker](https://faker.readthedocs.io/) provider that writes believable reviews, for mockups and demos where *Lorem ipsum* looks empty.**
Every review is *coherent*: its rating, title and text agree, a sentence about boss fights never lands in a puzzle game, and a review does not praise and criticize the same thing.

> **Status**: early development, not on PyPI yet. Games, movies, TV series, music albums, musical instruments, electronics, clothes and shoes, beauty products, furniture, groceries, mobile apps, toys, sports gear, car accessories, office supplies, tools, software, airlines, online courses, employee evaluations, public services, phone support lines, books, restaurants, wines, whiskies and hotels, in English (`en_US`) and French (`fr_FR`).

---

## 📦 Installation

```bash
git clone https://github.com/arribo44/faker-reviews.git
cd faker-reviews
pip install -e .
```

**Requirements**: Python 3.10+ and `faker>=20.0.0`. The package ships type hints (`py.typed`).

---

## 🚀 Usage

```python
from faker import Faker
from faker_reviews import ReviewProvider

fake = Faker("fr_FR")  # or "en_US", the default of Faker
fake.add_provider(ReviewProvider)

fake.review()
# {
#     'topic': 'game',
#     'subject': 'Myrhaven',
#     'rating': 2,
#     'title': 'Pas convaincant',
#     'text': "Quel dommage de gâcher une si bonne idée. Même après trois mises à jour, il reste
#              injouable par moments. Les menus sont clairs, c'est toujours ça de pris. Je passe
#              mon tour pour la suite.",
#     'author': 'jpoirier',
#     'date': '2025-06-15',
#     'verified': False,
#     'helpful_votes': 6
# }
```

| Key | Type | Description |
|-----|------|-------------|
| `topic` | `str` | What is reviewed: `"game"`, `"movie"`, `"series"`, `"music"`, `"instrument"`, `"electronics"`, `"clothing"`, `"beauty"`, `"furniture"`, `"grocery"`, `"app"`, `"toy"`, `"sport"`, `"car"`, `"office"`, `"tool"`, `"software"`, `"airline"`, `"course"`, `"employee"`, `"public_service"`, `"phone_support"`, `"book"`, `"restaurant"`, `"wine"`, `"whisky"` or `"hotel"` |
| `subject` | `str` | Name of the reviewed work, invented unless you give one |
| `rating` | `int` | 1 to 5; mostly 4 and 5, like on a real site |
| `title` | `str` | Title of the review |
| `text` | `str` | The review; paragraphs are separated by a blank line |
| `author` | `str` | A pseudonym, or a first name and an initial; the full name of the manager for `employee` |
| `date` | `str` | ISO date within the last two years |
| `verified` | `bool` | Verified purchase (80% of the reviews, never for `employee` and `public_service`) |
| `helpful_votes` | `int` | Often 0, sometimes many, always 0 for `employee` |

### Options

`review()`, `game_review()`, `movie_review()`, `series_review()`, `music_review()`, `instrument_review()`, `electronics_review()`, `clothing_review()`, `beauty_review()`, `furniture_review()`, `grocery_review()`, `app_review()`, `toy_review()`, `sport_review()`, `car_review()`, `office_review()`, `tool_review()`, `software_review()`, `airline_review()`, `course_review()`, `employee_review()`, `public_service_review()`, `phone_support_review()`, `book_review()`, `restaurant_review()`, `wine_review()`, `whisky_review()`, `hotel_review()` and `reviews()` accept the same options:

| Option | Meaning |
|--------|---------|
| `topic` | `"game"`, `"movie"`, `"series"`, `"music"`, `"instrument"`, `"electronics"`, `"clothing"`, `"beauty"`, `"furniture"`, `"grocery"`, `"app"`, `"toy"`, `"sport"`, `"car"`, `"office"`, `"tool"`, `"software"`, `"airline"`, `"course"`, `"employee"`, `"public_service"`, `"phone_support"`, `"book"`, `"restaurant"`, `"wine"`, `"whisky"` or `"hotel"` (only for `review()` and `reviews()`); any of them by default |
| `rating` | 1 to 5; 3 always gives a mixed review, with good and bad points |
| `length` | `"short"` (one sentence, or nearly), `"medium"` (one paragraph), `"long"` (two paragraphs) or `"detailed"` (100 to 200 words, only when asked for) |
| `subject` | your own name instead of an invented one |
| `genre` | depends on the topic, see below |

```python
fake.game_review(rating=5, length="short")
fake.game_review(subject="Mon jeu", genre="puzzle")
fake.movie_review(genre="comedy")
```

| Topic | Genres |
|-------|--------|
| `game` | `rpg`, `action`, `puzzle`, `management`, `platformer`, `horror` |
| `movie` | `thriller`, `comedy`, `drama`, `scifi`, `horror`, `animation`, `action`, `romance`, `historical`, `documentary` |
| `series` | `crime`, `sitcom`, `drama`, `fantasy`, `scifi`, `historical`, `reality`, `animation` |
| `music` | `rock`, `metal`, `pop`, `hiphop`, `electronic`, `jazz`, `classical`, `folk` |
| `instrument` | `guitar`, `ukulele`, `keyboard`, `drums`, `wind`, `violin`, `audio` (microphones, amps, effects), `accessory` |
| `electronics` | `headset`, `speaker`, `laptop`, `camera`, `screen`, `accessory` (chargers, mice, keyboards, hubs) |
| `clothing` | `shirt`, `dress`, `pants`, `coat`, `shoes`, `accessory` |
| `beauty` | `skincare`, `makeup`, `haircare`, `perfume`, `nails`, `appliance` |
| `furniture` | `sofa`, `chair`, `bed`, `table`, `storage`, `mattress` |
| `grocery` | `coffee`, `tea`, `snack`, `candy`, `pantry`, `spice` |
| `app` | `casual`, `productivity`, `photo`, `health`, `social`, `learning` |
| `toy` | `plush`, `building`, `boardgame`, `figure`, `vehicle`, `outdoor` |
| `sport` | `fitness`, `camping`, `cycling`, `racket`, `water`, `team` |
| `car` | `tire`, `lighting`, `cleaning`, `interior`, `part`, `gadget` |
| `office` | `pen`, `paper`, `printer`, `organizer`, `bag`, `adhesive` |
| `tool` | `handtool`, `powertool`, `measuring`, `garden`, `hardware`, `flashlight` |
| `software` | `security`, `finance`, `creative`, `officesuite`, `system`, `educational` |
| `airline` | `lowcost`, `national`, `regional`, `longhaul`, `leisure`, `premium` |
| `course` | `coding`, `datascience`, `entrepreneurship`, `language`, `arts`, `wellness` |
| `employee` | `sales`, `developer`, `support`, `accounting`, `logistics`, `marketing` |
| `public_service` | `identity`, `retirement`, `tax`, `benefits`, `health`, `consulate` |
| `phone_support` | `telecom`, `bank`, `insurance`, `energy`, `delivery`, `tech` |
| `book` | `crime`, `romance`, `fantasy`, `scifi`, `historical`, `literary`, `children`, `cookbook`, `selfhelp`, `biography` |
| `restaurant` | `italian`, `indian`, `japanese`, `french`, `bistro`, `burger`, `cafe`, `bar` |
| `wine` | `red`, `white`, `rose`, `sparkling`, `sweet` |
| `whisky` | `peated`, `sherried`, `light`, `bourbon`, `japanese`, `blend` |
| `hotel` | `city`, `seaside`, `mountain`, `guesthouse`, `budget`, `luxury` |

Give `topic` and `genre` along with your own `subject`: without a topic, your game may be reviewed as a book, and without a genre only the sentences that suit any genre are used, which gives less varied reviews. An invalid option raises a `ValueError`.

### A page of reviews

```python
fake.reviews(12, topic="movie")  # 12 different movies, or almost
fake.reviews(12, subject="Mon jeu", genre="rpg")  # 12 reviews of the same game
```

Prefer `reviews(n)` to `n` calls to `review()`: no text comes twice, and the least used sentences are drawn first. Repetition within a batch of one topic, on average:

| Reviews | Identical sentences | Same turn of phrase, other words |
|---------|---------------------|----------------------------------|
| 12 | 0% | 0% |
| 50 | 0% | 1 to 5% |
| 200 | 17 to 30% | 44 to 51% |

The second column counts the sentences written from an already used template, identical ones included.

When the options leave too few different texts (thousands of short 1-star reviews), a `ValueError` is raised.

### Large volumes

`iter_reviews(n)` takes the options of `reviews()` and gives the reviews one at a time, so that hundreds of thousands of them never sit in memory. A text comes back when no new one is found, instead of a `ValueError`.

```python
from faker_reviews.export import write_file

write_file("reviews.csv", fake.iter_reviews(500_000), "csv")  # or "json", "jsonl"
```

### Listing the possible values

```python
fake.all_topics()  # ['airline', 'app', 'beauty', 'book', 'car', 'clothing', 'course', 'electronics', 'employee', 'furniture', 'game', 'grocery', 'hotel', 'instrument', 'movie', 'music', 'office', 'phone_support', 'public_service', 'restaurant', 'series', 'software', 'sport', 'tool', 'toy', 'whisky', 'wine']
fake.all_genres("game")  # ['action', 'horror', 'management', 'platformer', 'puzzle', 'rpg']
fake.all_lengths("game")  # ['short', 'medium', 'long']
fake.all_subjects(genre="horror")  # every name that can be invented for a genre
```

### Reproducible results

`Faker.seed()` and `fake.seed_instance()` work as usual. Only `date` also depends on the current day. The same seed may give other texts after an update of the package, since sentences are added.

### Locales

Regional variants use the texts of their language: `en_GB`, `en_CA`… those of `en_US`, `fr_CA`, `fr_BE`… those of `fr_FR`. Any other locale raises a `ValueError` in `add_provider()`.

Faker refuses `add_provider()` with several locales, use `register()`:

```python
fake = Faker(["fr_FR", "en_US"])
ReviewProvider.register(fake)
fake["en_US"].review()
```

---

## 💻 Command Line

```bash
python -m faker_reviews -n 5 --rating 2       # or: faker-reviews -n 5 --rating 2
python -m faker_reviews -n 5 --seed 42 --format json
python -m faker_reviews -n 100 -o reviews.csv    # or .json, .jsonl: the format follows the name
python -m faker_reviews --locale en_US           # fr_FR by default
python -m faker_reviews --list genres
python -m faker_reviews --help
```

---

## 🖥️ Playground

A local web page to try the provider without writing code: reviews shown as cards, JSON, CSV or the equivalent Python code. A second tab exports up to a million reviews as CSV, JSON or JSON Lines, with a preview and an estimate of the size and duration. The FR / EN switch at the top right changes the language of the page, not that of the reviews.

```bash
python playground/app.py    # http://127.0.0.1:8001
```

---

## ⚠️ Fair Use

These reviews are test data. Do not publish them as real customer opinions: fake reviews are illegal in many countries. Do not use an `employee` review to assess a real person either. The invented game names were not checked against existing games, nor the albums, instruments, devices, clothes and other products, public services, companies, restaurants, wines, whiskies and hotels against existing ones.

---

## 🛠️ Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
mypy
python examples/make_samples.py    # rewrites the 50 reviews of each topic to proofread
```

```
faker_reviews/
├── __init__.py          # ReviewProvider
├── __main__.py          # command line
├── engine.py            # assembles the sentences, knows nothing about the topics or French
├── export.py            # JSON, JSON Lines and CSV
└── data/
    ├── en_US/           # same files
    └── fr_FR/
        ├── book.json    # names, titles and sentences
        ├── game.json
        └── movie.json
playground/              # local web page
tools/                   # originality check, statistics of real reviews
```

To add sentences, edit the content file. A sentence is a string, or an object restricting its use: `kinds` lists the genres it suits, `except` those it does not, `about` the aspects it already covers, so that no other sentence of the review comes back to them.

```json
{"text": "Les sauts sont d'une précision [exemplaire|parfaite].", "kinds": ["platformer"]}
```

One of the alternatives between brackets is drawn each time. The `pros` and `cons` of an aspect are noun phrases, for the « Les plus : … » lists. `tests/test_content.py` checks most of these rules.

The optional `contexts`, `premises` and `upturns` of a topic make its `"detailed"` reviews possible.

`tools/check_originality.py` compares the English sentences with real reviews that you keep in `DATAS/` (ignored by git; `.txt`, `.csv`, `.tsv`, `.json` or `.jsonl` files, also gzipped), and lists those sharing 8 words in a row.

`tools/analyze_reviews.py DATAS/wines.csv` describes such a file before writing a new topic: columns, ratings, lengths, turns of phrase, typical words of good and bad reviews. It prints statistics only.

Write whole, original sentences (never copied from real reviews), directly in the language rather than translated. In French, avoid any agreement with the reviewer's gender, and `de {subject}` or `que {subject}`, which break before « Le Manoir » or « Archipel ».

---

## 📜 License

MIT License. See [LICENSE](LICENSE) for details.
