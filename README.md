# Faker Reviews Provider

[![PyPI version](https://badge.fury.io/py/faker-reviews.svg)](https://badge.fury.io/py/faker-reviews)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://opensource.org/licenses/MIT)

**A custom [Faker](https://faker.readthedocs.io/) provider that writes believable reviews, for mockups and demos where *Lorem ipsum* looks empty.**
Every review is *coherent*: its rating, title and text agree, a sentence about boss fights never lands in a puzzle game, and a review does not praise and criticize the same thing.

> **Status**: early development (alpha). 27 topics covered, in English (`en_US`) and French (`fr_FR`).

---

## 🌍 Supported Locales

| Locale | Language | Example Review |
|--------|----------|----------------|
| `en_US` | English (US) | "Great game, couldn't put it down!" |
| `fr_FR` | French (France) | "Un vrai coup de cœur, impossible de décrocher." |

> **Regional variants**: `en_GB`, `en_CA`… use `en_US` texts; `fr_CA`, `fr_BE`… use `fr_FR` texts.
> **Default locale**: `en_US` (if no locale is specified).

---

## 📦 Installation

```bash
pip install faker-reviews
```

Or install from the repository:

```bash
cd /path/to/project
git clone https://github.com/arribo44/faker-reviews.git
cd faker-reviews
pip install -e ".[dev]"
```

**Requirements**: Python 3.10+ and `faker>=20.0.0`. The package ships type hints (`py.typed`).

---

## 🚀 Usage

### Basic Setup

```python
from faker import Faker
from faker_reviews import ReviewProvider

# Use default locale (en_US)
fake = Faker()
fake.add_provider(ReviewProvider)

# Or specify a locale
fake_fr = Faker('fr_FR')
fake_fr.add_provider(ReviewProvider)

fake_en = Faker('en_US')
fake_en.add_provider(ReviewProvider)
```

### 📝 One Review

```python
review = fake.review()
# {
#     'topic': 'game',
#     'subject': 'Myrhaven',
#     'rating': 2,
#     'title': 'Pas convaincant',
#     'text': "Quel dommage de gâcher une si bonne idée...",
#     'author': 'jpoirier',
#     'date': '2025-06-15',
#     'verified': False,
#     'helpful_votes': 6
# }
```

| Key | Type | Description |
|-----|------|-------------|
| `topic` | `str` | What is reviewed (see table below) |
| `subject` | `str` | Name of the reviewed work, invented unless you give one |
| `rating` | `int` | 1 to 5; mostly 4 and 5, like on a real site |
| `title` | `str` | Title of the review |
| `text` | `str` | The review; paragraphs are separated by a blank line |
| `author` | `str` | A pseudonym, or a first name and an initial; the full name of the manager for `employee` |
| `date` | `str` | ISO date within the last two years |
| `verified` | `bool` | Verified purchase (80% of the reviews, never for `employee` and `public_service`) |
| `helpful_votes` | `int` | Often 0, sometimes many, always 0 for `employee` |

---

### 🎮 Reviews by Topic

Each topic has its own helper method:

```python
# Entertainment
fake.game_review()       # video game
fake.movie_review()      # movie
fake.series_review()     # TV series
fake.music_review()      # music album
fake.book_review()       # book

# Products & Shopping
fake.electronics_review()  # electronic device
fake.clothing_review()     # clothes and shoes
fake.beauty_review()       # beauty product
fake.furniture_review()    # furniture
fake.grocery_review()      # food and drink
fake.toy_review()          # toy or board game
fake.sport_review()        # sports gear
fake.car_review()          # car accessory
fake.office_review()       # office supply
fake.tool_review()         # tool
fake.software_review()     # software
fake.instrument_review()   # musical instrument

# Services
fake.airline_review()       # airline
fake.course_review()        # online course
fake.employee_review()      # employee (written by a manager)
fake.public_service_review() # public service
fake.phone_support_review()  # phone support line
fake.restaurant_review()     # restaurant, café or bar
fake.hotel_review()          # hotel

# Drinks
fake.wine_review()   # wine
fake.whisky_review() # whisky or bourbon
fake.app_review()    # mobile app
```

---

### ⚙️ Options

All methods accept the same options:

| Option | Meaning |
|--------|---------|
| `topic` | Topic name (only for `review()` and `reviews()`); any of them by default |
| `rating` | 1 to 5; 3 always gives a mixed review, with good and bad points |
| `length` | `"short"` (one sentence), `"medium"` (one paragraph), `"long"` (two paragraphs) or `"detailed"` (100 to 200 words) |
| `subject` | your own name instead of an invented one |
| `genre` | depends on the topic, see table below |

```python
fake.game_review(rating=5, length="short")
fake.game_review(subject="Mon jeu", genre="puzzle")
fake.movie_review(genre="comedy")
fake.book_review(rating=3, length="detailed")
```

---

### 🏷️ Topics & Genres

| Topic | Genres |
|-------|--------|
| `game` | `rpg`, `action`, `puzzle`, `management`, `platformer`, `horror` |
| `movie` | `thriller`, `comedy`, `drama`, `scifi`, `horror`, `animation`, `action`, `romance`, `historical`, `documentary` |
| `series` | `crime`, `sitcom`, `drama`, `fantasy`, `scifi`, `historical`, `reality`, `animation` |
| `music` | `rock`, `metal`, `pop`, `hiphop`, `electronic`, `jazz`, `classical`, `folk` |
| `instrument` | `guitar`, `ukulele`, `keyboard`, `drums`, `wind`, `violin`, `audio`, `accessory` |
| `electronics` | `headset`, `speaker`, `laptop`, `camera`, `screen`, `accessory` |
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

> **Note**: Give `topic` and `genre` along with your own `subject`: without a topic, your game may be reviewed as a book, and without a genre only the sentences that suit any genre are used. An invalid option raises a `ValueError`.

---

### 📄 A Page of Reviews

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

When the options leave too few different texts (thousands of short 1-star reviews), a `ValueError` is raised.

---

### 🌊 Large Volumes

`iter_reviews(n)` gives reviews one at a time, so that hundreds of thousands of them never sit in memory:

```python
from faker_reviews.export import write_file

write_file("reviews.csv", fake.iter_reviews(500_000), "csv")  # or "json", "jsonl"
```

---

### 📋 Listing Possible Values

```python
fake.all_topics()           # all 27 topic names
fake.all_genres("game")     # ['action', 'horror', 'management', 'platformer', 'puzzle', 'rpg']
fake.all_lengths("game")    # ['short', 'medium', 'long', 'detailed']
fake.all_subjects(genre="horror")  # every name that can be invented for a genre
```

---

### 🔒 Reproducible Results

`Faker.seed()` and `fake.seed_instance()` work as usual. Only `date` also depends on the current day.

```python
fake.seed_instance(42)
review1 = fake.review()
fake.seed_instance(42)
review2 = fake.review()
assert review1 == review2  # same seed, same review
```

---

### 🌐 Multiple Locales

Faker refuses `add_provider()` with several locales, use `register()`:

```python
fake = Faker(["fr_FR", "en_US"])
ReviewProvider.register(fake)
fake["en_US"].review()
fake["fr_FR"].review()
```

---

## 💻 Command Line

```bash
# Generate reviews in the terminal
python -m faker_reviews -n 5 --rating 2       # or: faker-reviews -n 5 --rating 2
python -m faker_reviews -n 5 --seed 42 --format json
python -m faker_reviews --locale en_US        # fr_FR by default

# Export to file
python -m faker_reviews -n 100 -o reviews.csv    # or .json, .jsonl

# List possible values
python -m faker_reviews --list topics
python -m faker_reviews --list genres --topic game
python -m faker_reviews --help
```

---

## 🖥️ Playground

A local web page to try the provider without writing code: reviews shown as cards, JSON, CSV or the equivalent Python code. A second tab exports up to a million reviews as CSV, JSON or JSON Lines, with a preview and an estimate of the size and duration.

```bash
python playground/app.py    # http://127.0.0.1:8001
```

The FR / EN switch at the top right changes the language of the page, not that of the reviews.

---

## 🎯 Demo

Run a full demo to see all features:

```bash
python -c "
from faker import Faker
from faker_reviews import ReviewProvider

for locale in ['en_US', 'fr_FR']:
    fake = Faker(locale)
    fake.add_provider(ReviewProvider)
    print(f'\n=== {locale} ===')
    print(f'Topics: {len(fake.all_topics())}')
    review = fake.game_review(rating=5, length='short')
    print(f'Game: {review[\"subject\"]} — {review[\"rating\"]}/5')
    print(f'  {review[\"title\"]}')
"
```

Or generate sample reviews for all topics:

```bash
python examples/make_samples.py    # rewrites the 50 reviews of each topic to proofread
```

---

## ⚠️ Fair Use

These reviews are test data. Do not publish them as real customer opinions: fake reviews are illegal in many countries. Do not use an `employee` review to assess a real person either. The invented game names were not checked against existing games, nor the albums, instruments, devices, clothes and other products, public services, companies, restaurants, wines, whiskies and hotels against existing ones.

---

## 🛠️ Development

```bash
pip install -e ".[dev]"
pytest                          # run all tests
ruff check .                    # lint
mypy                            # type check
python examples/make_samples.py # regenerate example reviews
```

### Project Structure

```
faker_reviews/
├── __init__.py          # ReviewProvider (public API)
├── __main__.py          # command line interface
├── engine.py            # sentence assembly engine (topic-agnostic)
├── export.py            # JSON, JSON Lines and CSV export
└── data/
    ├── en_US/           # 27 topic files (JSON)
    └── fr_FR/           # 27 topic files (JSON)
playground/              # local web page
tools/                   # originality check, statistics of real reviews
tests/                   # pytest test suite
```

### Adding Sentences

Edit the content file (`data/<locale>/<topic>.json`). A sentence is a string, or an object restricting its use:

```json
{"text": "Les sauts sont d'une précision [exemplaire|parfaite].", "kinds": ["platformer"]}
```

- `kinds`: only for these genres
- `except`: for any kind but these
- `about`: aspects it already covers (prevents contradictory sentences)
- `[alt1|alt2]`: one alternative is drawn each time

The optional `contexts`, `premises` and `upturns` of a topic make its `"detailed"` reviews possible.

### Originality Tools

```bash
# Check that no English sentence is copied from real reviews
python tools/check_originality.py

# Analyze a file of real reviews before writing a new topic
python tools/analyze_reviews.py DATAS/wines.csv
```

---

## 🤝 Contributing

Contributions are welcome! Open a PR or issue to suggest improvements, add new topics, add new locales (Spanish, Italian, German are planned), or fix bugs.

---

## 📜 License

MIT License. See [LICENSE](LICENSE) for details.
