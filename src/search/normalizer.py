"""Normalize chord symbols to canonical form."""

from __future__ import annotations

import re


# Normalization rules: (pattern, replacement)
# Applied in order to the quality portion of the chord symbol
_QUALITY_NORMALIZATIONS: list[tuple[re.Pattern[str], str]] = [
    # maj7 variants (M7 is case-sensitive to avoid matching m7)
    (re.compile(r"^(Δ7?|M7|MA7)$"), "maj7"),
    (re.compile(r"^Maj7$", re.IGNORECASE), "maj7"),
    # min7 variants
    (re.compile(r"^(min7|Mi7|-7)$", re.IGNORECASE), "m7"),
    # minor variants
    (re.compile(r"^(min|Mi|-)$", re.IGNORECASE), "m"),
    # diminished variants
    (re.compile(r"^(°|o)$"), "dim"),
    # augmented variants
    (re.compile(r"^\+$"), "aug"),
    # dom7 stays as "7"
]


def _split_chord_symbol(symbol: str) -> tuple[str, str, str]:
    """Split a chord symbol into (root, quality, bass).

    Returns:
        (root, quality, bass) where bass may be empty string.
    """
    s = symbol.strip()

    # Handle unicode accidentals
    s = s.replace("♭", "b").replace("♯", "#")

    # Split off slash bass
    bass = ""
    slash_idx = s.rfind("/")
    if slash_idx > 0:
        bass_part = s[slash_idx + 1:]
        # Verify it looks like a note name
        if bass_part and bass_part[0].upper() in "ABCDEFG":
            bass = bass_part[0].upper()
            if len(bass_part) > 1 and bass_part[1] in "#b":
                bass += bass_part[1]
            s = s[:slash_idx]

    # Extract root
    if not s or s[0].upper() not in "ABCDEFG":
        return (s, "", bass)

    root = s[0].upper()
    rest = s[1:]
    if rest and rest[0] in "#b":
        root += rest[0]
        rest = rest[1:]

    return (root, rest, bass)


def normalize_chord(symbol: str) -> str:
    """Normalize a chord symbol to canonical form.

    Examples:
        CM7 → Cmaj7
        Cmin → Cm
        C° → Cdim
        C+ → Caug
        Bb-7 → Bbm7
    """
    root, quality, bass = _split_chord_symbol(symbol)

    if not root:
        return symbol  # Can't normalize, return as-is

    # Normalize quality
    normalized_quality = quality
    for pattern, replacement in _QUALITY_NORMALIZATIONS:
        if pattern.match(quality):
            normalized_quality = replacement
            break

    result = root + normalized_quality
    if bass:
        result += "/" + bass

    return result


def normalize_chord_list(symbols: list[str]) -> list[str]:
    """Normalize a list of chord symbols. Unknown symbols are kept as-is."""
    return [normalize_chord(s) for s in symbols]
