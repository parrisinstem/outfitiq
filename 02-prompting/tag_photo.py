"""Tag photos, and write what Claude found to a file for you to check.

Run: uv run python 02-prompting/tag_photo.py data/photos/*.HEIC
Then edit data/photos/review.json, and run add_reviewed.py to save it.
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anthropic
from pydantic import ValidationError

from outfitiq.claude import get_client
from outfitiq.review import REVIEW_FILE, ReviewItem, save_review
from outfitiq.tagging import tag_photo

photos = [Path(name) for name in sys.argv[1:]]
if not photos:
    sys.exit("Give me one or more photos, such as: data/photos/*.HEIC")
missing = [str(photo) for photo in photos if not photo.exists()]
if missing:
    sys.exit(f"I can't find {', '.join(missing)}")
if REVIEW_FILE.exists():
    sys.exit(f"{REVIEW_FILE} is still waiting. Add it with add_reviewed.py, or delete it.")

client = get_client()


def tag(photo: Path) -> list[ReviewItem]:
    """Tag one photo. A failure is reported, so it doesn't lose the other photos."""
    try:
        tags, _ = tag_photo(client, photo)
    except (anthropic.APIError, RuntimeError, ValidationError, OSError) as error:
        print(f"{photo.name}: FAILED, {error}")
        return []
    print(f"{photo.name}: {len(tags.items)} items")
    return [ReviewItem(photo=photo.name, **item.model_dump()) for item in tags.items]


# Each call is mostly waiting, so a few run at once.
with ThreadPoolExecutor(max_workers=4) as pool:
    found = [item for items in pool.map(tag, photos) for item in items]

if not found:
    sys.exit("No clothing found, so there is nothing to review.")
save_review(found)
print(f"\n{len(found)} items to check in {REVIEW_FILE}")
print("Fix mistakes, delete repeats, then run: uv run python 02-prompting/add_reviewed.py")
