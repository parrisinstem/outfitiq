"""A chat that remembers what was said.

Claude keeps nothing between calls, so the script sends the whole
conversation every time.

Run: uv run python 01-llm-basics/multi_turn.py
"""

from outfitiq.claude import get_client, reply_text
from outfitiq.config import MAX_TOKENS, MODEL

client = get_client()

# This list is the memory.
history = []

print("Chat with your stylist (type 'quit' to exit)\n")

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
        system="You are a friendly personal stylist. Keep answers short.",
        messages=history,
    )

    # Keep the full reply, including any thinking blocks, exactly as it came back.
    history.append({"role": "assistant", "content": response.content})

    print(f"\nStylist: {reply_text(response)}\n")
