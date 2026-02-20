"""Tests for src/model/left_hand.py."""

from src.model.chord import parse_chord_symbol
from src.model.left_hand import LHPattern, generate_lh_notes
from src.model.note import LH_HIGH, LH_LOW, PitchClass


class TestGenerateLHNotes:
    def test_root_only(self):
        chord = parse_chord_symbol("C")
        notes = generate_lh_notes(chord, LHPattern.ROOT_ONLY)
        assert len(notes) == 1
        assert notes[0].pitch_class == PitchClass.C

    def test_root_fifth(self):
        chord = parse_chord_symbol("C")
        notes = generate_lh_notes(chord, LHPattern.ROOT_FIFTH)
        assert len(notes) == 2
        assert notes[0].pitch_class == PitchClass.C
        assert notes[1].pitch_class == PitchClass.G

    def test_root_octave(self):
        chord = parse_chord_symbol("C")
        notes = generate_lh_notes(chord, LHPattern.ROOT_OCTAVE)
        assert len(notes) == 2
        assert notes[0].pitch_class == PitchClass.C
        assert notes[1].pitch_class == PitchClass.C
        assert notes[1].midi - notes[0].midi == 12

    def test_slash_chord_uses_bass(self):
        chord = parse_chord_symbol("C/E")
        notes = generate_lh_notes(chord, LHPattern.ROOT_ONLY)
        assert notes[0].pitch_class == PitchClass.E

    def test_notes_in_lh_range(self):
        for sym in ["C", "F#", "Bb", "Am"]:
            chord = parse_chord_symbol(sym)
            notes = generate_lh_notes(chord)
            for n in notes:
                assert LH_LOW.midi <= n.midi <= LH_HIGH.midi, (
                    f"{sym}: note {n} out of LH range"
                )

    def test_default_pattern_is_root_fifth(self):
        chord = parse_chord_symbol("G")
        notes = generate_lh_notes(chord)
        assert len(notes) == 2
        assert notes[0].pitch_class == PitchClass.G
        assert notes[1].pitch_class == PitchClass.D
