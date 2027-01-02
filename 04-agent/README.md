# Stage 04: Stylist chat and plan my week

**Status:** built.

## What it does

You chat with Iris, who can now check the weather, look through your clothes and save a plan for the week.

```bash
uv run python 04-agent/stylist_agent.py
```

Set your city in `.env` first, as `OUTFITIQ_CITY=London`. Then tell Iris what your week looks like:

> Plan my week. Office Monday to Wednesday, gym Thursday, dinner out on Friday.

If you'll be somewhere else, say where: "Tuesday's office day is in Birmingham." That day then uses Birmingham's weather.

A day can have several outfits, such as the office and then the gym. Lines in brackets show each tool Iris chooses to use, and what it asked for. The plan is saved in `data/week_plan.json`, which git ignores because it shows where you'll be and when.

## How it works

1. Your message goes to Claude with a description of four tools.
2. Claude either answers, or asks for one or more tools.
3. Code runs the tools and sends the results back.
4. Steps 2 and 3 repeat until Claude answers, or it has used 10 steps.

| Tool | What it does |
|---|---|
| `get_forecast` | The next seven days of weather, at home or in another city |
| `get_clothes_for_day` | The clothes that suit one day and occasion, using the filter from stage 03 |
| `search_wardrobe` | Finds clothes that match every word, such as "navy hijab" |
| `save_week_plan` | Checks a plan against the rules, then saves it |

## Why this one is an agent

Stage 03 always runs the same steps, so code decides them. Here the right next step depends on what you say. "Do I own anything navy?" needs one search. A week needs a forecast, a look at each day, and sometimes a second attempt. Writing fixed steps for every possible question isn't practical, so Claude decides.

Running stage 03 seven times wouldn't plan a week either. Each run knows nothing about the others, so it could choose the same top every day.

## What stops it going wrong

- **Ten steps at most:** a confused agent stops, instead of running up a bill.
- **Checks before saving:** code confirms that every item is yours and suits the day, each outfit is complete, and no top, dress or tracksuit is worn two days running when there is another choice. If not, nothing is saved and Claude is told what to fix.
- **Few powers:** the only thing it can change is the week plan. It can't edit the wardrobe.
- **Failures are answers:** if the weather service is down, Claude is told, so it can explain.

## What went wrong

The first real week asked for nine outfits: the office on five days, the gym on three of them and a birthday dinner. Only five were saved, because a plan could hold one outfit per date. Iris had to drop the rest, and didn't mention all of them. Now a day can have an outfit for each occasion, and code tells Iris about anything it looked up but left out.

## Scoring it

```bash
uv run python 04-agent/eval.py
```

This gives Iris three made-up weeks from `weeks.json`, with made-up clothes and weather, and counts how many of the outfits asked for end up in the plan. It needs an API key, because it calls the real Claude. Your own wardrobe and plan aren't used.

It counts what is missing because code can't prevent that. Code can refuse a bad outfit, but a plan that quietly leaves out Wednesday's gym kit passes every rule. The first week is close to the real one that went wrong. In the last one, Iris isn't told enough and should ask a question, not save a plan.

No scores are recorded yet.

## Where the code is

`agent.py` holds the loop, `agent_tools.py` the four tools, and `plan.py` the rules for a week.

## Limits

- **Only saved plans are checked:** an outfit Iris suggests in conversation isn't checked by code.
- **Seven days:** it can't look further ahead.
- **It forgets when you quit:** the saved plan stays, but Iris doesn't read it next time.
- **Taste isn't scored:** the score counts outfits that are missing or weren't asked for. It doesn't say whether they look good.
