"""Checks that the made-up wardrobe can dress someone for anything. No Claude calls."""

import datetime as dt
from typing import get_args

import pytest

from outfitiq.config import PROJECT_ROOT
from outfitiq.outfit import can_dress, closest_matches, gaps, not_rainproof, suitable_items
from outfitiq.wardrobe import Occasion, load_wardrobe
from outfitiq.weather import Weather

WARDROBE = load_wardrobe(PROJECT_ROOT / "data" / "test" / "wardrobe.json")


@pytest.mark.parametrize("occasion", get_args(Occasion))
@pytest.mark.parametrize("high", [2, 12, 16, 28])
@pytest.mark.parametrize("rain", [0, 90])
def test_there_is_something_for_every_day(occasion, high, rain):
    day = Weather(
        place="Test", date=dt.date(2027, 1, 4), feels_like_low=0, feels_like_high=high, rain_chance=rain
    )
    suitable = suitable_items(WARDROBE, occasion, day)
    assert can_dress(suitable)
    assert gaps(suitable, day) == []
    assert closest_matches(suitable, occasion) == []
    assert not_rainproof(suitable, day) == []
