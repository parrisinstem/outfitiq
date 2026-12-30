# Stage 03: Daily outfit

**Status:** built.

## What it does

One command suggests an outfit for today, from your own clothes and for the real weather.

```bash
uv run python 03-tools/daily_outfit.py work
```

The occasion can be `everyday`, `work`, `gym`, `dinner` or `event`. Set your city in `.env` first, as `OUTFITIQ_CITY=London`.

## How it works

1. **Get the weather:** code asks [Open-Meteo](https://open-meteo.com/) for today's forecast.
2. **Filter the wardrobe:** code keeps the items that suit the occasion, the season and the weather.
3. **Choose:** Claude picks a combination from what is left and explains why.
4. **Check:** code confirms every item is on the list and the outfit is complete. If not, it tells Claude what is wrong and asks once more.

The steps never change and Claude never decides what happens next. That makes this a workflow, not an agent.

## Why Claude doesn't call the tools yet

The weather and the wardrobe are needed every single time, so there is nothing for Claude to decide. Calling them from code is quicker, costs less and always happens. In stage 04, where the right next step depends on the conversation, the same functions become tools that Claude can call.

## Trying other cities

Put the city in front of the command. It applies to that run only, and `.env` stays the same.

```bash
OUTFITIQ_CITY="Tokyo" uv run python 03-tools/daily_outfit.py everyday
```

## The rules

| Rule | Value | Where |
|---|---|---|
| Wet day | 50% chance of rain or more | `weather.py` |
| Season | From the warmest point: below 10°C is winter, 10 to 17°C is spring and autumn, 18°C and over is summer | `weather.py` |
| Coat needed | The warmest point feels below 14°C | `weather.py` |
| Warm rain | Offers a coat only if it is marked `"waterproof": true` | `outfit.py` |
| Umbrella | Suggested on a wet day when no suitable coat is waterproof | `outfit.py` |
| Shoes on a wet day | Skips any marked `"suits_rain": false` | `outfit.py` |
| Coat on a wet day | One marked `"waterproof": true` comes first, whatever the occasion. If there is none, it says so. | `outfit.py` |
| Full outfit | Top and bottoms, or a dress or tracksuit, plus a hijab, shoes and any coat needed. One extra top can be layered. | `outfit.py` |
| Nothing tagged for the occasion | Hijabs, shoes and coats fall back to others that suit the season | `outfit.py` |

If a hijab, shoes or coat is needed but nothing suits, the outfit still appears and says what is missing.

## What went wrong

The first version was written before the wardrobe held real clothes. It didn't know about skirts, and it left out the hijab for dinner, because no hijab was tagged for dinner. The fallback rule came from that.

The first real run, on a cold day with a 96% chance of rain, chose a blazer as the coat. It was the only winter coat tagged for work, and the code never looked at whether a coat was waterproof. The answer also said the boots would keep the rain out, which nothing in the wardrobe says. Now waterproof coats come first on wet days, the script says when there isn't one, and Claude is told not to claim it.

Trying it in Sydney showed that seasons taken from the month are only right in the UK. At 24°C in December it chose winter clothes, plus a faux fur jacket because of the rain. Now the season comes from the temperature, and warm rain only brings out waterproof coats.

## Limits

- **No memory:** it can suggest the same outfit two days running. Planning the week comes in stage 04.
- **Weather allowance:** the free service limits requests per network address. A shared cloud server can run out because of other people's use.
- **City names:** it takes the first match, so check the country it prints.
- **The rules are starting points:** the temperatures and the 50% are sensible guesses, so change them if they don't suit you.
