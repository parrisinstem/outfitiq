# 01 — LLM Basics

## What it does
Three scripts covering the fundamentals of the Claude Messages API.

| File | Concept |
|---|---|
| `first_call.py` | Single-turn API call, reading the response |
| `multi_turn.py` | Maintaining conversation history manually |
| `temperature.py` | How temperature affects output creativity |

## How to run

```bash
# from repo root
python 01-llm-basics/first_call.py
python 01-llm-basics/multi_turn.py
python 01-llm-basics/temperature.py
```

## Key things to notice

- `client.messages.create()` returns a `Message` object; the text lives at `response.content[0].text`
- The API is **stateless** — you pass the full `messages` list every call
- `system` is separate from `messages`; it sets the AI's behaviour, not part of the conversation turns
- Lower temperature = more predictable; higher = more varied

## What went wrong / what I learned

*(fill this in as you go)*
