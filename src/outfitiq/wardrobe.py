"""The wardrobe: what an item looks like, and how it is loaded from the JSON file.

Each section has its own class. They all inherit the shared details from Item
and add only what is special about that type of clothing.
"""

import json
import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

from outfitiq.config import WARDROBE_FILE

Season = Literal["spring", "summer", "autumn", "winter", "all"]

# Where you would wear something. An item can suit several, so this is a tag
# on the item and not a section. "event" covers weddings and black tie.
Occasion = Literal["everyday", "work", "gym", "dinner", "event"]


class Item(BaseModel):
    """Details every piece of clothing has."""

    # Reject details we don't recognise, so a typo is reported and not ignored.
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    colour: str
    occasions: list[Occasion]
    seasons: list[Season]


class Hijab(Item):
    texture: str


class Top(Item):
    sleeves: Literal["short", "long"] | None = None


class Dress(Item):
    length: Literal["knee", "midi", "maxi"] | None = None
    sleeves: Literal["short", "long"] | None = None


class Skirt(Item):
    length: Literal["knee", "midi", "maxi"] | None = None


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
    dresses: list[Dress] = []
    skirts: list[Skirt] = []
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


def words_in(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def matches(section: str, item: Item, search: str) -> bool:
    """Does the item match every word in the search?

    A word has to match the start of a word, so "red" doesn't find "tailored". Dropping
    a final s lets "coat" and "coats" find the same things.
    """
    text = [section]
    for name, value in item.model_dump(exclude={"id"}).items():
        if value is True:
            text.append(name)  # "waterproof" finds only coats where that is true
        elif isinstance(value, list):
            text += value
        elif isinstance(value, str):
            text.append(value)
    words = words_in(" ".join(text))
    wanted = [word.removesuffix("s") for word in words_in(search)]
    return bool(wanted) and all(any(word.startswith(want) for word in words) for want in wanted)


def add_item(wardrobe: Wardrobe, section: str, details: dict) -> Wardrobe:
    """Return a new wardrobe with one more item, after running every check again."""
    data = wardrobe.model_dump(exclude_none=True)
    taken = {item.id for item in wardrobe.all_items()}
    number = 1
    while f"{section}-{number}" in taken:
        number += 1
    data[section].append({"id": f"{section}-{number}", **details})
    return Wardrobe.model_validate(data)


def save_wardrobe(wardrobe: Wardrobe, path: Path = WARDROBE_FILE) -> None:
    """Write one item per line, so the file stays easy to read and edit."""
    sections = []
    for name, items in wardrobe.sections().items():
        rows = [json.dumps(item.model_dump(exclude_none=True), ensure_ascii=False) for item in items]
        body = "[\n    " + ",\n    ".join(rows) + "\n  ]" if rows else "[]"
        sections.append(f'  "{name}": {body}')
    path.write_text("{\n" + ",\n".join(sections) + "\n}\n", encoding="utf-8")
