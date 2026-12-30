# Stage 01: Wardrobe and first calls

**Status:** done.

## What it does

`stylist_chat.py` is a chat with Iris, a stylist who can see your wardrobe and suggests outfits from it. The other three scripts each show one idea it is built on.

| File | What it shows |
|---|---|
| `first_call.py` | One question, one answer |
| `multi_turn.py` | A conversation, where the script resends the history each time |
| `effort.py` | The same question at three effort levels, with the tokens each one used |
| `stylist_chat.py` | All of it together, plus your clothes |

## How to run it

Set up the project first (see the main README), then from the top folder:

```bash
uv run python 01-llm-basics/stylist_chat.py
```

## Adding your clothes

Clothes live in `data/wardrobe.json`, one section per type. To add a hijab, put a line like this inside the `hijabs` brackets, with a comma between items:

```json
{"id": "h1", "name": "Sage chiffon hijab", "colour": "sage", "texture": "chiffon", "occasions": ["work", "dinner"], "seasons": ["all"]}
```

Every item needs an `id` that nothing else uses, a `name`, a `colour`, a list of `occasions` and a list of `seasons`. The occasions are `everyday`, `work`, `gym`, `dinner` and `event`, and an item can have several. Hijabs also need a `texture`. These details are optional:

| Section | Optional detail |
|---|---|
| `tops` | `sleeves`: `"short"` or `"long"` |
| `dresses` | `length`: `"knee"`, `"midi"` or `"maxi"`, and `sleeves` |
| `skirts` | `length`: `"knee"`, `"midi"` or `"maxi"` |
| `jeans`, `trousers` | `fit`: any word, such as `"wide"` |
| `tracksuits` | `full_set`: `true` or `false` |
| `shoes` | `suits_rain`: `true` or `false` |
| `coats` | `waterproof`: `true` or `false` |

If something is missing or misspelt, the chat stops at the start and names the problem.

## How it works

1. `load_wardrobe()` reads the file and checks every item.
2. `build_system_prompt()` writes the clothes into the stylist's instructions.
3. The chat sends those instructions and the whole conversation with every message, because Claude remembers nothing between calls.

## Limits

- **Nothing enforces the rules yet:** the instructions tell Iris to suggest only your clothes, but the code does not check the answer. The daily outfit in stage 03 does.
- **The whole wardrobe goes with every message:** that is fine for a short list. Searching it comes with stage 04.
- **Iris doesn't know the weather or the date:** say so in your question for now.

## What went wrong

The first version had a `temperature.py` script. It crashed, because the Anthropic library no longer accepts a `temperature` setting. `effort.py` replaces it.
