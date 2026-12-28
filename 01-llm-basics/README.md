# Stage 01: Wardrobe and first calls

**Status:** in progress. The three scripts below work on their own. Connecting them to the wardrobe comes next.

## What it does

| File | What it shows |
|---|---|
| `first_call.py` | One question, one answer |
| `multi_turn.py` | A conversation, where the script resends the history each time |
| `effort.py` | The same question at three effort levels, with the tokens each one used |

## How to run it

Set up the project first (see the main README), then from the top folder:

```bash
uv run python 01-llm-basics/first_call.py
uv run python 01-llm-basics/multi_turn.py
uv run python 01-llm-basics/effort.py
```

## Things to notice

- **The API is stateless:** Claude remembers nothing between calls. The `history` list is the whole memory.
- **`system` is separate from `messages`:** it sets how the stylist behaves and is not a turn in the conversation.
- **A reply is a list of blocks:** a thinking block can come before the text, so the code looks for text by type.

## What went wrong

The first version had a `temperature.py` script. It crashed, because the Anthropic library no longer accepts a `temperature` setting. `effort.py` replaces it.
