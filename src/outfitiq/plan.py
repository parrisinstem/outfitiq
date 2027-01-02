"""A week of outfits, and the rules it has to pass before it is saved."""

import datetime as dt

from pydantic import BaseModel, ConfigDict, Field

from outfitiq.outfit import ONE_PIECE, Outfit, Suitable, problems_with
from outfitiq.wardrobe import Occasion

MAIN_PIECES = ("tops", *ONE_PIECE)  # what people notice if you wear it two days running


class DayPlan(Outfit):
    """An outfit, as in stage 03, plus the day, occasion and place it is for."""

    date: dt.date
    occasion: Occasion
    city: str = Field(default="", description="The same city you gave get_clothes_for_day, if any")


Slot = tuple[dt.date, Occasion]  # what one outfit is for, such as Monday's gym


class WeekPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    days: list[DayPlan] = Field(
        description="One entry per outfit, in date order. A day can have several, one per occasion"
    )


def problems_with_week(plan: WeekPlan, suitable_for: dict[Slot, Suitable]) -> list[str]:
    """Check every outfit on its own, then check for repeats. An empty list means it passed."""
    if not plan.days:
        return ["the plan has no outfits in it"]
    slots = [(day.date, day.occasion) for day in plan.days]
    if len(set(slots)) != len(slots):
        return ["the same occasion is planned twice on one date"]

    problems = []
    for day in plan.days:
        for problem in problems_with(day, suitable_for[day.date, day.occasion]):
            problems.append(f"{day.date:%A %d %B} ({day.occasion}): {problem}")

    worn_on: dict[dt.date, set[str]] = {}
    for day in plan.days:
        worn_on.setdefault(day.date, set()).update(day.item_ids)
    for day in plan.days:
        worn_yesterday = worn_on.get(day.date - dt.timedelta(days=1), set())
        options = {
            item.id
            for section in MAIN_PIECES
            for item in suitable_for[day.date, day.occasion].get(section, [])
        }
        repeated = options & set(day.item_ids) & worn_yesterday
        # With nothing else to wear, a repeat is allowed.
        if repeated and options - worn_yesterday:
            problems.append(
                f"{day.date:%A %d %B} ({day.occasion}): "
                f"{', '.join(sorted(repeated))} was worn the day before"
            )
    return problems
