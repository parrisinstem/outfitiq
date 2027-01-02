"""The four things the agent is able to do.

Each tool has a Pydantic model for its input. The model gives Claude the schema,
and checks what Claude sends back. Claude can only ask for a tool. This code runs it.
"""

import datetime as dt
from pathlib import Path

import requests
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from outfitiq.config import WEEK_PLAN_FILE
from outfitiq.outfit import (
    can_dress,
    closest_matches,
    gaps,
    needs_umbrella,
    not_rainproof,
    suitable_items,
)
from outfitiq.plan import Slot, WeekPlan, problems_with_week
from outfitiq.stylist import describe_items
from outfitiq.wardrobe import Occasion, Wardrobe, matches
from outfitiq.weather import Weather, get_forecast


CITY_HELP = (
    "Only for a day away from home, such as 'Birmingham'. Leave it out for home. It must be a town "
    "or city: for a county or region, use its main town, such as Truro for Cornwall. If the forecast "
    "is for the wrong country, add the country's full name: 'Cambridge, United States'"
)


class ToolInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class GetForecast(ToolInput):
    """Get the weather for the next seven days, starting today, at home or in another city. \
Call this for each city before get_clothes_for_day."""

    city: str = Field(default="", description=CITY_HELP)


class GetClothesForDay(ToolInput):
    """Get the clothes that suit one day, already filtered by occasion, season and that \
day's weather. Call it once for each outfit: a day with work and then the gym needs two calls. \
You can make several calls at once."""

    date: dt.date = Field(description="A date from the forecast, as YYYY-MM-DD")
    occasion: Occasion
    city: str = Field(default="", description=CITY_HELP)


class SearchWardrobe(ToolInput):
    """Search the whole wardrobe, whatever the weather. Use it for questions \
about what the person owns, not for choosing an outfit."""

    words: str = Field(
        description="A colour, texture or type of clothing, or several, such as 'navy hijab'. "
        "Items must match every word"
    )


class SaveWeekPlan(WeekPlan):
    """Check a plan and save it, replacing the last one. If it breaks a rule, nothing is \
saved and you are told what to fix. A day can have several outfits, one per occasion. Leave \
out any that can't be made."""


class StylistTools:
    """Runs the tools, and remembers what they found so far in this chat."""

    def __init__(self, wardrobe: Wardrobe, city: str, plan_file: Path = WEEK_PLAN_FILE):
        self.wardrobe = wardrobe
        self.city = city
        self.plan_file = plan_file
        self.forecasts: dict[str, dict[dt.date, Weather]] = {}  # one for each city
        self.looked_up: set[Slot] = set()
        self.tools = {
            "get_forecast": (GetForecast, self.get_forecast),
            "get_clothes_for_day": (GetClothesForDay, self.get_clothes_for_day),
            "search_wardrobe": (SearchWardrobe, self.search_wardrobe),
            "save_week_plan": (SaveWeekPlan, self.save_week_plan),
        }

    def definitions(self) -> list[dict]:
        """What Claude is told about each tool: its name, when to use it, and its input."""
        return [
            {
                "name": name,
                "description": model.__doc__,
                "input_schema": model.model_json_schema(),
                "strict": True,
            }
            for name, (model, _) in self.tools.items()
        ]

    def run(self, name: str, tool_input: dict) -> tuple[str, bool]:
        """Run one tool. Return its answer, and whether it failed.

        A failure goes back to Claude as text, so it can fix the call or explain it.
        """
        if name not in self.tools:
            return f"There is no tool called {name}", True
        model, function = self.tools[name]
        try:
            return function(model.model_validate(tool_input)), False
        except ValidationError as error:
            return f"That input isn't valid: {error}", True
        except ValueError as error:
            return str(error), True
        except requests.RequestException:
            return "The weather service can't be reached", True

    def get_forecast(self, place: GetForecast) -> str:
        key = self._city_key(place.city)
        if key not in self.forecasts:
            days = get_forecast(place.city.strip() or self.city)
            self.forecasts[key] = {day.date: day for day in days}
        return "\n".join(f"{day.date}: {day.describe()}" for day in self.forecasts[key].values())

    def get_clothes_for_day(self, day: GetClothesForDay) -> str:
        weather = self._weather_on(day.date, day.city)
        self.looked_up.add((day.date, day.occasion))
        suitable = suitable_items(self.wardrobe, day.occasion, weather)
        if not can_dress(suitable):
            return f"Nothing makes a full {day.occasion} outfit for {day.date}. Tell the person."
        notes = [
            f"Nothing in {section} is tagged {day.occasion}. These are the closest."
            for section in closest_matches(suitable, day.occasion)
        ] + [f"Nothing in {section} suits this day." for section in gaps(suitable, weather)]
        notes += [
            f"Rain is likely and nothing in {section} is marked as fine in the rain. Say so."
            for section in not_rainproof(suitable, weather)
        ]
        if needs_umbrella(suitable, weather):
            notes.append("Suggest taking an umbrella.")
        return "\n".join([weather.describe(), describe_items(suitable, with_ids=True), *notes])

    def search_wardrobe(self, search: SearchWardrobe) -> str:
        found = {
            section: [item for item in items if matches(section, item, search.words)]
            for section, items in self.wardrobe.sections().items()
        }
        found = {section: items for section, items in found.items() if items}
        return describe_items(found, with_ids=True) if found else f"Nothing matches {search.words!r}"

    def save_week_plan(self, plan: SaveWeekPlan) -> str:
        # Work out what suits each day again, so the check doesn't rely on Claude having looked.
        suitable_for = {
            (day.date, day.occasion): suitable_items(
                self.wardrobe, day.occasion, self._weather_on(day.date, day.city)
            )
            for day in plan.days
        }
        problems = problems_with_week(plan, suitable_for)
        if problems:
            raise ValueError("Not saved. Fix these: " + "; ".join(problems))
        self.plan_file.write_text(plan.model_dump_json(indent=2) + "\n", encoding="utf-8")
        answer = "Saved:\n" + self.describe_plan(plan)
        # Code spots what was left out, so it doesn't rely on Claude noticing.
        missing = sorted(self.looked_up - {(day.date, day.occasion) for day in plan.days})
        if missing:
            answer += "\nYou looked these up but they are not in the plan: "
            answer += ", ".join(f"{date:%A %d %B} ({occasion})" for date, occasion in missing)
            answer += ". If the person asked for them, say they are missing and why."
        return answer

    def describe_plan(self, plan: WeekPlan) -> str:
        names = {item.id: item.name for item in self.wardrobe.all_items()}
        return "\n".join(
            f"{day.date:%A %d %B} ({day.occasion}{', ' + day.city if day.city else ''}): "
            + ", ".join(names[item_id] for item_id in day.item_ids)
            for day in plan.days
        )

    def _city_key(self, city: str) -> str:
        """One name for each city, so 'birmingham' and 'Birmingham' share a forecast."""
        return (city.strip() or self.city).casefold()

    def _weather_on(self, date: dt.date, city: str) -> Weather:
        forecast = self.forecasts.get(self._city_key(city))
        if not forecast:
            raise ValueError(f"Call get_forecast{f' for {city}' if city else ''} first")
        if date not in forecast:
            raise ValueError(f"There is no forecast for {date}, only for the next seven days")
        return forecast[date]
