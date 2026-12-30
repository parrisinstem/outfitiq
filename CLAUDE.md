# Outfit IQ

An AI stylist built on the Claude API: it knows my wardrobe, checks the weather and my week, and suggests outfits. I'm building it in public, stage by stage, alongside Anthropic Academy's "Building with the Claude API" course, to learn LLMs, prompting, tool use, agents and MCP.

## How to help me

- I'm learning. Write the code, then explain what it does and why it is built that way.
- Point out bugs and bad practice, and say why.
- Keep the code simple: plain Python, no frameworks unless I ask.

## Structure
- src/outfitiq/: code shared by the stages (settings, Claude client, wardrobe, stylist prompt, photo tagging, scoring, weather, daily outfit)
- 01-llm-basics/: first calls, multi-turn chat, effort, stylist chat
- 02-prompting/: tag_photo.py, eval.py, and prompt versions in prompts/
- 03-tools/: daily_outfit.py, a workflow using weather (Open-Meteo) and a filtered wardrobe
- 04-agent/: stylist chat and weekly planner, max 10 steps
- 05-mcp-server/: wardrobe MCP server
- data/wardrobe.json: my clothes, one section per type
- data/test/wardrobe.json: made-up clothes. Use with OUTFITIQ_DATA=data/test.
- tests/: must run without an API key
- Each stage folder has a README: what it does, how to run it, what went wrong.

## Rules
- Never commit .env or API keys.
- Home city goes in .env as OUTFITIQ_CITY, never in the code.
- Photos stay in data/photos/, which git ignores.
- Use uv: `uv sync`, `uv run`, `uv add`. Commit uv.lock.
- One branch and one pull request per stage. Small commits with clear messages.
