"""
01 — First API call
Course: Building with the Claude API
---
The simplest possible call: send a message, get a reply.
Run: python 01-llm-basics/first_call.py
"""

import anthropic
from dotenv import load_dotenv
from pathlib import Path

# Always load .env from the repo root, regardless of where you run the script from
load_dotenv(Path(__file__).parent.parent / ".env")

client = anthropic.Anthropic()

message = client.messages.create(
    model="claude-haiku-4-5-20251001",  # cheapest model — good for practice
    max_tokens=256,
    messages=[
        {"role": "user", "content": "What's the difference between a trench coat and a mac?"}
    ],
)

# message.content is a list of content blocks; [0].text is the text
print(message.content[0].text)
