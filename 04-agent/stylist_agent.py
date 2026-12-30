"""Chat with a stylist who can check the weather, look through your clothes and plan your week.

Run: uv run python 04-agent/stylist_agent.py
Try: Plan my week. Office Monday to Wednesday, gym Thursday, dinner out on Friday.
"""

import datetime as dt
import os
import sys

import anthropic

from outfitiq.agent import run_turn, system_prompt
from outfitiq.agent_tools import StylistTools
from outfitiq.claude import get_client
from outfitiq.wardrobe import load_wardrobe

client = get_client()  # also loads .env, which holds the city
city = os.environ.get("OUTFITIQ_CITY")
if not city:
    sys.exit("Add your city to .env, such as OUTFITIQ_CITY=London")

tools = StylistTools(load_wardrobe(), city)
system = system_prompt(dt.date.today())
history = []

print("Ask Iris what to wear, or to plan your week. Type 'quit' to stop.")
print("Lines in [brackets] show each tool Iris chooses to use.\n")

while True:
    user_input = input("You: ").strip()
    if user_input.lower() == "quit":
        break
    if not user_input:
        continue
    try:
        reply, history = run_turn(
            client, tools, history + [{"role": "user", "content": user_input}], system
        )
    except (RuntimeError, anthropic.APIError) as error:
        print(f"\n{error}. That message was dropped, so please try again.\n")
        continue
    print(f"\nIris: {reply}\n")
