"""The two things every script needs: a Claude client, and the text of a reply."""

import anthropic
from anthropic.types import Message
from dotenv import load_dotenv

from outfitiq.config import ENV_FILE


def get_client() -> anthropic.Anthropic:
    """Load the key from .env, then return a client that uses it."""
    load_dotenv(ENV_FILE)
    return anthropic.Anthropic()


def reply_text(message: Message) -> str:
    """Return the words in a reply.

    A reply is a list of blocks. The model may put a thinking block first, so
    pick out the text blocks by type instead of assuming the text is at [0].
    """
    text = "".join(block.text for block in message.content if block.type == "text")
    if not text:
        raise RuntimeError(f"Claude returned no text (stop reason: {message.stop_reason})")
    return text
