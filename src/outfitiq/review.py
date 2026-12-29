"""The review file: tagged items waiting for you to check them."""

import json
from pathlib import Path

from outfitiq.config import PROJECT_ROOT
from outfitiq.tagging import ItemTags, Section

# Next to the photos, so git ignores it too.
REVIEW_FILE = PROJECT_ROOT / "data" / "photos" / "review.json"


class ReviewItem(ItemTags):
    """A tagged item, and the photo it came from."""

    photo: str


def save_review(items: list[ReviewItem], path: Path = REVIEW_FILE) -> None:
    """One item per line, sorted so likely repeats sit next to each other."""
    order = list(Section.__args__)
    items = sorted(items, key=lambda item: (order.index(item.section), item.colour, item.photo))
    rows = [json.dumps(item.model_dump(exclude_none=True), ensure_ascii=False) for item in items]
    path.write_text("[\n  " + ",\n  ".join(rows) + "\n]\n", encoding="utf-8")


def load_review(path: Path = REVIEW_FILE) -> list[ReviewItem]:
    return [ReviewItem(**row) for row in json.loads(path.read_text(encoding="utf-8"))]
