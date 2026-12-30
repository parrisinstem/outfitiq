"""Add the items you checked in data/photos/review.json to the wardrobe.

Run: uv run python 02-prompting/add_reviewed.py
"""

import sys

from outfitiq.review import REVIEW_FILE, load_review
from outfitiq.wardrobe import add_item, load_wardrobe, save_wardrobe

if not REVIEW_FILE.exists():
    sys.exit("Nothing to add. Run tag_photo.py first.")

items = load_review()
wardrobe = load_wardrobe()
for item in items:
    wardrobe = add_item(wardrobe, item.section, item.item_details())
    print(f"{item.section}: {item.name}")

if input(f"\nAdd these {len(items)} items to your wardrobe? (y/n) ").strip().lower() == "y":
    save_wardrobe(wardrobe)
    # Move the file aside, so running this twice can't add everything twice.
    REVIEW_FILE.replace(REVIEW_FILE.with_name("review-added.json"))
    print("Added. You can correct any detail in data/wardrobe.json.")
else:
    print("Not added.")
