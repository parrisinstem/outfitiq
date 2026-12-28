"""Scoring: compare what Claude said about a photo with what you said."""

import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, model_validator

from outfitiq.config import PROJECT_ROOT
from outfitiq.tagging import Colour, PhotoTags, Section, Texture

PHOTOS_DIR = PROJECT_ROOT / "data" / "photos"
LABELS_FILE = PHOTOS_DIR / "labels.json"

# Only details with one right answer are scored. Occasion and season are opinions.
SCORED = ("section", "colour", "texture")


class Label(BaseModel):
    """Your own answer for one photo."""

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
            raise ValueError(f"{self.photo} is a hijab, so its label needs a texture")
        return self


def load_labels(path: Path = LABELS_FILE) -> list[Label]:
    labels = [Label(**row) for row in json.loads(path.read_text(encoding="utf-8"))]
    missing = [label.photo for label in labels if not (path.parent / label.photo).exists()]
    if missing:
        raise FileNotFoundError(f"Labelled photos not found: {', '.join(missing)}")
    return labels


def scored_details(label: Label) -> list[str]:
    """Texture only counts for hijabs."""
    return [d for d in SCORED if d != "texture" or label.section == "hijabs"]


def mistakes(label: Label, tags: PhotoTags) -> list[str]:
    return [
        f"{detail} should be {getattr(label, detail)}, got {getattr(tags, detail)}"
        for detail in scored_details(label)
        if getattr(label, detail) != getattr(tags, detail)
    ]


def summarise(results: list[tuple[Label, PhotoTags]]) -> dict[str, tuple[int, int]]:
    """For each detail, how many were right and how many were scored."""
    totals = {}
    for label, tags in results:
        for detail in scored_details(label):
            right, total = totals.get(detail, (0, 0))
            totals[detail] = (right + (getattr(label, detail) == getattr(tags, detail)), total + 1)
    return totals
