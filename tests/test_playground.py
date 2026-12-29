"""The local playground (``playground/app.py``): its answers, the code it shows, its HTTP API."""

import csv
import importlib.util
import io
import json
import re
import threading
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("playground_app", ROOT / "playground" / "app.py")
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def test_the_code_shown_gives_the_same_reviews():
    result = app.generate({"count": "5", "genre": "rpg", "rating": "4", "subject": "L'Île", "seed": ""})
    scope = {}
    exec(result["code"], scope)
    assert scope["reviews"] == result["reviews"] == json.loads(result["json"])


def test_csv_holds_every_review():
    result = app.generate({"count": 30, "length": "long"})
    rows = list(csv.DictReader(io.StringIO(result["csv"])))
    assert [row["text"] for row in rows] == [review["text"] for review in result["reviews"]]


def test_the_page_is_fully_translated():
    page = (ROOT / "playground" / "index.html").read_text(encoding="utf-8")
    texts = page[page.index("const TEXTS = {") : page.index("const messages")]
    french, english = texts.split("\n  en: {")
    keys = [re.findall(r"(?:^|[{,] ?)\s*(\w+): ", part.split("fr: {")[-1], re.MULTILINE) for part in (french, english)]
    assert keys[0] == keys[1]
    used = re.findall(r'data-(?:text|placeholder|label)="(\w+)"', page) + re.findall(r"\bt\.(\w+)", page)
    assert used and set(used) <= set(keys[0])
    choices = app.page_options()["locales"].values()
    names = {name for topics in choices for topic, details in topics.items() for name in (topic, *details["genres"])}
    assert names <= set(keys[0])


