"""Checks on the weather, the filter, the rules and the retry. No real calls."""

import datetime as dt
from types import SimpleNamespace

import pytest

from outfitiq import weather as weather_module
from outfitiq.outfit import (
    Outfit,
    can_dress,
    choose_outfit,
    closest_matches,
    gaps,
    needs_umbrella,
    not_rainproof,
    problems_with,
    suitable_items,
)
from outfitiq.wardrobe import Wardrobe
from outfitiq.weather import Weather, get_weather


def item(item_id, **details):
    base = {"id": item_id, "name": item_id, "colour": "black", "occasions": ["work"], "seasons": ["all"]}
    return base | details


WARDROBE = Wardrobe(
    hijabs=[item("h1", texture="jersey")],
    tops=[item("t1"), item("t2"), item("t-gym", occasions=["gym"]), item("t-summer", seasons=["summer"])],
    dresses=[item("d1")],
    skirts=[item("k1")],
    trousers=[item("b1")],
    shoes=[item("s1"), item("s-dry", suits_rain=False)],
    coats=[item("c1")],
)


def weather(high=8, rain=80, date=dt.date(2027, 1, 4)):
    return Weather(place="London", date=date, feels_like_low=2, feels_like_high=high, rain_chance=rain)


def ids(suitable):
    return {i.id for items in suitable.values() for i in items}


@pytest.mark.parametrize(
    ("high", "seasons"),
    [
        (-3, {"winter"}),
        (9.9, {"winter"}),
        (10, {"spring", "autumn"}),
        (17.9, {"spring", "autumn"}),
        (18, {"summer"}),
        (35, {"summer"}),
    ],
)
def test_the_season_comes_from_the_temperature(high, seasons):
    assert weather(high=high).seasons == seasons


def test_a_hot_december_gets_summer_clothes():
    sydney = weather(high=24, rain=5, date=dt.date(2026, 12, 31))
    assert "t-summer" in ids(suitable_items(WARDROBE, "work", sydney))


def test_warm_rain_only_brings_out_waterproof_coats():
    fur, mac = item("fur"), item("mac", waterproof=True)
    wet, dry = weather(high=24), weather(high=24, rain=5)
    assert ids(suitable_items(Wardrobe(coats=[fur, mac]), "work", wet)) == {"mac"}
    assert ids(suitable_items(Wardrobe(coats=[fur, mac]), "work", dry)) == set()
    assert gaps(suitable_items(Wardrobe(coats=[fur]), "work", wet), wet) == ["hijabs", "shoes"]


def test_an_umbrella_is_suggested_when_no_coat_keeps_the_rain_off():
    fur, mac = Wardrobe(coats=[item("fur")]), Wardrobe(coats=[item("mac", waterproof=True)])
    for wet in (weather(high=8), weather(high=24)):
        assert needs_umbrella(suitable_items(fur, "work", wet), wet)
        assert not needs_umbrella(suitable_items(mac, "work", wet), wet)
    dry = weather(rain=5)
    assert not needs_umbrella(suitable_items(fur, "work", dry), dry)


def test_the_filter_uses_occasion_season_and_rain():
    assert ids(suitable_items(WARDROBE, "work", weather())) == {
        "h1", "t1", "t2", "d1", "k1", "b1", "s1", "c1",
    }


def test_a_warm_dry_day_needs_no_coat():
    suitable = suitable_items(WARDROBE, "work", weather(high=22, rain=5))
    assert "coats" not in suitable
    assert "s-dry" in ids(suitable)


def test_it_knows_when_there_is_not_enough_to_wear():
    assert can_dress(suitable_items(WARDROBE, "work", weather()))
    assert not can_dress(suitable_items(WARDROBE, "gym", weather()))


def test_a_hijab_not_tagged_for_dinner_still_stands_in():
    wardrobe = Wardrobe(
        hijabs=[item("h1", texture="jersey"), item("h-summer", texture="jersey", seasons=["summer"])],
        dresses=[item("d1", occasions=["dinner"])],
        jeans=[item("j1")],
    )
    suitable = suitable_items(wardrobe, "dinner", weather())
    assert ids(suitable) == {"h1", "d1"}
    assert closest_matches(suitable, "dinner") == ["hijabs"]


