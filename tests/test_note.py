"""Tests for src/model/note.py."""

import pytest

from src.model.note import (
    C2, C4, C6, LH_HIGH, LH_LOW, MAX_RH_SPAN, Note, PitchClass, RH_HIGH,
    RH_LOW, pitch_class_from_name, pitch_class_name,
)


class TestPitchClass:
    def test_values(self):
        assert PitchClass.C == 0
        assert PitchClass.Cs == 1
        assert PitchClass.B == 11

    def test_from_name(self):
        assert pitch_class_from_name("C") == PitchClass.C
        assert pitch_class_from_name("C#") == PitchClass.Cs
        assert pitch_class_from_name("Db") == PitchClass.Cs
        assert pitch_class_from_name("Bb") == PitchClass.As
        assert pitch_class_from_name("F#") == PitchClass.Fs

    def test_from_name_invalid(self):
        with pytest.raises(ValueError):
            pitch_class_from_name("X")

    def test_name_roundtrip(self):
        for pc in PitchClass:
            name = pitch_class_name(pc)
            assert pitch_class_from_name(name) == pc


class TestNote:
    def test_middle_c(self):
        c4 = Note.from_pitch(PitchClass.C, 4)
        assert c4.midi == 60
        assert c4.pitch_class == PitchClass.C
        assert c4.octave == 4
        assert c4.name == "C4"

    def test_from_midi(self):
        n = Note(midi=69)  # A4
        assert n.pitch_class == PitchClass.A
        assert n.octave == 4
        assert n.name == "A4"

    def test_transpose(self):
        c4 = Note.from_pitch(PitchClass.C, 4)
        d4 = c4.transpose(2)
        assert d4.midi == 62
        assert d4.name == "D4"

    def test_ordering(self):
        c4 = Note.from_pitch(PitchClass.C, 4)
        e4 = Note.from_pitch(PitchClass.E, 4)
        assert c4 < e4

    def test_range_constants(self):
        assert RH_LOW == C4
        assert RH_LOW.midi == 60
        assert RH_HIGH == C6
        assert RH_HIGH.midi == 84
        assert LH_LOW == C2
        assert LH_LOW.midi == 36
        assert LH_HIGH == C4
        assert MAX_RH_SPAN == 9
