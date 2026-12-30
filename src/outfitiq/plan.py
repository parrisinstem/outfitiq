"""A week of outfits, and the rules it has to pass before it is saved."""

import datetime as dt

from pydantic import BaseModel, ConfigDict, Field

from outfitiq.outfit import ONE_PIECE, Outfit, Suitable, problems_with
from outfitiq.wardrobe import Occasion

MAIN_PIECES = ("tops", *ONE_PIECE)  # what people notice if you wear it two days running


class DayPlan(Outfit):
    """An outfit, as in stage 03, plus the day and occasion it is for."""

    date: dt.date
    occasion: Occasion


class WeekPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    days: list[DayPlan] = Field(description="One entry per day, in date order")


def problems_with_week(plan: WeekPlan, suitable_for: dict[dt.date, Suitable]) -> list[str]:
    """Check every day on its own, then check for repeats. An empty list means it passed."""
    if not plan.days:
        return ["the plan has no days in it"]
    dates = [day.date for day in plan.days]
    if len(set(dates)) != len(dates):
        return ["the same date is planned twice"]

    problems = []
    for day in plan.days:
        for problem in problems_with(day, suitable_for[day.date]):
            problems.append(f"{day.date:%A %d %B}: {problem}")

    by_date = {day.date: day for day in plan.days}
    for day in plan.days:
        day_before = by_date.get(day.date - dt.timedelta(days=1))
        if day_before is None:
            continue
        options = {
            item.id
            for section in MAIN_PIECES
            for item in suitable_for[day.date].get(section, [])
        }
        repeated = options & set(day.item_ids) & set(day_before.item_ids)
        # With nothing else to wear, a repeat is allowed.
        if repeated and options - set(day_before.item_ids):
            problems.append(
                f"{day.date:%A %d %B}: {', '.join(sorted(repeated))} was worn the day before"
            )
    return problems