SAMPLES = {
    ("fr_FR", "game"): "avis_jeux_fr.md",
    ("fr_FR", "movie"): "avis_films_fr.md",
    ("fr_FR", "book"): "avis_livres_fr.md",
    ("en_US", "game"): "game_reviews_en.md",
    ("fr_FR", "movie", "detailed"): "avis_films_detailles_fr.md",
    ("en_US", "movie"): "movie_reviews_en.md",
    ("en_US", "book"): "book_reviews_en.md",
    ("en_US", "movie", "detailed"): "movie_reviews_detailed_en.md",
    ("en_US", "book", "detailed"): "book_reviews_detailed_en.md",
    ("en_US", "game", "detailed"): "game_reviews_detailed_en.md",
    ("fr_FR", "game", "detailed"): "avis_jeux_detailles_fr.md",
    ("fr_FR", "book", "detailed"): "avis_livres_detailles_fr.md",
    ("fr_FR", "series"): "avis_series_fr.md",
    ("fr_FR", "series", "detailed"): "avis_series_detailles_fr.md",
    ("en_US", "series"): "series_reviews_en.md",
    ("en_US", "series", "detailed"): "series_reviews_detailed_en.md",
    ("fr_FR", "clothing"): "avis_vetements_fr.md",
    ("fr_FR", "clothing", "detailed"): "avis_vetements_detailles_fr.md",
    ("en_US", "clothing"): "clothing_reviews_en.md",
    ("en_US", "clothing", "detailed"): "clothing_reviews_detailed_en.md",
    ("fr_FR", "beauty"): "avis_beaute_fr.md",
    ("fr_FR", "beauty", "detailed"): "avis_beaute_detailles_fr.md",
    ("en_US", "beauty"): "beauty_reviews_en.md",
    ("en_US", "beauty", "detailed"): "beauty_reviews_detailed_en.md",
    ("fr_FR", "furniture"): "avis_meubles_fr.md",
    ("fr_FR", "furniture", "detailed"): "avis_meubles_detailles_fr.md",
    ("en_US", "furniture"): "furniture_reviews_en.md",
    ("en_US", "furniture", "detailed"): "furniture_reviews_detailed_en.md",
    ("fr_FR", "grocery"): "avis_epicerie_fr.md",
    ("fr_FR", "grocery", "detailed"): "avis_epicerie_detailles_fr.md",
    ("en_US", "grocery"): "grocery_reviews_en.md",
    ("en_US", "grocery", "detailed"): "grocery_reviews_detailed_en.md",
    ("fr_FR", "app"): "avis_applications_fr.md",
    ("fr_FR", "app", "detailed"): "avis_applications_detailles_fr.md",
    ("en_US", "app"): "app_reviews_en.md",
    ("en_US", "app", "detailed"): "app_reviews_detailed_en.md",
    ("fr_FR", "toy"): "avis_jouets_fr.md",
    ("fr_FR", "toy", "detailed"): "avis_jouets_detailles_fr.md",
    ("en_US", "toy"): "toy_reviews_en.md",
    ("en_US", "toy", "detailed"): "toy_reviews_detailed_en.md",
    ("fr_FR", "sport"): "avis_sport_fr.md",
    ("fr_FR", "sport", "detailed"): "avis_sport_detailles_fr.md",
    ("en_US", "sport"): "sport_reviews_en.md",
    ("en_US", "sport", "detailed"): "sport_reviews_detailed_en.md",
    ("fr_FR", "car"): "avis_auto_fr.md",
    ("fr_FR", "car", "detailed"): "avis_auto_detailles_fr.md",
    ("en_US", "car"): "car_reviews_en.md",
    ("en_US", "car", "detailed"): "car_reviews_detailed_en.md",
    ("fr_FR", "office"): "avis_bureau_fr.md",
    ("fr_FR", "office", "detailed"): "avis_bureau_detailles_fr.md",
    ("en_US", "office"): "office_reviews_en.md",
    ("en_US", "office", "detailed"): "office_reviews_detailed_en.md",
    ("fr_FR", "tool"): "avis_outils_fr.md",
    ("fr_FR", "tool", "detailed"): "avis_outils_detailles_fr.md",
    ("en_US", "tool"): "tool_reviews_en.md",
    ("en_US", "tool", "detailed"): "tool_reviews_detailed_en.md",
    ("fr_FR", "software"): "avis_logiciels_fr.md",
    ("fr_FR", "software", "detailed"): "avis_logiciels_detailles_fr.md",
    ("en_US", "software"): "software_reviews_en.md",
    ("en_US", "software", "detailed"): "software_reviews_detailed_en.md",
    ("fr_FR", "airline"): "avis_compagnies_aeriennes_fr.md",
    ("fr_FR", "airline", "detailed"): "avis_compagnies_aeriennes_detailles_fr.md",
    ("en_US", "airline"): "airline_reviews_en.md",
    ("en_US", "airline", "detailed"): "airline_reviews_detailed_en.md",
    ("fr_FR", "course"): "avis_cours_fr.md",
    ("fr_FR", "course", "detailed"): "avis_cours_detailles_fr.md",
    ("en_US", "course"): "course_reviews_en.md",
    ("en_US", "course", "detailed"): "course_reviews_detailed_en.md",
    ("fr_FR", "employee"): "avis_employes_fr.md",
    ("fr_FR", "employee", "detailed"): "avis_employes_detailles_fr.md",
    ("en_US", "employee"): "employee_reviews_en.md",
    ("en_US", "employee", "detailed"): "employee_reviews_detailed_en.md",
    ("fr_FR", "public_service"): "avis_services_publics_fr.md",
    ("fr_FR", "public_service", "detailed"): "avis_services_publics_detailles_fr.md",
    ("en_US", "public_service"): "public_service_reviews_en.md",
    ("en_US", "public_service", "detailed"): "public_service_reviews_detailed_en.md",
    ("fr_FR", "phone_support"): "avis_support_telephonique_fr.md",
    ("fr_FR", "phone_support", "detailed"): "avis_support_telephonique_detailles_fr.md",
    ("en_US", "phone_support"): "phone_support_reviews_en.md",
    ("en_US", "phone_support", "detailed"): "phone_support_reviews_detailed_en.md",
    ("fr_FR", "electronics"): "avis_electronique_fr.md",
    ("fr_FR", "electronics", "detailed"): "avis_electronique_detailles_fr.md",
    ("en_US", "electronics"): "electronics_reviews_en.md",
    ("en_US", "electronics", "detailed"): "electronics_reviews_detailed_en.md",
    ("fr_FR", "instrument"): "avis_instruments_fr.md",
    ("fr_FR", "instrument", "detailed"): "avis_instruments_detailles_fr.md",
    ("en_US", "instrument"): "instrument_reviews_en.md",
    ("en_US", "instrument", "detailed"): "instrument_reviews_detailed_en.md",
    ("fr_FR", "music"): "avis_musique_fr.md",
    ("fr_FR", "music", "detailed"): "avis_musique_detailles_fr.md",
    ("en_US", "music"): "music_reviews_en.md",
    ("en_US", "music", "detailed"): "music_reviews_detailed_en.md",
    ("fr_FR", "restaurant"): "avis_restaurants_fr.md",
    ("fr_FR", "restaurant", "detailed"): "avis_restaurants_detailles_fr.md",
    ("en_US", "restaurant"): "restaurant_reviews_en.md",
    ("en_US", "restaurant", "detailed"): "restaurant_reviews_detailed_en.md",
    ("fr_FR", "wine"): "avis_vins_fr.md",
    ("fr_FR", "wine", "detailed"): "avis_vins_detailles_fr.md",
    ("fr_FR", "whisky"): "avis_whiskies_fr.md",
    ("fr_FR", "whisky", "detailed"): "avis_whiskies_detailles_fr.md",
    ("en_US", "whisky"): "whisky_reviews_en.md",
    ("en_US", "whisky", "detailed"): "whisky_reviews_detailed_en.md",
    ("fr_FR", "hotel"): "avis_hotels_fr.md",
    ("fr_FR", "hotel", "detailed"): "avis_hotels_detailles_fr.md",
    ("en_US", "hotel"): "hotel_reviews_en.md",
    ("en_US", "hotel", "detailed"): "hotel_reviews_detailed_en.md",
    ("en_US", "wine"): "wine_reviews_en.md",
    ("en_US", "wine", "detailed"): "wine_reviews_detailed_en.md",
}


