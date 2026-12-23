"""
01 — Multi-turn chat (conversation history)
---
Claude has no memory between calls — you have to pass the full
conversation history every time. This file shows the pattern.
Run: python 01-llm-basics/multi_turn.py
"""

import anthropic
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent.parent / ".env")

client = anthropic.Anthropic()

# We build this list up ourselves — it IS the memory
history = []

print("Chat with your stylist (type 'quit' to exit)\n")

while True:
    user_input = input("You: ").strip()
    if user_input.lower() == "quit":
        break

    # Add the new user message to history
    history.append({"role": "user", "content": user_input})

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=256,
        system="You are a friendly personal stylist. Keep answers short.",
        messages=history,  # <-- the whole conversation every time
    )

    reply = response.content[0].text

    # Add Claude's reply so the next turn has full context
    history.append({"role": "assistant", "content": reply})

    print(f"\nStylist: {reply}\n")
