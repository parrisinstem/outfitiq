"""Photo tagging: a photo of an outfit becomes a list of items with checked details."""

import base64
import io
from pathlib import Path
from typing import Literal

import anthropic
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener
from pydantic import BaseModel, ConfigDict, Field

from outfitiq.config import MAX_TOKENS, MODEL, PROJECT_ROOT
from outfitiq.wardrobe import Occasion, Season

# iPhones save photos as HEIC. This teaches Pillow to open them.
register_heif_opener()

PROMPTS_DIR = PROJECT_ROOT / "02-prompting" / "prompts"
DEFAULT_PROMPT = "v4"
LONGEST_SIDE = 1024  # pixels: enough to see fabric, and small enough to keep calls cheap

# Fixed lists, so two answers can be compared exactly when we score them.
Section = Literal[
    "hijabs", "tops", "dresses", "skirts", "jeans", "trousers", "tracksuits", "shoes", "coats",
]
Colour = Literal[
    "black", "white", "grey", "cream", "beige", "camel", "brown", "red", "burgundy",
    "pink", "orange", "yellow", "green", "sage", "blue", "navy", "purple", "multicoloured",
]
Texture = Literal["chiffon", "jersey", "satin", "cotton", "crinkle", "other"]


class ItemTags(BaseModel):
    """One piece of clothing."""

    model_config = ConfigDict(extra="forbid")

    section: Section
    name: str = Field(description="Short everyday name, such as 'Sage chiffon hijab'")
    colour: Colour = Field(description="The main colour of the item")
    texture: Texture | None = Field(
        default=None, description="Hijabs only. Null for everything else"
    )
    occasions: list[Occasion]
    seasons: list[Season]

    def item_details(self) -> dict:
        """Only the details a wardrobe item stores."""
        details = self.model_dump(include={"name", "colour", "occasions", "seasons"})
        if self.section == "hijabs":
            details["texture"] = self.texture or "other"
        return details


class PhotoTags(BaseModel):
    """The exact shape Claude has to answer in: every item in the photo."""

    model_config = ConfigDict(extra="forbid")

    items: list[ItemTags] = Field(description="Empty if no clothing fits a section")


def prompt_versions() -> list[str]:
    return sorted(path.stem for path in PROMPTS_DIR.glob("*.txt"))


def load_prompt(version: str) -> str:
    return (PROMPTS_DIR / f"{version}.txt").read_text(encoding="utf-8")


def prepare_photo(path: Path) -> str:
    """Return the photo as a small JPEG, encoded as text for the API.

    Saving a fresh copy also leaves behind the hidden details phones add to
    photos, such as where they were taken.
    """
    with Image.open(path) as original:
        photo = ImageOps.exif_transpose(original).convert("RGB")
    photo.thumbnail((LONGEST_SIDE, LONGEST_SIDE))
    clean = Image.new("RGB", photo.size)
    clean.paste(photo)
    buffer = io.BytesIO()
    clean.save(buffer, format="JPEG", quality=85)
    return base64.standard_b64encode(buffer.getvalue()).decode("ascii")


def tag_photo(
    client: anthropic.Anthropic, path: Path, prompt_version: str = DEFAULT_PROMPT
) -> tuple[PhotoTags, anthropic.types.Usage]:
    """Ask Claude to describe one photo. Returns the details and the tokens used."""
    response = client.messages.parse(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=load_prompt(prompt_version),
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/jpeg",
                            "data": prepare_photo(path),
                        },
                    },
                    {"type": "text", "text": "Tag the clothing in this photo."},
                ],
            }
        ],
        output_format=PhotoTags,
    )
    if response.stop_reason != "end_turn" or response.parsed_output is None:
        raise RuntimeError(f"No usable tags for {path.name} (stop reason: {response.stop_reason})")
    return response.parsed_output, response.usage
