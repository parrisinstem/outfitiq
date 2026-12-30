"""Settings shared by every stage, kept in one place."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"
WARDROBE_FILE = PROJECT_ROOT / "data" / "wardrobe.json"
WEEK_PLAN_FILE = PROJECT_ROOT / "data" / "week_plan.json"

# Changing the model here changes it everywhere.
MODEL = "claude-haiku-5-5"

# The limit covers the model's private thinking as well as its reply,
# so a small number can cut the answer off.
MAX_TOKENS = 4000

# A week of outfits is a longer answer than one.
AGENT_MAX_TOKENS = 8000

# How many times the agent may call Claude for one message from you.
MAX_STEPS = 10
