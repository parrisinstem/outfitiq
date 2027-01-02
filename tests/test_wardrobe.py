"""Checks on the wardrobe and the stylist's instructions."""

import pytest
from pydantic import ValidationError

from outfitiq.stylist import build_system_prompt
from outfitiq.wardrobe import Coat, Wardrobe, load_wardrobe, matches

HIJAB = {
    "id": "h1",
    "name": "Sage chiffon hijab",
    "colour": "sage",
    "texture": "chiffon",
    "occasions": ["work", "dinner"],
    "seasons": ["all"],
}


def test_the_real_wardrobe_file_loads():
    assert load_wardrobe().all_items()


def test_a_hijab_needs_a_texture():
    without_texture = {key: value for key, value in HIJAB.items() if key != "texture"}
    with pytest.raises(ValidationError, match="texture"):
        Wardrobe(hijabs=[without_texture])


def test_an_unknown_occasion_is_rejected():
    with pytest.raises(ValidationError, match="occasions"):
        Wardrobe(hijabs=[HIJAB | {"occasions": ["brunch"]}])


def test_a_misspelt_detail_is_rejected():
    with pytest.raises(ValidationError, match="color"):
        Wardrobe(hijabs=[HIJAB | {"color": "sage"}])


def test_two_items_cannot_share_an_id_across_sections():
    top = {"id": "h1", "name": "White top", "colour": "white", "occasions": [], "seasons": ["all"]}
    with pytest.raises(ValidationError, match="share the id"):
        Wardrobe(hijabs=[HIJAB], tops=[top])


def test_the_stylist_is_told_about_items_and_empty_sections():
    prompt = build_system_prompt(Wardrobe(hijabs=[HIJAB]))
    assert "- Sage chiffon hijab (" in prompt
    assert "texture: chiffon" in prompt
    assert "occasions: work, dinner" in prompt
    assert "coats:\n- (empty)" in prompt


@pytest.mark.parametrize(
    ("search", "found"),
    [
        ("navy", True),
        ("Navy coat", True),
        ("tailored coats", True),
        ("winter", True),
        ("red", False),  # not the end of "tailored"
        ("navy hijab", False),
        ("waterproof", False),
        ("rain", False),
        ("", False),
        ("?", False),
    ],
)
def test_search_matches_whole_words(search, found):
    coat = Coat(
        id="red-1", name="Navy tailored coat", colour="navy", occasions=["work"], seasons=["winter"], waterproof=False
    )
    assert matches("coats", coat, search) is found


def test_search_finds_a_detail_only_when_it_is_true():
    details = {"id": "c1", "name": "Parka", "colour": "navy", "occasions": [], "seasons": ["all"]}
    assert matches("coats", Coat(**details, waterproof=True), "waterproof")
    assert not matches("coats", Coat(**details), "waterproof")
