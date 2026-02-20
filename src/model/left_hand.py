"""Left hand accompaniment pattern generation."""

from __future__ import annotations

from enum import Enum

from .chord import Chord
from .note import LH_HIGH, LH_LOW, Note, PitchClass


class LHPattern(Enum):
    """Available left hand patterns."""
    ROOT_ONLY = "root_only"
    ROOT_FIFTH = "root_fifth"
    ROOT_OCTAVE = "root_octave"


def _find_bass_note(pc: PitchClass, low: Note = LH_LOW, high: Note = LH_HIGH) -> Note:
    """Find the lowest occurrence of a pitch class within the LH range."""
    for octave in range(-1, 10):
        midi = pc.value + (octave + 1) * 12
        if low.midi <= midi <= high.midi:
            return Note(midi=midi)
    raise ValueError(f"No valid bass note for {pc} in range {low}-{high}")


def generate_lh_notes(
    chord: Chord,
    pattern: LHPattern = LHPattern.ROOT_FIFTH,
) -> tuple[Note, ...]:
    """Generate left hand notes for a chord.

    Uses the chord's bass note (for slash chords) or root.
    """
    bass_pc = chord.bass if chord.bass is not None else chord.root
    bass = _find_bass_note(bass_pc)

    if pattern == LHPattern.ROOT_ONLY:
        return (bass,)

    if pattern == LHPattern.ROOT_FIFTH:
        fifth_pc = PitchClass((chord.root.value + 7) % 12)
        # Place fifth above the bass
        fifth_midi = fifth_pc.value + (bass.octave + 1) * 12
        if fifth_midi <= bass.midi:
            fifth_midi += 12
        if fifth_midi <= LH_HIGH.midi:
            return (bass, Note(midi=fifth_midi))
        return (bass,)  # Fall back to root only if fifth is out of range

    if pattern == LHPattern.ROOT_OCTAVE:
        octave_up = Note(midi=bass.midi + 12)
        if octave_up.midi <= LH_HIGH.midi:
            return (bass, octave_up)
        return (bass,)

    return (bass,)
