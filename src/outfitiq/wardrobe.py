"""The wardrobe: what an item looks like, and how it is loaded from the JSON file.

Each section has its own class. They all inherit the shared details from Item
and add only what is special about that type of clothing.
"""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

from outfitiq.config import WARDROBE_FILE

Season = Literal["spring", "summer", "autumn", "winter", "all"]


class Item(BaseModel):
    """Details every piece of clothing has."""

    # Reject details we don't recognise, so a typo is reported and not ignored.
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    colour: str
    style: list[str]
    seasons: list[Season]


class Hijab(Item):
    texture: str


class Top(Item):
    sleeves: Literal["short", "long"] | None = None


class Jeans(Item):
    fit: str | None = None


class Trousers(Item):
    fit: str | None = None


class Tracksuit(Item):
    full_set: bool | None = None


class Shoes(Item):
    suits_rain: bool | None = None


class Coat(Item):
    waterproof: bool | None = None


class Wardrobe(BaseModel):
    """Every section, in the order the stylist reads them."""

    model_config = ConfigDict(extra="forbid")

    hijabs: list[Hijab] = []
    tops: list[Top] = []
    jeans: list[Jeans] = []
    trousers: list[Trousers] = []
    tracksuits: list[Tracksuit] = []
    shoes: list[Shoes] = []
    coats: list[Coat] = []

    def sections(self) -> dict[str, list[Item]]:
        return {name: getattr(self, name) for name in type(self).model_fields}

    def all_items(self) -> list[Item]:
        return [item for items in self.sections().values() for item in items]

    @model_validator(mode="after")
    def ids_are_unique(self) -> "Wardrobe":
        seen = set()
        for item in self.all_items():
            if item.id in seen:
                raise ValueError(f"two items share the id {item.id!r}")
            seen.add(item.id)
        return self


def load_wardrobe(path: Path = WARDROBE_FILE) -> Wardrobe:
    """Read the file and check it. Raises an error that names the bad item."""
    return Wardrobe.model_validate_json(path.read_text(encoding="utf-8"))
