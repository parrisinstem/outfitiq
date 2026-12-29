"""Scoring: compare what Claude said about a photo with what you said.

Only details with one right answer are scored. Occasion and season are opinions.
"""

import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, model_validator

from outfitiq.config import PROJECT_ROOT
from outfitiq.tagging import Colour, ItemTags, Section, Texture

PHOTOS_DIR = PROJECT_ROOT / "data" / "photos"
LABELS_FILE = PHOTOS_DIR / "labels.json"


class Label(BaseModel):
    """Your own answer for one item. A photo of an outfit has several labels."""

    model_config = ConfigDict(extra="forbid")

    photo: str
    section: Section
    colour: Colour
    texture: Texture | None = None

    @property
    def path(self) -> Path:
        return PHOTOS_DIR / self.photo

    @model_validator(mode="after")
    def hijabs_have_a_texture(self) -> "Label":
        if self.section == "hijabs" and self.texture is None:
            raise ValueError(f"{self.photo} has a hijab label, so it needs a texture")
        return self


def load_labels(path: Path = LABELS_FILE) -> list[Label]:
    labels = [Label(**row) for row in json.loads(path.read_text(encoding="utf-8"))]
    missing = [label.photo for label in labels if not (path.parent / label.photo).exists()]
    if missing:
        raise FileNotFoundError(f"Labelled photos not found: {', '.join(missing)}")
    return labels


def by_photo(labels: list[Label]) -> dict[Path, list[Label]]:
    """Group the labels, so each photo is sent to Claude once."""
    groups = {}
    for label in labels:
        groups.setdefault(label.path, []).append(label)
    return groups


def pair_up(labels: list[Label], items: list[ItemTags]) -> list[tuple[Label, ItemTags | None]]:
    """Match each label to the tagged item it describes, or to None if it was missed.

    Claude can list items in any order, so match on section. Pairs that also
    agree on colour go first, so two tops in one photo aren't swapped over.
    """
    spare = list(items)
    found = {}
    for same_colour in (True, False):
        for number, label in enumerate(labels):
            if number in found:
                continue
            for item in spare:
                if item.section == label.section and (
                    not same_colour or item.colour == label.colour
                ):
                    found[number] = item
                    spare.remove(item)
                    break
    return [(label, found.get(number)) for number, label in enumerate(labels)]


def scored_details(label: Label) -> list[str]:
    """Texture only counts for hijabs."""
    return ["colour", "texture"] if label.section == "hijabs" else ["colour"]


def mistakes(labels: list[Label], items: list[ItemTags]) -> list[str]:
    problems = []
    for label, item in pair_up(labels, items):
        if item is None:
            problems.append(f"missed the {label.colour} item in {label.section}")
            continue
        problems += [
            f"{item.name}: {detail} should be {getattr(label, detail)}, got {getattr(item, detail)}"
            for detail in scored_details(label)
            if getattr(label, detail) != getattr(item, detail)
        ]
    extra = len(items) - sum(item is not None for _, item in pair_up(labels, items))
    if extra:
        problems.append(f"{extra} more tagged than you labelled")
    return problems


def summarise(results: list[tuple[list[Label], list[ItemTags]]]) -> dict[str, tuple[int, int]]:
    """How many were right, and how many were scored.

    "found" is labelled items Claude spotted. "real" is tagged items you had
    labelled, so it drops when Claude tags the shoe pile. Colour and texture
    are scored only on the items it found.
    """
    totals = {}

    def count(name: str, right: bool) -> None:
        so_far, total = totals.get(name, (0, 0))
        totals[name] = (so_far + right, total + 1)

    for labels, items in results:
        pairs = pair_up(labels, items)
        matched = sum(item is not None for _, item in pairs)
        for number in range(len(items)):
            count("real", number < matched)
        for label, item in pairs:
            count("found", item is not None)
            if item is not None:
                for detail in scored_details(label):
                    count(detail, getattr(label, detail) == getattr(item, detail))
    return totals
