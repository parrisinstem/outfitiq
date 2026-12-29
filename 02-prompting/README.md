# Stage 02: Photo tagging

**Status:** done. The prompts are scored on 11 real photos, and v4 is the default.

## What it does

You take a mirror photo of an outfit, or a photo of one item. Claude lists every piece of clothing in it. You check the list, and the items you keep are added to your wardrobe.

| File | Purpose |
|---|---|
| `tag_photo.py` | Tags one or more photos, and writes the items to `data/photos/review.json` |
| `add_reviewed.py` | Adds the items you checked to the wardrobe |
| `prompts/v1.txt` to `v4.txt` | Versions of the instructions: short, detailed, full outfits, and full outfits with fixes from the scores |
| `eval.py` | Scores each version against photos you labelled |

## How to run it

Put photos in `data/photos/`. Git ignores that folder. Mirror photos of a full outfit work, and so does one item laid flat. JPEG, PNG, WebP and iPhone HEIC files all work.

```bash
uv run python 02-prompting/tag_photo.py data/photos/*.HEIC
```

Open `data/photos/review.json`. Fix any mistakes, and delete items you already own or that appear twice. Then run:

```bash
uv run python 02-prompting/add_reviewed.py
```

## Scoring the prompts

Create `data/photos/labels.json` with your own answers for about 20 photos. Write one line for each item, so an outfit has several lines with the same photo:

```json
[
  {"photo": "outfit-1.jpg", "section": "coats", "colour": "camel"},
  {"photo": "outfit-1.jpg", "section": "hijabs", "colour": "sage", "texture": "chiffon"}
]
```

The allowed colours and textures are listed at the top of `src/outfitiq/tagging.py`. Then run:

```bash
uv run python 02-prompting/eval.py
```

It makes one call per photo for each version, prints every mistake, and gives four scores: `found` (your items that Claude spotted), `real` (its items that you had labelled), colour and texture. Label every item in a photo, or `real` will look too low. Write your labels before looking at Claude's answers, so they don't sway you.

## Results

11 mirror photos, with 23 items labelled by hand. Each version ran twice, so ranges show how much the score moves by itself.

| Score | v1 | v3 | v4 |
|---|---|---|---|
| `found` | 20 to 21 of 23 | 20 of 23 | 21 of 23 |
| `real` | 20 of 31, 21 of 30 | 20 of 30 | 21 of 24 |
| Colour | 17 of 20, 18 of 21 | 16 to 17 of 20 | 17 to 18 of 21 |
| Hijab texture | 3 of 3 | 2 to 3 of 3 | 2 to 3 of 3 |

v2 was scored once, on an earlier set of 21 labels. It found 14, because it was written for one item per photo.

v4 finds about as much as the others, but adds far fewer items that aren't there. It was written from the mistakes on these same photos, so its score is flattering until it is tried on new ones.

## How it works

1. The photo is turned upright, shrunk to 1024 pixels and saved afresh, which removes its location data.
2. Claude has to answer in a fixed format. It returns a list of items. Section, colour, texture and occasions come from set lists.
3. The code checks the answer, and you approve it before anything is saved.

## What went wrong

- **The first version expected one item per photo:** on 21 mirror photos of outfits, it rejected 7 and kept only one piece from most of the rest. With a list of items and prompt v3, every photo gave results: 77 items in total.
- **Some of the 77 were wrong:** a denim jacket and jeans were tagged as a jumpsuit, a top worn over another was missed, and the same slippers got four different names. That is why you check the list before saving.

- **More instructions weren't better by themselves:** v3 did no better than the one-line v1. Its rule that any head covering is a hijab tagged a bonnet in all six photos that had one. Scoring showed this, and v4 fixed most of it.
- **Some mistakes were in the labels:** two items had no label, and joggers were labelled as a tracksuit.

## Limits

- **Repeats are yours to spot:** each photo is tagged on its own, so the same jeans in three photos are listed three times. The review file sorts by section and colour to put them together.
- **Small test set:** with 23 items, one item is worth about 4 points out of 100. Treat small differences between versions as a tie.
- **Some bottoms are hard to tell apart in a photo:** v4 called white denim jeans and a long black skirt "wide-leg trousers" both times. Check the section when you review.
- **Colour depends on the light:** daylight gives better photos than a warm bulb.
- **Occasions and seasons are not scored:** two people could fairly disagree about them.
