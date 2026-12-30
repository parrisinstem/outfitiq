# Outfit IQ

Outfit IQ is an AI stylist that knows what is in your wardrobe. Ask it what to wear and it suggests an outfit from clothes you already own, suited to the weather and your plans.

## The idea

Most style advice assumes you will buy something new. Outfit IQ starts with what you have. You tell it about your clothes once, and it then helps in three ways:

- **Today:** what to wear, given the weather
- **This week:** seven outfits planned around your diary
- **Any time:** a chat with a stylist who has seen your wardrobe

It is being built in small stages, and each one works on its own.

| Stage | What it adds | Status |
|---|---|---|
| 00 Clean start | Python project, tests, protected keys | Done |
| [01 Wardrobe and first calls](01-llm-basics/) | A chat with a stylist who knows your clothes | Done |
| [02 Photo tagging](02-prompting/) | A photo becomes a wardrobe entry | Done |
| [03 Daily outfit](03-tools/) | Today's outfit for the real weather | Built |
| [04 Chat and plan my week](04-agent/) | An agent that plans seven days | Built |
| [05 Wardrobe server](05-mcp-server/) | Other apps can search the wardrobe | Built |

Suggestions from shops, for things you don't own, are planned for a later version.

## Run it yourself

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs Python and the libraries for you, and an [Anthropic API key](https://platform.claude.com/).

```bash
git clone https://github.com/parrisinstem/outfitiq.git
cd outfitiq
uv sync
cp .env.example .env        # then add your key and city to .env
uv run python 01-llm-basics/stylist_chat.py
uv run python 03-tools/daily_outfit.py work
```

If you use the [ant command line tool](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart), `ant auth login` works in place of a key. Delete the empty `ANTHROPIC_API_KEY` line from `.env` if you go that way.

Run the tests with `uv run pytest`. They need no key and cost nothing.

### Try it with made-up clothes

`data/test/wardrobe.json` holds invented items covering every occasion, temperature and rain. Put the setting in front of any command to use it. The real wardrobe and week plan are left alone.

```bash
OUTFITIQ_DATA=data/test uv run python 03-tools/daily_outfit.py dinner
```

## How the code is organised

```
src/outfitiq/       Shared code: settings, Claude client, wardrobe, stylist, photo tagging, scoring, weather, daily outfit
01-llm-basics/ …    One folder per stage: scripts to run, and a README
data/wardrobe.json  The clothes
data/test/          Made-up clothes for testing
tests/              Checks that run without calling Claude
```

## Design decisions

**One place for the model name:** Every script reads it from `config.py`, so trying a different model is a one-line change.

**Exact versions, locked:** `uv.lock` records the exact version of every library. An earlier version of this project broke because a library update removed a setting it relied on.

**A section for each type of clothing:** Hijabs, tops, dresses, skirts, jeans, trousers, tracksuits, shoes and coats each have their own section and details. The file is checked when it loads, so a typo is reported straight away.

**Code sets the rules, Claude has the taste:** For the daily outfit, code picks out the clothes that suit the day and checks the final answer. Claude only chooses the combination. That keeps the rules reliable and the advice human.

**An agent only where one is needed:** The daily outfit follows fixed steps. A week doesn't, because each day depends on your diary and on the days before it, so there Claude chooses which tools to use. It gets ten steps at most, and code checks the plan before saving it.

**Other apps can look but not change:** The wardrobe server gives apps such as Claude Desktop a way to search the clothes and see what suits a day. It has no tool that edits or saves anything.

**A person approves every tag:** Claude suggests the details from a photo, and nothing is saved until you say yes.

**Occasions are tags, not sections:** One pair of trousers can suit both work and dinner. A tag lets it belong to both without being listed twice.

**A JSON file, not a database:** One person's wardrobe is a short list. A file is easy to read and edit, and can be replaced later if the project outgrows it.

**Photos lose their hidden details:** Each photo is shrunk and saved afresh before it goes to Claude, which removes its location data.

**Keys and photos never reach git:** `.env` and `data/photos/` are ignored, and a test checks that they stay that way.

## The first version

Outfit IQ began as a Next.js web app. It is kept for reference on the [`prototype`](https://github.com/parrisinstem/outfitiq/tree/prototype) branch. It is no longer maintained, so please don't deploy it.
