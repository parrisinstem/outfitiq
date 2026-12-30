"""What should I wear today?

Run: uv run python 03-tools/daily_outfit.py work
The occasion can be everyday, work, gym, dinner or event.
"""

import os
import sys
from typing import get_args

import requests

from outfitiq.claude import get_client
from outfitiq.outfit import (
    can_dress,
    choose_outfit,
    closest_matches,
    gaps,
    needs_umbrella,
    not_rainproof,
    suitable_items,
)
from outfitiq.wardrobe import Occasion, load_wardrobe
from outfitiq.weather import get_weather

occasion = sys.argv[1] if len(sys.argv) > 1 else "everyday"
if occasion not in get_args(Occasion):
    sys.exit(f"Choose one of: {', '.join(get_args(Occasion))}")

client = get_client()  # also loads .env, which holds the city
city = os.environ.get("OUTFITIQ_CITY")
if not city:
    sys.exit("Add your city to .env, such as OUTFITIQ_CITY=London")

# 1. Get the weather
try:
    weather = get_weather(city)
except (requests.RequestException, ValueError) as error:
    sys.exit(f"Couldn't get the weather. {error}")
print(weather.describe())

# 2. Keep only the clothes that suit today
suitable = suitable_items(load_wardrobe(), occasion, weather)
if not can_dress(suitable):
    sys.exit(f"Nothing in your wardrobe makes a full {occasion} outfit for today.")

# 3. Claude chooses, and the code checks the choice
try:
    outfit = choose_outfit(client, suitable, occasion, weather)
except RuntimeError as error:
    sys.exit(f"{error}. Please try again.")

# 4. Show it
print()
for section, items in suitable.items():
    for item in items:
        if item.id in outfit.item_ids:
            print(f"- {item.name} ({section})")
print(f"\n{outfit.reason}")
for section in closest_matches(suitable, occasion):
    print(f"\nNothing in {section} is tagged for {occasion}, so this is the closest match.")
for section in gaps(suitable, weather):
    print(f"\nNothing in {section} suits today, so you'll need to add your own.")
for section in not_rainproof(suitable, weather):
    print(f"\nRain is likely, and nothing in {section} is marked as fine in the rain.")
if needs_umbrella(suitable, weather):
    print("\nTake an umbrella.")
