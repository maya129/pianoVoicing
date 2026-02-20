"""Chord types, templates, and symbol parsing."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from .note import PitchClass, pitch_class_from_name


class ChordType(Enum):
    """Supported chord types for v1."""
    MAJOR = "MAJOR"
    MINOR = "MINOR"
    DIM = "DIM"
    AUG = "AUG"
    DOM7 = "DOM7"
    MAJ7 = "MAJ7"
    MIN7 = "MIN7"


def _load_templates() -> dict[ChordType, tuple[int, ...]]:
    """Load chord interval templates from data/chord_templates.json."""
    data_path = Path(__file__).resolve().parent.parent.parent / "data" / "chord_templates.json"
    with open(data_path) as f:
        raw = json.load(f)
    return {ChordType(k): tuple(v) for k, v in raw.items()}


CHORD_TEMPLATES: dict[ChordType, tuple[int, ...]] = _load_templates()


@dataclass(frozen=True)
class Chord:
    """A chord: root pitch class + type, optional bass note for slash chords."""
    root: PitchClass
    chord_type: ChordType
    bass: PitchClass | None = None

    @property
    def intervals(self) -> tuple[int, ...]:
        return CHORD_TEMPLATES[self.chord_type]

    @property
    def note_count(self) -> int:
        return len(self.intervals)

    def __repr__(self) -> str:
        from .note import pitch_class_name
        name = pitch_class_name(self.root) + _CHORD_TYPE_SUFFIX[self.chord_type]
        if self.bass is not None:
            name += "/" + pitch_class_name(self.bass)
        return name


# Suffix used for display
_CHORD_TYPE_SUFFIX: dict[ChordType, str] = {
    ChordType.MAJOR: "",
    ChordType.MINOR: "m",
    ChordType.DIM: "dim",
    ChordType.AUG: "aug",
    ChordType.DOM7: "7",
    ChordType.MAJ7: "maj7",
    ChordType.MIN7: "m7",
}

# Patterns for chord quality detection, ordered longest-match-first
_QUALITY_PATTERNS: list[tuple[re.Pattern[str], ChordType]] = [
    (re.compile(r"^maj7", re.IGNORECASE), ChordType.MAJ7),
    (re.compile(r"^Δ7?"), ChordType.MAJ7),
    (re.compile(r"^M7"), ChordType.MAJ7),
    (re.compile(r"^min7", re.IGNORECASE), ChordType.MIN7),
    (re.compile(r"^m7"), ChordType.MIN7),
    (re.compile(r"^-7"), ChordType.MIN7),
    (re.compile(r"^dim", re.IGNORECASE), ChordType.DIM),
    (re.compile(r"^°"), ChordType.DIM),
    (re.compile(r"^aug", re.IGNORECASE), ChordType.AUG),
    (re.compile(r"^\+(?!$)"), ChordType.AUG),  # + followed by something or alone
    (re.compile(r"^\+$"), ChordType.AUG),
    (re.compile(r"^7"), ChordType.DOM7),
    (re.compile(r"^min", re.IGNORECASE), ChordType.MINOR),
    (re.compile(r"^m(?!a)", re.IGNORECASE), ChordType.MINOR),  # m but not ma(j)
    (re.compile(r"^-(?!7)"), ChordType.MINOR),
]


def parse_chord_symbol(symbol: str) -> Chord:
    """Parse a chord symbol string like 'Cmaj7', 'F#m', 'Bb7/D' into a Chord.

    Raises ValueError for unparseable symbols.
    """
    s = symbol.strip()
    if not s:
        raise ValueError("Empty chord symbol")

    # Parse root note
    if len(s) >= 2 and s[1] in ("#", "b"):
        root_str = s[:2]
        remainder = s[2:]
    elif s[0].upper() in "ABCDEFG":
        root_str = s[0].upper()
        remainder = s[1:]
    else:
        raise ValueError(f"Cannot parse root from chord symbol: {symbol!r}")

    # Handle unicode flat
    root_str = root_str.replace("♭", "b").replace("♯", "#")
    root = pitch_class_from_name(root_str)

    # Check for slash chord bass note
    bass: PitchClass | None = None
    slash_idx = remainder.find("/")
    if slash_idx >= 0:
        bass_str = remainder[slash_idx + 1:].strip()
        bass_str = bass_str.replace("♭", "b").replace("♯", "#")
        if bass_str:
            bass = pitch_class_from_name(bass_str)
        remainder = remainder[:slash_idx]

    # Parse chord quality
    remainder = remainder.strip()
    if not remainder:
        return Chord(root=root, chord_type=ChordType.MAJOR, bass=bass)

    for pattern, chord_type in _QUALITY_PATTERNS:
        if pattern.match(remainder):
            return Chord(root=root, chord_type=chord_type, bass=bass)

    raise ValueError(f"Unknown chord quality in symbol: {symbol!r} (remainder: {remainder!r})")
