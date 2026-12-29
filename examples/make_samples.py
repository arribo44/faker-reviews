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
    ("fr_FR", "clothing", None): ("avis_vetements_fr.md", "50 avis de vêtements"),
    ("fr_FR", "clothing", "detailed"): ("avis_vetements_detailles_fr.md", "50 avis détaillés de vêtements"),
    ("en_US", "clothing", None): ("clothing_reviews_en.md", "50 clothing reviews"),
    ("en_US", "clothing", "detailed"): ("clothing_reviews_detailed_en.md", "50 detailed clothing reviews"),
    ("fr_FR", "beauty", None): ("avis_beaute_fr.md", "50 avis de produits de beauté"),
    ("fr_FR", "beauty", "detailed"): ("avis_beaute_detailles_fr.md", "50 avis détaillés de produits de beauté"),
    ("en_US", "beauty", None): ("beauty_reviews_en.md", "50 beauty product reviews"),
    ("en_US", "beauty", "detailed"): ("beauty_reviews_detailed_en.md", "50 detailed beauty product reviews"),
    ("fr_FR", "furniture", None): ("avis_meubles_fr.md", "50 avis de meubles"),
    ("fr_FR", "furniture", "detailed"): ("avis_meubles_detailles_fr.md", "50 avis détaillés de meubles"),
    ("en_US", "furniture", None): ("furniture_reviews_en.md", "50 furniture reviews"),
    ("en_US", "furniture", "detailed"): ("furniture_reviews_detailed_en.md", "50 detailed furniture reviews"),
    ("fr_FR", "grocery", None): ("avis_epicerie_fr.md", "50 avis d'épicerie"),
    ("fr_FR", "grocery", "detailed"): ("avis_epicerie_detailles_fr.md", "50 avis détaillés d'épicerie"),
    ("en_US", "grocery", None): ("grocery_reviews_en.md", "50 grocery reviews"),
    ("en_US", "grocery", "detailed"): ("grocery_reviews_detailed_en.md", "50 detailed grocery reviews"),
    ("fr_FR", "app", None): ("avis_applications_fr.md", "50 avis d'applications mobiles"),
    ("fr_FR", "app", "detailed"): ("avis_applications_detailles_fr.md", "50 avis détaillés d'applications mobiles"),
    ("en_US", "app", None): ("app_reviews_en.md", "50 mobile app reviews"),
    ("en_US", "app", "detailed"): ("app_reviews_detailed_en.md", "50 detailed mobile app reviews"),
    ("fr_FR", "toy", None): ("avis_jouets_fr.md", "50 avis de jouets"),
    ("fr_FR", "toy", "detailed"): ("avis_jouets_detailles_fr.md", "50 avis détaillés de jouets"),
    ("en_US", "toy", None): ("toy_reviews_en.md", "50 toy reviews"),
    ("en_US", "toy", "detailed"): ("toy_reviews_detailed_en.md", "50 detailed toy reviews"),
    ("fr_FR", "sport", None): ("avis_sport_fr.md", "50 avis de matériel de sport"),
    ("fr_FR", "sport", "detailed"): ("avis_sport_detailles_fr.md", "50 avis détaillés de matériel de sport"),
    ("en_US", "sport", None): ("sport_reviews_en.md", "50 sports gear reviews"),
    ("en_US", "sport", "detailed"): ("sport_reviews_detailed_en.md", "50 detailed sports gear reviews"),
    ("fr_FR", "car", None): ("avis_auto_fr.md", "50 avis d'accessoires auto"),
    ("fr_FR", "car", "detailed"): ("avis_auto_detailles_fr.md", "50 avis détaillés d'accessoires auto"),
    ("en_US", "car", None): ("car_reviews_en.md", "50 car accessory reviews"),
    ("en_US", "car", "detailed"): ("car_reviews_detailed_en.md", "50 detailed car accessory reviews"),
    ("fr_FR", "office", None): ("avis_bureau_fr.md", "50 avis de fournitures de bureau"),
    ("fr_FR", "office", "detailed"): ("avis_bureau_detailles_fr.md", "50 avis détaillés de fournitures de bureau"),
    ("en_US", "office", None): ("office_reviews_en.md", "50 office supply reviews"),
    ("en_US", "office", "detailed"): ("office_reviews_detailed_en.md", "50 detailed office supply reviews"),
    ("fr_FR", "tool", None): ("avis_outils_fr.md", "50 avis d'outils"),
    ("fr_FR", "tool", "detailed"): ("avis_outils_detailles_fr.md", "50 avis détaillés d'outils"),
    ("en_US", "tool", None): ("tool_reviews_en.md", "50 tool reviews"),
    ("en_US", "tool", "detailed"): ("tool_reviews_detailed_en.md", "50 detailed tool reviews"),
    ("fr_FR", "software", None): ("avis_logiciels_fr.md", "50 avis de logiciels"),
    ("fr_FR", "software", "detailed"): ("avis_logiciels_detailles_fr.md", "50 avis détaillés de logiciels"),
    ("en_US", "software", None): ("software_reviews_en.md", "50 software reviews"),
    ("en_US", "software", "detailed"): ("software_reviews_detailed_en.md", "50 detailed software reviews"),
    ("fr_FR", "airline", None): ("avis_compagnies_aeriennes_fr.md", "50 avis de compagnies aériennes"),
    ("fr_FR", "airline", "detailed"): (
        "avis_compagnies_aeriennes_detailles_fr.md",
        "50 avis détaillés de compagnies aériennes",
    ),
    ("en_US", "airline", None): ("airline_reviews_en.md", "50 airline reviews"),
    ("en_US", "airline", "detailed"): ("airline_reviews_detailed_en.md", "50 detailed airline reviews"),
    ("fr_FR", "course", None): ("avis_cours_fr.md", "50 avis de cours en ligne"),
    ("fr_FR", "course", "detailed"): ("avis_cours_detailles_fr.md", "50 avis détaillés de cours en ligne"),
    ("en_US", "course", None): ("course_reviews_en.md", "50 online course reviews"),
    ("en_US", "course", "detailed"): ("course_reviews_detailed_en.md", "50 detailed online course reviews"),
    ("fr_FR", "employee", None): ("avis_employes_fr.md", "50 avis d'employés par leur manager"),
    ("fr_FR", "employee", "detailed"): (
        "avis_employes_detailles_fr.md",
        "50 avis détaillés d'employés par leur manager",
    ),
    ("en_US", "employee", None): ("employee_reviews_en.md", "50 employee reviews"),
    ("en_US", "employee", "detailed"): ("employee_reviews_detailed_en.md", "50 detailed employee reviews"),
    ("fr_FR", "public_service", None): ("avis_services_publics_fr.md", "50 avis de services publics"),
    ("fr_FR", "public_service", "detailed"): (
        "avis_services_publics_detailles_fr.md",
        "50 avis détaillés de services publics",
    ),
    ("en_US", "public_service", None): ("public_service_reviews_en.md", "50 public service reviews"),
    ("en_US", "public_service", "detailed"): (
        "public_service_reviews_detailed_en.md",
        "50 detailed public service reviews",
    ),
    ("fr_FR", "phone_support", None): ("avis_support_telephonique_fr.md", "50 avis de support téléphonique"),
    ("fr_FR", "phone_support", "detailed"): (
        "avis_support_telephonique_detailles_fr.md",
        "50 avis détaillés de support téléphonique",
    ),
    ("en_US", "phone_support", None): ("phone_support_reviews_en.md", "50 phone support reviews"),
    ("en_US", "phone_support", "detailed"): (
        "phone_support_reviews_detailed_en.md",
        "50 detailed phone support reviews",
    ),
    ("fr_FR", "electronics", None): ("avis_electronique_fr.md", "50 avis d'électronique"),
    ("fr_FR", "electronics", "detailed"): ("avis_electronique_detailles_fr.md", "50 avis détaillés d'électronique"),
    ("en_US", "electronics", None): ("electronics_reviews_en.md", "50 electronics reviews"),
    ("en_US", "electronics", "detailed"): ("electronics_reviews_detailed_en.md", "50 detailed electronics reviews"),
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
