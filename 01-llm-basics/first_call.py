"""The simplest possible call: send one message, get one reply.

Run: uv run python 01-llm-basics/first_call.py
"""

from outfitiq.claude import get_client, reply_text
from outfitiq.config import MAX_TOKENS, MODEL

client = get_client()

message = client.messages.create(
    model=MODEL,
    max_tokens=MAX_TOKENS,
    messages=[
        {"role": "user", "content": "What's the difference between a trench coat and a mac?"}
    ],
)

print(reply_text(message))
