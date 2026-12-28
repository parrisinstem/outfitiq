"""Ask the same question at three effort levels and compare.

Effort sets how much work the model puts in before and during its answer.
More effort usually means more tokens, which means more time and cost.

Run: uv run python 01-llm-basics/effort.py
"""

from outfitiq.claude import get_client, reply_text
from outfitiq.config import MAX_TOKENS, MODEL

PROMPT = "Suggest one outfit for a rainy winter day in the office. One short paragraph."

client = get_client()

for effort in ["low", "medium", "high"]:
    message = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        output_config={"effort": effort},
        messages=[{"role": "user", "content": PROMPT}],
    )
    print(f"\n--- effort={effort}, output tokens={message.usage.output_tokens} ---")
    print(reply_text(message))
