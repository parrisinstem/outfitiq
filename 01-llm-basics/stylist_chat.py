"""Chat with a stylist who knows your wardrobe.

This is multi_turn.py with one change: the instructions now include your clothes.

Run: uv run python 01-llm-basics/stylist_chat.py
"""

from outfitiq.claude import get_client, reply_text
from outfitiq.config import MAX_TOKENS, MODEL
from outfitiq.stylist import build_system_prompt
from outfitiq.wardrobe import load_wardrobe

wardrobe = load_wardrobe()
system_prompt = build_system_prompt(wardrobe)
client = get_client()
history = []

print(f"Iris can see {len(wardrobe.all_items())} items. Ask what to wear, or type 'quit'.\n")

while True:
    user_input = input("You: ").strip()
    if user_input.lower() == "quit":
        break
    if not user_input:
        continue

    history.append({"role": "user", "content": user_input})

    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system_prompt,
        messages=history,
    )
    history.append({"role": "assistant", "content": response.content})

    print(f"\nIris: {reply_text(response)}\n")