@pytest.mark.parametrize("fields", SAMPLES)
def test_the_samples_button_shows_the_samples_file(fields):
    """The button of the page sends these fields: its numbers must be those of the file."""
    samples = (ROOT / "examples" / SAMPLES[fields]).read_text(encoding="utf-8")
    query = {"count": "50", "seed": "2026", **dict(zip(("locale", "topic", "length"), fields, strict=False))}
    for review in app.generate(query)["reviews"]:
        assert review["text"] in samples


@pytest.mark.parametrize("query", [[], {"count": 0}, {"count": 501}, {"count": "x"}, {"locale": "xx"}, {"genre": "x"}])
def test_invalid_forms_are_refused(query):
    with pytest.raises(ValueError):
        app.generate(query)


@pytest.fixture(scope="module")
def url():
    server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()


def test_http_api(url):
    with urllib.request.urlopen(url + "/") as page:
        assert "Faker Reviews Playground" in page.read().decode()
    with urllib.request.urlopen(url + "/api/options") as answer:
        game = json.load(answer)["locales"]["en_US"]["game"]
        assert "rpg" in game["genres"] and "detailed" in game["lengths"]
    with urllib.request.urlopen(url + "/api/generate", b'{"count": 3}') as answer:
        assert len(json.load(answer)["reviews"]) == 3
    for body in (b"not json", b'{"genre": "x"}'):
        with pytest.raises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(url + "/api/generate", body)
        assert error.value.code == 400


READERS = {
    "csv": lambda text: list(csv.DictReader(io.StringIO(text, newline=""))),
    "json": json.loads,
    "jsonl": lambda text: [json.loads(line) for line in text.splitlines()],
}


@pytest.mark.parametrize("form", app.CHUNKS)
def test_export_gives_what_the_preview_and_the_code_announce(url, form, tmp_path, monkeypatch):
    query = {"count": "1200", "format": form, "locale": "en_US", "topic": "movie", "seed": "7"}
    preview = app.preview(query)
    with urllib.request.urlopen(url + "/api/export?" + urllib.parse.urlencode(query)) as answer:
        assert preview["name"] in answer.headers["Content-Disposition"]
        data = answer.read()
    assert data.startswith(b"\xef\xbb\xbf") == (form == "csv")
    text = data.decode("utf-8-sig")
    records = READERS[form](text)
    assert len(records) == 1200
    assert READERS[form](preview["head"]) == records[:5]
    assert abs(len(data) / preview["bytes"] - 1) < 0.15
    monkeypatch.chdir(tmp_path)
    exec(preview["code"], {})
    assert (tmp_path / preview["name"]).read_bytes() == data


@pytest.mark.parametrize(
    "query", [{"count": 0}, {"count": 1_000_001}, {"format": "xml"}, {"genre": "x"}, {"locale": "x"}]
)
def test_invalid_exports_are_refused(url, query):
    with pytest.raises(urllib.error.HTTPError) as error:
        urllib.request.urlopen(url + "/api/export?" + urllib.parse.urlencode({"count": 5, "format": "csv", **query}))
    assert error.value.code == 400
