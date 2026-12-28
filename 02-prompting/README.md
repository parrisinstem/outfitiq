# Stage 02: Photo tagging

**Status:** built. The prompts have not been scored on real photos yet.

## What it does

You take a photo of a piece of clothing. Claude works out what it is, and the script shows you the details. If they look right, it adds the item to your wardrobe.

| File | Purpose |
|---|---|
| `tag_photo.py` | Tags one photo, and asks before saving |
| `prompts/v1.txt`, `v2.txt` | Two versions of the instructions: one short, one detailed |
| `eval.py` | Scores each version against photos you labelled |

## How to run it

Put photos in `data/photos/`. Git ignores that folder. Lay each item flat, one per photo. JPEG, PNG, WebP and iPhone HEIC files all work.

```bash
uv run python 02-prompting/tag_photo.py data/photos/my-coat.jpg
```

## Scoring the prompts

Create `data/photos/labels.json` with your own answer for about 20 photos:

```json
[
  {"photo": "my-coat.jpg", "section": "coats", "colour": "camel"},
  {"photo": "hijab-1.jpg", "section": "hijabs", "colour": "sage", "texture": "chiffon"}
]
```

The allowed colours and textures are listed at the top of `src/outfitiq/tagging.py`. Then run:

```bash
uv run python 02-prompting/eval.py
```

It makes one call per photo for each version, prints every mistake, and gives a score for section, colour and texture. Write your labels before looking at Claude's answers, so they don't sway you.

## How it works

1. The photo is turned upright, shrunk to 1024 pixels and saved afresh, which removes its location data.
2. Claude has to answer in a fixed format. Section, colour, texture and occasions come from set lists.
3. The code checks the answer, and you approve it before anything is saved.

## Limits

- **Small test set:** with 20 photos, one photo is worth 5 points out of 100. Treat small differences between versions as a tie.
- **Colour depends on the light:** daylight gives better photos than a warm bulb.
- **Occasions and seasons are not scored:** two people could fairly disagree about them.
