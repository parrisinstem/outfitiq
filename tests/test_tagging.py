"""Checks on photo preparation, saving and scoring. No Claude calls."""

import base64
import io
import json

import pytest
from PIL import Image
from pydantic import ValidationError

from outfitiq.evals import Label, by_photo, load_labels, mistakes, summarise
from outfitiq.review import ReviewItem, load_review, save_review
from outfitiq.tagging import (
    DEFAULT_PROMPT,
    LONGEST_SIDE,
    ItemTags,
    Section,
    prepare_photo,
    prompt_versions,
)
from outfitiq.wardrobe import Wardrobe, add_item, load_wardrobe, save_wardrobe


def tags(**changes):
    details = {
        "section": "hijabs",
        "name": "Sage chiffon hijab",
        "colour": "sage",
        "texture": "chiffon",
        "occasions": ["work", "dinner"],
        "seasons": ["all"],
    }
    return ItemTags(**(details | changes))


@pytest.mark.parametrize("kind", ["jpg", "heic", "png"])
def test_photos_are_shrunk_turned_upright_and_stripped(tmp_path, kind):
    path = tmp_path / f"coat.{kind}"
    exif = Image.Exif()
    exif[0x0110] = "My phone"
    exif.get_ifd(0x8825)[1] = "N"  # location
    Image.new("RGB", (3000, 1500), "navy").save(path, exif=exif)

    sent = Image.open(io.BytesIO(base64.b64decode(prepare_photo(path))))

    assert sent.format == "JPEG"
    assert sent.size == (LONGEST_SIDE, LONGEST_SIDE // 2)
    assert not sent.getexif()


def test_a_sideways_photo_is_turned_upright(tmp_path):
    path = tmp_path / "coat.jpg"
    exif = Image.Exif()
    exif[0x0112] = 6  # "rotate me a quarter turn"
    Image.new("RGB", (200, 100)).save(path, exif=exif)
    sent = Image.open(io.BytesIO(base64.b64decode(prepare_photo(path))))
    assert sent.size == (100, 200)


def test_sections_match_the_wardrobe():
    assert list(Section.__args__) == list(Wardrobe.model_fields)


def test_the_default_prompt_exists():
    assert DEFAULT_PROMPT in prompt_versions()


def test_a_colour_off_the_list_is_rejected():
    with pytest.raises(ValidationError):
        tags(colour="seafoam mist")


def test_a_tagged_item_can_be_added_saved_and_loaded_again(tmp_path):
    before = load_wardrobe()
    after = add_item(before, "hijabs", tags().item_details())
    path = tmp_path / "wardrobe.json"
    save_wardrobe(after, path)
    assert load_wardrobe(path) == after
    assert len(after.all_items()) == len(before.all_items()) + 1
    assert after.hijabs[-1].texture == "chiffon"


def test_scoring_matches_items_whatever_their_order():
    labels = [
        Label(photo="a.jpg", section="hijabs", colour="sage", texture="satin"),
        Label(photo="a.jpg", section="tops", colour="red"),
        Label(photo="a.jpg", section="tops", colour="white"),
        Label(photo="a.jpg", section="jeans", colour="blue"),
    ]
    items = [
        tags(section="tops", name="White shirt", colour="white", texture=None),
        tags(section="tops", name="Pink top", colour="pink", texture=None),
        tags(section="shoes", name="Black boots", colour="black", texture=None),
        tags(),
    ]

    assert mistakes(labels, items) == [
        "Sage chiffon hijab: texture should be satin, got chiffon",
        "Pink top: colour should be red, got pink",
        "missed the blue item in jeans",
        "not in your labels: Black boots (shoes)",
    ]
    assert summarise([(labels, items)]) == {
        "real": (3, 4),
        "found": (3, 4),
        "colour": (2, 3),
        "texture": (0, 1),
    }


def test_labels_for_one_photo_are_grouped():
    rows = [("a.jpg", "tops"), ("b.jpg", "coats"), ("a.jpg", "jeans")]
    labels = [Label(photo=photo, section=section, colour="blue") for photo, section in rows]
    assert [len(group) for group in by_photo(labels).values()] == [2, 1]


def test_a_review_file_survives_saving_and_puts_repeats_together(tmp_path):
    path = tmp_path / "review.json"
    jeans = {"section": "jeans", "colour": "blue", "texture": None}
    items = [
        ReviewItem(photo="a.jpg", **tags(**jeans).model_dump()),
        ReviewItem(photo="a.jpg", **tags().model_dump()),
        ReviewItem(photo="b.jpg", **tags(**jeans).model_dump()),
    ]
    save_review(items, path)
    assert load_review(path) == [items[1], items[0], items[2]]
    assert "photo" not in items[0].item_details()


def test_a_hijab_label_needs_a_texture():
    with pytest.raises(ValidationError, match="needs a texture"):
        Label(photo="a.jpg", section="hijabs", colour="sage")


def test_a_label_without_its_photo_is_reported(tmp_path):
    path = tmp_path / "labels.json"
    path.write_text(json.dumps([{"photo": "gone.jpg", "section": "coats", "colour": "camel"}]))
    with pytest.raises(FileNotFoundError, match="gone.jpg"):
        load_labels(path)
