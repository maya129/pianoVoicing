"""Tests for src/model/voicing.py."""

from src.model.chord import ChordType, parse_chord_symbol
from src.model.note import MAX_RH_SPAN, Note, RH_HIGH, RH_LOW
from src.model.voicing import Voicing, enumerate_voicings


class TestVoicing:
    def test_basic_properties(self):
        v = Voicing(notes=(Note(60), Note(64), Note(67)))
        assert v.size == 3
        assert v.lowest == Note(60)
        assert v.highest == Note(67)
        assert v.span == 7
        assert v.midi_tuple() == (60, 64, 67)


class TestEnumerateVoicings:
    def test_c_major_produces_voicings(self):
        chord = parse_chord_symbol("C")
        voicings = enumerate_voicings(chord)
        assert len(voicings) > 0

    def test_all_voicings_in_range(self):
        chord = parse_chord_symbol("C")
        voicings = enumerate_voicings(chord)
        for v in voicings:
            assert v.lowest.midi >= RH_LOW.midi
            assert v.highest.midi <= RH_HIGH.midi

    def test_all_voicings_within_span(self):
        chord = parse_chord_symbol("C")
        voicings = enumerate_voicings(chord)
        for v in voicings:
            assert v.span <= MAX_RH_SPAN

    def test_triad_voicings_have_3_notes(self):
        chord = parse_chord_symbol("C")
        voicings = enumerate_voicings(chord)
        for v in voicings:
            assert v.size == 3

    def test_seventh_voicings_have_4_notes(self):
        chord = parse_chord_symbol("Cmaj7")
        voicings = enumerate_voicings(chord)
        for v in voicings:
            assert v.size == 4

    def test_voicings_contain_correct_pitch_classes(self):
        chord = parse_chord_symbol("C")
        expected_pcs = {0, 4, 7}  # C, E, G
        voicings = enumerate_voicings(chord)
        for v in voicings:
            pcs = {n.midi % 12 for n in v.notes}
            assert pcs == expected_pcs

    def test_no_duplicate_voicings(self):
        chord = parse_chord_symbol("Am")
        voicings = enumerate_voicings(chord)
        midi_tuples = [v.midi_tuple() for v in voicings]
        assert len(midi_tuples) == len(set(midi_tuples))

    def test_reasonable_count(self):
        # Triads: typically 3-25 depending on pitch classes within range
        for sym in ["C", "Am", "F", "G"]:
            chord = parse_chord_symbol(sym)
            voicings = enumerate_voicings(chord)
            assert 3 <= len(voicings) <= 50, f"{sym}: {len(voicings)} voicings"

        for sym in ["Cmaj7", "Dm7", "G7"]:
            chord = parse_chord_symbol(sym)
            voicings = enumerate_voicings(chord)
            assert 3 <= len(voicings) <= 80, f"{sym}: {len(voicings)} voicings"
