"""Tests for src/model/optimizer.py."""

from src.model.chord import parse_chord_symbol
from src.model.note import Note
from src.model.optimizer import (
    optimize_voicing_sequence,
    transition_cost,
)
from src.model.voicing import Voicing


class TestTransitionCost:
    def test_identical_voicings_zero_movement(self):
        v = Voicing(notes=(Note(60), Note(64), Note(67)))
        # Movement is 0, but we get -w_hold * 3 common tones
        cost = transition_cost(v, v)
        assert cost < 0  # Should be negative (all common tones)

    def test_close_voicings_cheaper_than_far(self):
        v1 = Voicing(notes=(Note(60), Note(64), Note(67)))
        v_close = Voicing(notes=(Note(60), Note(65), Note(69)))  # small moves
        v_far = Voicing(notes=(Note(72), Note(76), Note(79)))    # big jump

        cost_close = transition_cost(v1, v_close)
        cost_far = transition_cost(v1, v_far)
        assert cost_close < cost_far

    def test_different_sizes(self):
        v3 = Voicing(notes=(Note(60), Note(64), Note(67)))
        v4 = Voicing(notes=(Note(60), Note(64), Note(67), Note(71)))
        # Should not crash
        cost = transition_cost(v3, v4)
        assert isinstance(cost, float)


class TestOptimizeVoicingSequence:
    def test_empty_progression(self):
        result = optimize_voicing_sequence([])
        assert result.voicings == []
        assert result.total_cost == 0.0

    def test_single_chord(self):
        chords = [parse_chord_symbol("C")]
        result = optimize_voicing_sequence(chords)
        assert len(result.voicings) == 1
        assert result.total_cost == 0.0

    def test_two_chord_progression(self):
        chords = [parse_chord_symbol("C"), parse_chord_symbol("G")]
        result = optimize_voicing_sequence(chords)
        assert len(result.voicings) == 2

    def test_classic_progression(self):
        """Test I-V-vi-IV progression (C G Am F)."""
        symbols = ["C", "G", "Am", "F"]
        chords = [parse_chord_symbol(s) for s in symbols]
        result = optimize_voicing_sequence(chords)
        assert len(result.voicings) == 4
        assert isinstance(result.total_cost, float)

    def test_prefers_close_voicings(self):
        """The optimizer should prefer voicings that minimize movement."""
        symbols = ["C", "Am", "F", "G"]
        chords = [parse_chord_symbol(s) for s in symbols]
        result = optimize_voicing_sequence(chords)

        # Check that consecutive voicings are reasonably close
        for i in range(len(result.voicings) - 1):
            v1 = result.voicings[i]
            v2 = result.voicings[i + 1]
            # Average note movement should be < 7 semitones (a fifth)
            avg_movement = sum(
                abs(a - b) for a, b in zip(v1.midi_tuple(), v2.midi_tuple())
            ) / v1.size
            assert avg_movement < 7, (
                f"Step {i}→{i+1}: avg movement {avg_movement} semitones"
            )

    def test_seventh_chords(self):
        symbols = ["Cmaj7", "Dm7", "G7", "Cmaj7"]
        chords = [parse_chord_symbol(s) for s in symbols]
        result = optimize_voicing_sequence(chords)
        assert len(result.voicings) == 4
        for v in result.voicings:
            assert v.size == 4

    def test_mixed_triad_and_seventh(self):
        symbols = ["C", "G7", "Am", "Fmaj7"]
        chords = [parse_chord_symbol(s) for s in symbols]
        result = optimize_voicing_sequence(chords)
        assert len(result.voicings) == 4
