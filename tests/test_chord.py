"""Tests for src/model/chord.py."""

import pytest

from src.model.chord import CHORD_TEMPLATES, Chord, ChordType, parse_chord_symbol
from src.model.note import PitchClass


class TestChordTemplates:
    def test_all_types_loaded(self):
        for ct in ChordType:
            assert ct in CHORD_TEMPLATES

    def test_major_intervals(self):
        assert CHORD_TEMPLATES[ChordType.MAJOR] == (0, 4, 7)

    def test_minor_intervals(self):
        assert CHORD_TEMPLATES[ChordType.MINOR] == (0, 3, 7)

    def test_dom7_intervals(self):
        assert CHORD_TEMPLATES[ChordType.DOM7] == (0, 4, 7, 10)

    def test_maj7_intervals(self):
        assert CHORD_TEMPLATES[ChordType.MAJ7] == (0, 4, 7, 11)

    def test_triads_have_3_notes(self):
        for ct in [ChordType.MAJOR, ChordType.MINOR, ChordType.DIM, ChordType.AUG]:
            assert len(CHORD_TEMPLATES[ct]) == 3

    def test_sevenths_have_4_notes(self):
        for ct in [ChordType.DOM7, ChordType.MAJ7, ChordType.MIN7]:
            assert len(CHORD_TEMPLATES[ct]) == 4


class TestParseChordSymbol:
    def test_major(self):
        c = parse_chord_symbol("C")
        assert c.root == PitchClass.C
        assert c.chord_type == ChordType.MAJOR
        assert c.bass is None

    def test_minor(self):
        c = parse_chord_symbol("Am")
        assert c.root == PitchClass.A
        assert c.chord_type == ChordType.MINOR

    def test_minor_alt_notations(self):
        for sym in ["Amin", "Amin", "A-"]:
            c = parse_chord_symbol(sym)
            assert c.chord_type == ChordType.MINOR, f"Failed for {sym}"

    def test_dom7(self):
        c = parse_chord_symbol("G7")
        assert c.root == PitchClass.G
        assert c.chord_type == ChordType.DOM7

    def test_maj7_variants(self):
        for sym in ["Cmaj7", "CM7", "CΔ7"]:
            c = parse_chord_symbol(sym)
            assert c.chord_type == ChordType.MAJ7, f"Failed for {sym}"

    def test_min7(self):
        for sym in ["Dm7", "Dmin7", "D-7"]:
            c = parse_chord_symbol(sym)
            assert c.root == PitchClass.D
            assert c.chord_type == ChordType.MIN7, f"Failed for {sym}"

    def test_diminished(self):
        for sym in ["Bdim", "B°"]:
            c = parse_chord_symbol(sym)
            assert c.chord_type == ChordType.DIM, f"Failed for {sym}"

    def test_augmented(self):
        for sym in ["Caug", "C+"]:
            c = parse_chord_symbol(sym)
            assert c.chord_type == ChordType.AUG, f"Failed for {sym}"

    def test_sharp_root(self):
        c = parse_chord_symbol("F#m")
        assert c.root == PitchClass.Fs
        assert c.chord_type == ChordType.MINOR

    def test_flat_root(self):
        c = parse_chord_symbol("Bb7")
        assert c.root == PitchClass.As
        assert c.chord_type == ChordType.DOM7

    def test_slash_chord(self):
        c = parse_chord_symbol("C/E")
        assert c.root == PitchClass.C
        assert c.chord_type == ChordType.MAJOR
        assert c.bass == PitchClass.E

    def test_slash_chord_with_quality(self):
        c = parse_chord_symbol("Am7/G")
        assert c.root == PitchClass.A
        assert c.chord_type == ChordType.MIN7
        assert c.bass == PitchClass.G

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            parse_chord_symbol("")

    def test_invalid_raises(self):
        with pytest.raises(ValueError):
            parse_chord_symbol("XYZ")

    def test_repr(self):
        c = parse_chord_symbol("Cmaj7")
        assert repr(c) == "Cmaj7"

        c2 = parse_chord_symbol("Am")
        assert repr(c2) == "Am"

        c3 = parse_chord_symbol("G7/B")
        assert repr(c3) == "G7/B"
