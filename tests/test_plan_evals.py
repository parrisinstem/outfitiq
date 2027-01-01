"""Checks on how the week planner is scored. No Claude calls."""

from typing import get_args

from outfitiq.config import PROJECT_ROOT
from outfitiq.outfit import can_dress, suitable_items
from outfitiq.plan_evals import compare, load_weeks, planned
from outfitiq.wardrobe import Occasion, load_wardrobe

WARDROBE = load_wardrobe(PROJECT_ROOT / "data" / "test" / "wardrobe.json")


def test_every_outfit_asked_for_is_possible():
    """If the clothes can't do it, a low score would be the test's fault and not Claude's."""
    for week in load_weeks():
        forecast = {f"{date:%A}": weather for date, weather in week.forecast().items()}
        assert len(forecast) == 7
        for want in week.wants:
            day, occasion = want.split()
            assert occasion in get_args(Occasion)
            assert can_dress(suitable_items(WARDROBE, occasion, forecast[day]))


def test_it_finds_what_is_missing_and_what_is_extra():
    week = load_weeks()[1]
    missing, extra = compare(week, {"Tuesday everyday", "Thursday event", "Friday work"})
    assert missing == ["Wednesday everyday"]
    assert extra == ["Friday work"]


def test_it_reads_a_saved_plan(tmp_path):
    plan_file = tmp_path / "week_plan.json"
    assert planned(plan_file) == set()
    plan_file.write_text(
        '{"days": [{"date": "2027-01-04", "occasion": "gym", "item_ids": ["a"], "reason": "b"}]}'
    )
    assert planned(plan_file) == {"Monday gym"}
