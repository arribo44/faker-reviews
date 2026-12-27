"""Write 50 reviews of each topic to proofread: python examples/make_samples.py"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from faker import Faker  # noqa: E402

from faker_reviews import ReviewProvider  # noqa: E402

FILES = {
    ("fr_FR", "game", None): ("avis_jeux_fr.md", "50 avis de jeux"),
    ("fr_FR", "movie", None): ("avis_films_fr.md", "50 avis de films"),
    ("fr_FR", "book", None): ("avis_livres_fr.md", "50 avis de livres"),
    ("en_US", "game", None): ("game_reviews_en.md", "50 game reviews"),
    ("fr_FR", "movie", "detailed"): ("avis_films_detailles_fr.md", "50 avis de films détaillés"),
    ("en_US", "movie", None): ("movie_reviews_en.md", "50 movie reviews"),
    ("en_US", "book", None): ("book_reviews_en.md", "50 book reviews"),
    ("en_US", "movie", "detailed"): ("movie_reviews_detailed_en.md", "50 detailed movie reviews"),
    ("en_US", "book", "detailed"): ("book_reviews_detailed_en.md", "50 detailed book reviews"),
    ("fr_FR", "game", "detailed"): ("avis_jeux_detailles_fr.md", "50 avis détaillés de jeux vidéo"),
    ("fr_FR", "book", "detailed"): ("avis_livres_detailles_fr.md", "50 avis détaillés de livres"),
    ("en_US", "game", "detailed"): ("game_reviews_detailed_en.md", "50 detailed game reviews"),
    ("fr_FR", "series", None): ("avis_series_fr.md", "50 avis de séries"),
    ("fr_FR", "series", "detailed"): ("avis_series_detailles_fr.md", "50 avis détaillés de séries"),
    ("en_US", "series", None): ("series_reviews_en.md", "50 TV series reviews"),
    ("en_US", "series", "detailed"): ("series_reviews_detailed_en.md", "50 detailed TV series reviews"),
    ("fr_FR", "instrument", None): ("avis_instruments_fr.md", "50 avis d'instruments de musique"),
    ("fr_FR", "instrument", "detailed"): (
        "avis_instruments_detailles_fr.md",
        "50 avis détaillés d'instruments de musique",
    ),
    ("en_US", "instrument", None): ("instrument_reviews_en.md", "50 musical instrument reviews"),
    ("en_US", "instrument", "detailed"): (
        "instrument_reviews_detailed_en.md",
        "50 detailed musical instrument reviews",
    ),
    ("fr_FR", "music", None): ("avis_musique_fr.md", "50 avis de musique"),
    ("fr_FR", "music", "detailed"): ("avis_musique_detailles_fr.md", "50 avis détaillés de musique"),
    ("en_US", "music", None): ("music_reviews_en.md", "50 music reviews"),
    ("en_US", "music", "detailed"): ("music_reviews_detailed_en.md", "50 detailed music reviews"),
    ("fr_FR", "restaurant", None): ("avis_restaurants_fr.md", "50 avis de restaurants"),
    ("fr_FR", "restaurant", "detailed"): ("avis_restaurants_detailles_fr.md", "50 avis détaillés de restaurants"),
    ("en_US", "restaurant", None): ("restaurant_reviews_en.md", "50 restaurant reviews"),
    ("en_US", "restaurant", "detailed"): ("restaurant_reviews_detailed_en.md", "50 detailed restaurant reviews"),
    ("fr_FR", "wine", None): ("avis_vins_fr.md", "50 avis de vins"),
    ("fr_FR", "wine", "detailed"): ("avis_vins_detailles_fr.md", "50 avis détaillés de vins"),
    ("fr_FR", "whisky", None): ("avis_whiskies_fr.md", "50 avis de whiskies"),
    ("fr_FR", "whisky", "detailed"): ("avis_whiskies_detailles_fr.md", "50 avis détaillés de whiskies"),
    ("en_US", "whisky", None): ("whisky_reviews_en.md", "50 whisky reviews"),
    ("en_US", "whisky", "detailed"): ("whisky_reviews_detailed_en.md", "50 detailed whisky reviews"),
    ("fr_FR", "hotel", None): ("avis_hotels_fr.md", "50 avis d'hôtels"),
    ("fr_FR", "hotel", "detailed"): ("avis_hotels_detailles_fr.md", "50 avis détaillés d'hôtels"),
    ("en_US", "hotel", None): ("hotel_reviews_en.md", "50 hotel reviews"),
    ("en_US", "hotel", "detailed"): ("hotel_reviews_detailed_en.md", "50 detailed hotel reviews"),
    ("en_US", "wine", None): ("wine_reviews_en.md", "50 wine reviews"),
    ("en_US", "wine", "detailed"): ("wine_reviews_detailed_en.md", "50 detailed wine reviews"),
}

for (locale, topic, length), (name, title) in FILES.items():
    votes = "votes utiles : " if locale == "fr_FR" else "helpful votes: "
    fake = Faker(locale)
    fake.add_provider(ReviewProvider)
    fake.seed_instance(2026)
    lines = [f"# {title} ({locale})", ""]
    for i, r in enumerate(fake.reviews(50, topic=topic, length=length), 1):
        stars = "★" * r["rating"] + "☆" * (5 - r["rating"])
        lines += [f"## {i}. {r['subject']} {stars}", "", f"**{r['title']}**", "", r["text"], ""]
        lines += [f"*{r['author']}, {r['date']}, {votes}{r['helpful_votes']}*", ""]
    (ROOT / "examples" / name).write_text("\n".join(lines), encoding="utf-8")
