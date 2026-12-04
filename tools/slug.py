"""A small helper that turns a title into a URL slug, using the standard library only."""

import re
import unicodedata

_REPLACEMENTS = {
    "ß": "ss",
    "ẞ": "ss",
    "æ": "ae",
    "Æ": "AE",
    "œ": "oe",
    "Œ": "OE",
    "ø": "o",
    "Ø": "O",
    "ł": "l",
    "Ł": "L",
    "đ": "d",
    "Đ": "D",
    "þ": "th",
    "Þ": "TH",
}

_DISALLOWED = re.compile(r"[^A-Za-z0-9 \-]")
_SEPARATORS = re.compile(r"[ \-]+")


def slugify(title: str, max_len: int = 40) -> str:
    """Return a lowercase, hyphen-separated ASCII slug of ``title``.

    The slug is at most ``max_len`` characters long, except that an empty result
    becomes "untitled" whatever ``max_len`` is.
    """
    # 1. Reject a length that cannot hold any character.
    if max_len < 1:
        raise ValueError("max_len must be at least 1")

    # 2. Turn every whitespace character into a space.
    text = "".join(" " if ch.isspace() else ch for ch in title)

    # 3. NFKD normalization, then drop the combining marks.
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))

    # 4. Transliterate letters that NFKD does not decompose.
    text = "".join(_REPLACEMENTS.get(ch, ch) for ch in text)

    # 5. Keep only ASCII letters, ASCII digits, spaces and hyphen-minus.
    text = _DISALLOWED.sub("", text)

    # 6. Lowercase, and collapse each run of spaces and hyphens into one hyphen.
    text = _SEPARATORS.sub("-", text.lower())

    # 7. Remove hyphens at the start and end.
    text = text.strip("-")

    # 8. Shorten to max_len, cutting at a hyphen where possible.
    if len(text) > max_len:
        head = text[: max_len + 1]
        cut = head.rfind("-")
        text = head[:cut] if cut != -1 else text[:max_len]
        text = text.rstrip("-")

    # 9. Fall back to "untitled" when nothing is left.
    return text or "untitled"
