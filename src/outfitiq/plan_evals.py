"""Scoring the week planner on made-up weeks.

Code already refuses to save an outfit that breaks a rule. What it can't refuse is a plan
that leaves something out, so that is what this counts.
"""

import datetime as dt
from pathlib import Path

from pydantic import BaseModel, ConfigDict, TypeAdapter

from outfitiq.config import PROJECT_ROOT
from outfitiq.plan import WeekPlan
from outfitiq.weather import Weather

WEEKS_FILE = PROJECT_ROOT / "04-agent" / "weeks.json"
MONDAY = dt.date(2027, 1, 4)  # every test week starts here, so each run sees the same dates


class TestWeek(BaseModel):
    """A message to Iris, the weather that week, and the outfits it should lead to."""

    __test__ = False  # tells pytest that this is not a test
    model_config = ConfigDict(extra="forbid")

    name: str
    message: str
    highs: list[int]  # the warmest point each day, from Monday
    rain: list[int]  # the chance of rain each day, from Monday
    wants: list[str]  # such as "Monday gym". Empty means Iris should ask, not plan.

    def forecast(self) -> dict[dt.date, Weather]:
        days = {}
        for number, (high, rain) in enumerate(zip(self.highs, self.rain, strict=True)):
            date = MONDAY + dt.timedelta(days=number)
            days[date] = Weather(
                place="Testville",
                date=date,
                feels_like_low=high - 5,
                feels_like_high=high,
                rain_chance=rain,
            )
        return days


def load_weeks(path: Path = WEEKS_FILE) -> list[TestWeek]:
    return TypeAdapter(list[TestWeek]).validate_json(path.read_text(encoding="utf-8"))


def planned(plan_file: Path) -> set[str]:
    """What the saved plan covers, such as {"Monday gym"}. Empty if nothing was saved."""
    if not plan_file.exists():
        return set()
    plan = WeekPlan.model_validate_json(plan_file.read_text(encoding="utf-8"))
    return {f"{day.date:%A} {day.occasion}" for day in plan.days}


def compare(week: TestWeek, got: set[str]) -> tuple[list[str], list[str]]:
    """Return what is missing from the plan, and what is in it that nobody asked for."""
    wanted = set(week.wants)
    return sorted(wanted - got), sorted(got - wanted)