def test_a_waterproof_coat_comes_first_in_the_rain():
    wardrobe = Wardrobe(
        coats=[
            item("blazer"),
            item("raincoat", waterproof=True, occasions=["everyday"]),
            item("summer-mac", waterproof=True, seasons=["summer"]),
        ]
    )
    assert ids(suitable_items(wardrobe, "work", weather(rain=96))) == {"raincoat"}
    assert ids(suitable_items(wardrobe, "work", weather(rain=10))) == {"blazer"}


def test_it_says_when_nothing_is_rainproof():
    wet, dry = weather(rain=96), weather(rain=10)
    assert not_rainproof(suitable_items(WARDROBE, "work", wet), wet) == ["shoes", "coats"]
    assert not_rainproof(suitable_items(WARDROBE, "work", dry), dry) == []


def test_missing_sections_are_reported():
    suitable = suitable_items(Wardrobe(dresses=[item("d1")]), "work", weather())
    assert gaps(suitable, weather()) == ["hijabs", "shoes", "coats"]
    assert problems_with(Outfit(item_ids=["d1"], reason=""), suitable) == []


@pytest.mark.parametrize(
    ("picked", "problem"),
    [
        (["h1", "t1", "b1", "s1", "c1"], None),
        (["h1", "d1", "s1", "c1"], None),
        (["h1", "t1", "b1", "s1", "c1", "ballgown"], "not one of the listed ids"),
        (["h1", "k1", "t1", "s1", "c1"], None),
        (["h1", "t1", "t2", "b1", "s1", "c1"], None),
        (["h1", "t1", "s1", "c1"], "one pair of bottoms"),
        (["h1", "t1", "b1", "d1", "s1", "c1"], "one pair of bottoms"),
        (["t1", "b1", "s1", "c1"], "from hijabs"),
        (["h1", "d1", "s1"], "from coats"),
        (["h1", "d1", "s1", "s1", "c1"], "listed twice"),
    ],
)
def test_the_outfit_rules(picked, problem):
    found = problems_with(
        Outfit(item_ids=picked, reason=""), suitable_items(WARDROBE, "work", weather())
    )
    assert (not found) if problem is None else any(problem in text for text in found)


class FakeClaude:
    """Gives prepared answers in order, and remembers what it was sent."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.sent = []
        self.messages = SimpleNamespace(parse=self.parse)

    def parse(self, **request):
        self.sent.append(list(request["messages"]))
        outfit = Outfit(item_ids=self.answers.pop(0), reason="Because.")
        return SimpleNamespace(stop_reason="end_turn", parsed_output=outfit, content="...")


def test_a_bad_pick_is_sent_back_with_the_reason():
    claude = FakeClaude(["ballgown"], ["h1", "d1", "s1", "c1"])
    suitable = suitable_items(WARDROBE, "work", weather())
    assert choose_outfit(claude, suitable, "work", weather()).item_ids == ["h1", "d1", "s1", "c1"]
    assert "'ballgown' is not one of the listed ids" in claude.sent[1][-1]["content"]


def test_it_gives_up_after_two_bad_picks():
    claude = FakeClaude(["ballgown"], ["tiara"])
    with pytest.raises(RuntimeError, match="tiara"):
        choose_outfit(claude, suitable_items(WARDROBE, "work", weather()), "work", weather())


def test_the_forecast_is_read_correctly(monkeypatch):
    replies = {
        weather_module.CITY_URL: {"results": [{"name": "London", "country": "United Kingdom", "latitude": 51.5, "longitude": -0.1}]},
        weather_module.FORECAST_URL: {
            "daily": {
                "time": ["2027-01-04"],
                "apparent_temperature_min": [1.6],
                "apparent_temperature_max": [7.4],
                "precipitation_probability_max": [None],
            }
        },
    }
    monkeypatch.setattr(weather_module, "_get", lambda url, params: replies[url])
    found = get_weather("London")
    assert found.describe() == "London, United Kingdom, Monday 04 January: feels like 2 to 7°C, 0% chance of rain"
    assert found.is_cold


def test_the_free_limit_is_explained(monkeypatch):
    monkeypatch.setattr(
        weather_module.requests, "get", lambda *args, **kwargs: SimpleNamespace(status_code=429)
    )
    with pytest.raises(ValueError, match="too many requests"):
        get_weather("London")


def test_an_unknown_city_is_explained(monkeypatch):
    monkeypatch.setattr(weather_module, "_get", lambda url, params: {})
    with pytest.raises(ValueError, match="Atlantis"):
        get_weather("Atlantis")
