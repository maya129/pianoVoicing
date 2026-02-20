"""Voicing generation: enumerate valid right-hand voicings for a chord."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product

from .chord import Chord
from .note import MAX_RH_SPAN, Note, RH_HIGH, RH_LOW


@dataclass(frozen=True)
class Voicing:
    """A set of concrete notes for one hand, sorted low to high."""
    notes: tuple[Note, ...]

    @property
    def lowest(self) -> Note:
        return self.notes[0]

    @property
    def highest(self) -> Note:
        return self.notes[-1]

    @property
    def span(self) -> int:
        """Span in semitones between lowest and highest note."""
        return self.highest.midi - self.lowest.midi

    @property
    def size(self) -> int:
        return len(self.notes)

    def midi_tuple(self) -> tuple[int, ...]:
        """Return MIDI note numbers as a tuple."""
        return tuple(n.midi for n in self.notes)

    def __repr__(self) -> str:
        return f"Voicing({', '.join(n.name for n in self.notes)})"


def enumerate_voicings(
    chord: Chord,
    low: Note = RH_LOW,
    high: Note = RH_HIGH,
    max_span: int = MAX_RH_SPAN,
) -> list[Voicing]:
    """Generate all valid voicings for a chord within the given range and span constraint.

    Each voicing contains all chord tones (in some octave placement)
    where every note is within [low, high] and the span between lowest
    and highest note is <= max_span.
    """
    intervals = chord.intervals
    root_pc = chord.root.value

    # For each interval, find all concrete MIDI notes in range
    candidates_per_tone: list[list[int]] = []
    for interval in intervals:
        pc = (root_pc + interval) % 12
        notes_for_tone: list[int] = []
        # Find all octave placements of this pitch class within range
        for octave in range(-1, 10):
            midi = pc + (octave + 1) * 12
            if low.midi <= midi <= high.midi:
                notes_for_tone.append(midi)
        candidates_per_tone.append(notes_for_tone)

    # Generate all combinations, filter by span and ordering
    voicings: list[Voicing] = []
    for combo in product(*candidates_per_tone):
        sorted_midi = tuple(sorted(combo))
        # Check no duplicate MIDI values (can happen with enharmonics)
        if len(set(sorted_midi)) < len(sorted_midi):
            continue
        span = sorted_midi[-1] - sorted_midi[0]
        if span <= max_span:
            voicings.append(Voicing(notes=tuple(Note(m) for m in sorted_midi)))

    # Deduplicate (same notes can arise from different orderings)
    seen: set[tuple[int, ...]] = set()
    unique: list[Voicing] = []
    for v in voicings:
        key = v.midi_tuple()
        if key not in seen:
            seen.add(key)
            unique.append(v)

    return unique
