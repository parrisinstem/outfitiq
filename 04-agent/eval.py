"""Score the week planner on the made-up weeks in weeks.json.

Run: uv run python 04-agent/eval.py
It uses the made-up wardrobe and made-up weather, and never touches your real plan.
Each week makes up to ten Claude calls.
"""

import tempfile
from pathlib import Path

import anthropic

from outfitiq.agent import run_turn, system_prompt
from outfitiq.agent_tools import StylistTools
from outfitiq.claude import get_client
from outfitiq.config import PROJECT_ROOT
from outfitiq.plan_evals import MONDAY, compare, load_weeks, planned
from outfitiq.wardrobe import load_wardrobe

client = get_client()
wardrobe = load_wardrobe(PROJECT_ROOT / "data" / "test" / "wardrobe.json")
weeks = load_weeks()
perfect = 0

for week in weeks:
    print(f"\n=== {week.name} ===")
    with tempfile.TemporaryDirectory() as folder:
        plan_file = Path(folder) / "week_plan.json"
        tools = StylistTools(wardrobe, "Testville", plan_file)
        tools.forecasts["testville"] = week.forecast()  # already filled in, so no real forecast is fetched
        try:
            reply, _ = run_turn(
                client, tools, [{"role": "user", "content": week.message}], system_prompt(MONDAY)
            )
        except (RuntimeError, anthropic.APIError) as error:
            print(f"Did not finish: {error}")
            continue
        missing, extra = compare(week, planned(plan_file))

    print(f"planned: {len(week.wants) - len(missing)}/{len(week.wants)} of what was asked for")
    for outfit in missing:
        print(f"  missing: {outfit}")
    for outfit in extra:
        print(f"  not asked for: {outfit}")
    print(f"Iris: {reply}")
    perfect += not missing and not extra

print(f"\n{perfect}/{len(weeks)} weeks planned exactly as asked")
