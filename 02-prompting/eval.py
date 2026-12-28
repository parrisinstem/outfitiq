"""Score each prompt version against photos you labelled by hand.

Run: uv run python 02-prompting/eval.py          every version
     uv run python 02-prompting/eval.py v2       just one
Each version makes one Claude call per photo.
"""

import sys

from outfitiq.claude import get_client
from outfitiq.evals import LABELS_FILE, load_labels, mistakes, summarise
from outfitiq.tagging import prompt_versions, tag_photo

if not LABELS_FILE.exists():
    sys.exit("Label some photos first. The stage 02 README shows how.")

labels = load_labels()
client = get_client()

for version in sys.argv[1:] or prompt_versions():
    results = []
    tokens_in = tokens_out = 0
    print(f"\n=== {version}: {len(labels)} photos ===")
    for label in labels:
        tags, usage = tag_photo(client, label.path, version)
        tokens_in += usage.input_tokens
        tokens_out += usage.output_tokens
        results.append((label, tags))
        for mistake in mistakes(label, tags):
            print(f"  {label.photo}: {mistake}")
    for detail, (right, total) in summarise(results).items():
        print(f"{detail}: {right}/{total} right")
    print(f"tokens: {tokens_in} in, {tokens_out} out")
