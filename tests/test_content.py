"""Rules the content files must follow (see "Development" in the README)."""

import gzip
import importlib.util
import json
import re
import subprocess
import sys
from collections import Counter
from dataclasses import replace
from random import Random

import pytest

from faker_reviews.engine import DATA, Composer, Fragment, expand, load_content

FILES = sorted(DATA.glob("*/*.json"))


def test_detailed_content_is_complete():
    for path in FILES:
        content = load_content(path.parent.name, path.stem)
        assert bool(content.premises) == bool(content.contexts) == bool(content.upturns)
        for kind in (None, *content.kinds) if content.premises else ():
            assert any(fragment.suits(kind) for fragment in content.premises)


def fragments(content):
    for part in (content.titles, content.shorts, content.openings, content.conclusions, content.aspects):
        for key, items in part.items():
            for fragment in items:
                yield key, fragment
    for fragment in (*content.contexts, *content.premises):
        yield None, fragment


@pytest.fixture(params=FILES, ids=lambda path: f"{path.parent.name}-{path.stem}")
def content(request):
    return load_content(request.param.parent.name, request.param.stem)


def test_kinds_exist_and_every_fragment_is_unique(content):
    found = list(fragments(content))
    assert not {kind for _, fragment in found for kind in fragment.kinds | fragment.excluded} - set(content.kinds)
    for part in (content.titles, content.shorts, content.openings, content.conclusions, content.aspects):
        texts = Counter(fragment.text for items in part.values() for fragment in items)
        assert not [text for text, count in texts.items() if count > 1]


def test_no_review_runs_out_of_sentences(content):
    """
    The short text and the opening come right after the title, the conclusion
    comes last: it needs a sentence without a theme, that nothing can use up.
    """
    for kind in (None, *content.kinds):
        for rating, titles in content.titles.items():
            assert any(not item.about and item.suits(kind) for item in content.conclusions[rating]), (rating, kind)
            for title in (title for title in titles if title.suits(kind)):
                for pool in (content.shorts[rating], content.openings[rating]):
                    assert any(item.suits(kind) and title.about.isdisjoint(item.about) for item in pool), (title, kind)


def test_sentences_are_well_formed(content):
    titles = {fragment.text for items in content.titles.values() for fragment in items}
    for key, fragment in fragments(content):
        for text in expand(fragment.text):
            assert not re.search(r"[\[\]|]|  |^ | $|\{(?!subject\})", text), text
            if key in ("pros", "cons"):
                assert text[0].islower() and text[-1].isalpha(), text
            elif fragment.text not in titles:
                assert text[0].isupper() or text[0].isdigit() or text.startswith("{subject}"), text
                assert text[-1] in ".!?", text


def test_french_pitfalls():
    """No elision before the name, no agreement with the gender of the reviewer."""
    elision = re.compile(r"\b(de|que|à|le|ce|si) \{subject\}", re.IGNORECASE)
    gender = re.compile(
        r"\bje (me )?(suis|sens) (\w+ )?(\w+[éi]|déçu|ravi|seul|content|partagé|surpris)\b"
        r"|\bm'(a|ont|avait|avaient) (\w+ )?(touché|ému|bouleversé|surpris|déçu)\b"
        r"|\bm'(a|ont|avait|avaient) (\w+ )?(conquis|marqué|bluffé|laissé|prévenu|gêné)\b",
        re.IGNORECASE,
    )
    allowed = re.compile(r"je me suis (surtout demandé|creusé)", re.IGNORECASE)
    for path in DATA.glob("fr_FR/*.json"):
        for _, fragment in fragments(load_content("fr_FR", path.stem)):
            for text in expand(fragment.text):
                assert not elision.search(text), text
                assert not gender.search(allowed.sub("", text)), text


def test_english_pitfalls():
    """a/an before every alternative, and no French left."""
    vowel = re.compile(r"\ba (?!one|un[ai]|use|eu)[aeiou]|\ban (?!hour|honest)[^aeiou]", re.IGNORECASE)
    for path in DATA.glob("en_US/*.json"):
        for _, fragment in fragments(load_content("en_US", path.stem)):
            for text in expand(fragment.text):
                assert not vowel.search(text), text
                assert not re.search(r"\bthe \{subject\}|[àèùâêîôûç]| [!?:;]", text, re.IGNORECASE), text


def test_originality_checker(tmp_path):
    spec = importlib.util.spec_from_file_location("check", DATA.parents[1] / "tools" / "check_originality.py")
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    review = "Nothing in common.<br /><br />Five stars, and I'd give SIX if I could, really."
    (tmp_path / "1.txt").write_text(review)
    (tmp_path / "2.csv").write_text(f'id;points;review\n1;90;"{review}"\n', encoding="utf-8-sig")
    (tmp_path / "3.jsonl").write_text(json.dumps({"stars": 5, "body": review}) + "\n")
    with gzip.open(tmp_path / "4.json.gz", "wt") as file:
        json.dump([{"stars": 5, "body": review}], file)
    ours = check.package_runs(["movie"], 8)
    seen = check.scan(check.review_files(tmp_path), set(ours), 8)
    assert set(seen.values()) == {4}
    assert {" ".join(run) for run in seen} == {
        "five stars and i'd give six if i",
        "stars and i'd give six if i could",
    }


def test_analysis_tool(tmp_path):
    words = ["dull"] * 10 + ["bright"] * 10
    lines = [f"{80 + i % 20},Wine {i},A {words[i % 20]} wine (really) with cherries." for i in range(80)]
    (tmp_path / "wines.csv").write_text("points,name,description\n" + "\n".join(lines))
    command = [sys.executable, DATA.parents[1] / "tools" / "analyze_reviews.py", tmp_path]
    output = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    assert "text: description | rating: points" in output and "ratings: 80 to 99" in output
    assert re.search(r"worst quarter, typical words: dull", output)
    assert re.search(r"best quarter, typical words: bright", output)


def test_a_topic_has_the_same_kinds_in_every_locale():
    kinds = {}
    for path in FILES:
        kinds.setdefault(path.stem, set()).add(load_content(path.parent.name, path.stem).kinds)
    assert all(len(found) == 1 for found in kinds.values())


def test_context_and_premise_are_optional():
    """Each may leave no compatible sentence for the other."""
    box = (Fragment("About the box.", about=frozenset({"box"})),)
    content = replace(load_content("en_US", "whisky"), contexts=box, premises=box)
    composer = Composer(content, Random(1))
    texts = [composer.write(5, "detailed", "X", None)[1] for _ in range(100)]
    assert max(text.count("About the box.") for text in texts) == 1


def test_files_are_plain_json():
    for path in FILES:
        assert json.loads(path.read_text(encoding="utf-8"))
