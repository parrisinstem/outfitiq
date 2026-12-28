"""Checks that run without an API key and cost nothing."""

import json
import subprocess
from types import SimpleNamespace

import pytest

from outfitiq.claude import reply_text
from outfitiq.config import PROJECT_ROOT, WARDROBE_FILE


def block(kind, **fields):
    return SimpleNamespace(type=kind, **fields)


def test_reply_text_skips_thinking_blocks():
    message = SimpleNamespace(
        content=[block("thinking", thinking=""), block("text", text="Wear the camel coat.")],
        stop_reason="end_turn",
    )
    assert reply_text(message) == "Wear the camel coat."


def test_reply_text_says_why_when_there_is_no_text():
    message = SimpleNamespace(content=[block("thinking", thinking="")], stop_reason="max_tokens")
    with pytest.raises(RuntimeError, match="max_tokens"):
        reply_text(message)


def test_wardrobe_items_have_unique_ids():
    items = json.loads(WARDROBE_FILE.read_text(encoding="utf-8"))
    ids = [item["id"] for item in items]
    assert ids
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("path", [".env", ".env.local", "data/photos/coat.jpg"])
def test_private_files_are_ignored_by_git(path):
    result = subprocess.run(["git", "check-ignore", "-q", path], cwd=PROJECT_ROOT)
    assert result.returncode == 0
