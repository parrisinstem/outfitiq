# Outfit IQ

An AI stylist built on the Claude API: it knows my wardrobe, checks the weather and my week, and suggests outfits. I'm building it in public, stage by stage, alongside Anthropic Academy's "Building with the Claude API" course, to learn LLMs, prompting, tool use, agents and MCP for forward deployed engineering interviews.

## How to help me

- I'm learning. Explain concepts and review my code; 
- When I'm stuck, give a hint or a small snippet first, and explain each line.
- Point out bugs and bad practice, and say why.
- Keep the code simple: plain Python, no frameworks unless I ask.

## Structure
- 01-llm-basics/ — first calls, multi-turn chat, temperature
- 02-prompting/ — prompt v1–v5 in prompts/, run_prompt.py, eval.py
- 03-tools/ — get_weather (Open-Meteo) and search_wardrobe tools
- 04-agent/ — weekly outfit planner agent, max 10 steps
- 05-mcp-server/ — wardrobe MCP server
- data/wardrobe.json — my clothes
- Each stage folder has a README: what it does, how to run it, what went wrong, what I learned.

## Rules
- Never commit .env or API keys.
- Python 3.10+, virtual environment in .venv, dependencies in requirements.txt.
- Small commits with clear messages.