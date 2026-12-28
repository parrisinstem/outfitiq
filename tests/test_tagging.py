"""Checks on photo preparation, saving and scoring. No Claude calls."""

import base64
import io
import json

import pytest
from PIL import Image
from pydantic import ValidationError

from outfitiq.evals import Label, load_labels, mistakes, summarise
from outfitiq.tagging import (
    DEFAULT_PROMPT,
    LONGEST_SIDE,
    PhotoTags,
    Section,
    prepare_photo,
    prompt_versions,
)
from outfitiq.wardrobe import Wardrobe, add_item, load_wardrobe, save_wardrobe


def tags(**changes):
    details = {
        "is_clothing": True,
        "section": "hijabs",
        "name": "Sage chiffon hijab",
        "colour": "sage",
        "texture": "chiffon",
        "occasions": ["work", "dinner"],
        "seasons": ["all"],
    }
    return PhotoTags(**(details | changes))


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


def test_scoring_counts_texture_only_for_hijabs():
    hijab = Label(photo="a.jpg", section="hijabs", colour="sage", texture="satin")
    coat = Label(photo="b.jpg", section="coats", colour="camel")
    coat_tags = tags(section="coats", colour="beige", texture=None)

    assert mistakes(hijab, tags()) == ["texture should be satin, got chiffon"]
    assert mistakes(coat, coat_tags) == ["colour should be camel, got beige"]
    assert summarise([(hijab, tags()), (coat, coat_tags)]) == {
        "section": (2, 2),
        "colour": (1, 2),
        "texture": (0, 1),
    }


def test_a_hijab_label_needs_a_texture():
    with pytest.raises(ValidationError, match="needs a texture"):
        Label(photo="a.jpg", section="hijabs", colour="sage")


def test_a_label_without_its_photo_is_reported(tmp_path):
    path = tmp_path / "labels.json"
    path.write_text(json.dumps([{"photo": "gone.jpg", "section": "coats", "colour": "camel"}]))
    with pytest.raises(FileNotFoundError, match="gone.jpg"):
        load_labels(path)
