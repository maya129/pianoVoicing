"""Foundation music types: PitchClass, Note, Interval."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class PitchClass(IntEnum):
    """The 12 pitch classes, C=0 through B=11."""
    C = 0
    Cs = 1   # C#/Db
    D = 2
    Ds = 3   # D#/Eb
    E = 4
    F = 5
    Fs = 6   # F#/Gb
    G = 7
    Gs = 8   # G#/Ab
    A = 9
    As = 10  # A#/Bb
    B = 11


# Mapping from note name strings to PitchClass
_NAME_TO_PC: dict[str, PitchClass] = {
    "C": PitchClass.C, "B#": PitchClass.C,
    "C#": PitchClass.Cs, "Db": PitchClass.Cs,
    "D": PitchClass.D,
    "D#": PitchClass.Ds, "Eb": PitchClass.Ds,
    "E": PitchClass.E, "Fb": PitchClass.E,
    "F": PitchClass.F, "E#": PitchClass.F,
    "F#": PitchClass.Fs, "Gb": PitchClass.Fs,
    "G": PitchClass.G,
    "G#": PitchClass.Gs, "Ab": PitchClass.Gs,
    "A": PitchClass.A,
    "A#": PitchClass.As, "Bb": PitchClass.As,
    "B": PitchClass.B, "Cb": PitchClass.B,
}

# Display names (prefer sharps)
_PC_TO_NAME: dict[PitchClass, str] = {
    PitchClass.C: "C", PitchClass.Cs: "C#",
    PitchClass.D: "D", PitchClass.Ds: "D#",
    PitchClass.E: "E", PitchClass.F: "F",
    PitchClass.Fs: "F#", PitchClass.G: "G",
    PitchClass.Gs: "G#", PitchClass.A: "A",
    PitchClass.As: "A#", PitchClass.B: "B",
}


def pitch_class_from_name(name: str) -> PitchClass:
    """Parse a note name like 'C#' or 'Eb' into a PitchClass."""
    pc = _NAME_TO_PC.get(name)
    if pc is None:
        raise ValueError(f"Unknown note name: {name!r}")
    return pc


def pitch_class_name(pc: PitchClass) -> str:
    """Return the display name for a PitchClass (e.g. 'C#')."""
    return _PC_TO_NAME[pc]


@dataclass(frozen=True, order=True)
class Note:
    """A concrete pitch: pitch class + octave = MIDI note number."""
    midi: int

    @classmethod
    def from_pitch(cls, pc: PitchClass, octave: int) -> Note:
        """Create a Note from pitch class and octave. C4 = MIDI 60."""
        return cls(midi=pc.value + (octave + 1) * 12)

    @property
    def pitch_class(self) -> PitchClass:
        return PitchClass(self.midi % 12)

    @property
    def octave(self) -> int:
        return (self.midi // 12) - 1

    @property
    def name(self) -> str:
        return f"{pitch_class_name(self.pitch_class)}{self.octave}"

    def __repr__(self) -> str:
        return f"Note({self.name})"

    def transpose(self, semitones: int) -> Note:
        """Return a new Note transposed by the given number of semitones."""
        return Note(midi=self.midi + semitones)


# Convenient constants for range boundaries
C2 = Note.from_pitch(PitchClass.C, 2)  # MIDI 36
C4 = Note.from_pitch(PitchClass.C, 4)  # MIDI 60 (middle C)
C6 = Note.from_pitch(PitchClass.C, 6)  # MIDI 84

# Right hand range
RH_LOW = C4
RH_HIGH = C6

# Left hand range
LH_LOW = C2
LH_HIGH = C4

# Max right hand span in semitones
MAX_RH_SPAN = 9
