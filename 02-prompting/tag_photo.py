"""Tag one photo, check the result yourself, then add it to the wardrobe.

Run: uv run python 02-prompting/tag_photo.py data/photos/my-coat.jpg
"""

import sys
from pathlib import Path

from outfitiq.claude import get_client
from outfitiq.tagging import tag_photo
from outfitiq.wardrobe import add_item, load_wardrobe, save_wardrobe

if len(sys.argv) != 2:
    sys.exit("Give me one photo, such as: data/photos/my-coat.jpg")

photo = Path(sys.argv[1])
if not photo.exists():
    sys.exit(f"I can't find {photo}")

tags, _ = tag_photo(get_client(), photo)

if not tags.is_clothing:
    sys.exit("That doesn't look like an item for any of the wardrobe sections.")

print(f"\nSection: {tags.section}")
for detail, value in tags.item_details().items():
    print(f"{detail}: {', '.join(value) if isinstance(value, list) else value}")

if input("\nAdd this to your wardrobe? (y/n) ").strip().lower() == "y":
    wardrobe = add_item(load_wardrobe(), tags.section, tags.item_details())
    save_wardrobe(wardrobe)
    print("Added. You can correct any detail in data/wardrobe.json.")
else:
    print("Not added.")
