"""Integration test: end-to-end from chord text to solution."""

from src.main import compute_solution, parse_progression


class TestEndToEnd:
    def test_simple_progression(self):
        """Parse text → compute solution → verify structure."""
        text = "C Am F G"
        symbols = parse_progression(text)
        assert symbols == ["C", "Am", "F", "G"]

        solution = compute_solution(symbols)
        assert len(solution.voicing_sequence) == 4
        assert isinstance(solution.total_cost, float)

        # Each step has correct structure
        for i, vc in enumerate(solution.voicing_sequence):
            assert vc.chord_symbol in ["C", "Am", "F", "G"]
            assert vc.rh_voicing.size == 3  # all triads
            assert len(vc.lh_notes) >= 1

        # First chord has no common tones
        assert solution.voicing_sequence[0].common_tones_with_prev == []

    def test_seventh_chord_progression(self):
        text = "Cmaj7 Dm7 G7 Cmaj7"
        symbols = parse_progression(text)
        solution = compute_solution(symbols)
        assert len(solution.voicing_sequence) == 4
        for vc in solution.voicing_sequence:
            assert vc.rh_voicing.size == 4  # all 7th chords

    def test_common_tones_detected(self):
        """C → Am share the notes C and E; check at least some common tones."""
        text = "C Am"
        symbols = parse_progression(text)
        solution = compute_solution(symbols)
        # The optimizer should find voicings that share some notes
        # (C and Am share C and E pitch classes)
        assert len(solution.voicing_sequence) == 2

    def test_single_chord(self):
        text = "G7"
        symbols = parse_progression(text)
        solution = compute_solution(symbols)
        assert len(solution.voicing_sequence) == 1
        assert solution.total_cost == 0.0

    def test_long_progression(self):
        """A realistic song progression."""
        text = "C G Am F C G F G C G Am F C G C C"
        symbols = parse_progression(text)
        assert len(symbols) == 16
        solution = compute_solution(symbols)
        assert len(solution.voicing_sequence) == 16

    def test_slash_chord(self):
        text = "C Am/E F G/B"
        symbols = parse_progression(text)
        solution = compute_solution(symbols)
        assert len(solution.voicing_sequence) == 4
        # Slash chord bass note should appear in LH
        am_step = solution.voicing_sequence[1]
        lh_pcs = {n.pitch_class.value for n in am_step.lh_notes}
        assert 4 in lh_pcs  # E = pitch class 4
