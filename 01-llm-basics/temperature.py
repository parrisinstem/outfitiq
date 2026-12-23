"""
01 — Temperature experiment
---
Temperature controls how "creative" / random the output is.
0.0 = deterministic (same input → same output)
1.0 = more varied and creative

Run: python 01-llm-basics/temperature.py
"""

import anthropic
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent.parent / ".env")

client = anthropic.Anthropic()
model = "claude-haiku-4-5-20251001"


def chat(messages, system=None, temperature=1.0):
    params = {
        "model": model,
        "max_tokens": 1000,
        "messages": messages,
        "temperature": temperature,
    }
    if system:
        params["system"] = system

    message = client.messages.create(**params)
    return message.content[0].text


PROMPT = "Suggest one outfit for a first date. Be specific. One short paragraph."

for temp in [0.0, 0.5, 1.0]:
    print(f"\n--- temperature={temp} ---")
    print(chat([{"role": "user", "content": PROMPT}], temperature=temp))
