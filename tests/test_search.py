"""Tests for the search layer (parser, normalizer)."""

from src.search.normalizer import normalize_chord, normalize_chord_list
from src.search.parser import extract_chords_from_text, extract_chords_from_html


class TestExtractChordsFromText:
    def test_simple_chord_line(self):
        text = "C  Am  F  G"
        chords = extract_chords_from_text(text)
        assert chords == ["C", "Am", "F", "G"]

    def test_multiline(self):
        text = """
        C     Am
        F     G
        """
        chords = extract_chords_from_text(text)
        assert chords == ["C", "Am", "F", "G"]

    def test_ignores_lyrics(self):
        text = """
        C         Am
        Hello, is it me
        F         G
        you're looking for
        """
        chords = extract_chords_from_text(text)
        assert chords == ["C", "Am", "F", "G"]

    def test_with_bar_lines(self):
        text = "| C | Am | F | G |"
        chords = extract_chords_from_text(text)
        assert chords == ["C", "Am", "F", "G"]

    def test_seventh_chords(self):
        text = "Cmaj7  Dm7  G7  Cmaj7"
        chords = extract_chords_from_text(text)
        assert chords == ["Cmaj7", "Dm7", "G7", "Cmaj7"]

    def test_empty_text(self):
        assert extract_chords_from_text("") == []

    def test_no_chords(self):
        text = "This is just regular text with no chords at all"
        assert extract_chords_from_text(text) == []


class TestExtractChordsFromHtml:
    def test_chord_class_elements(self):
        html = """
        <div>
            <span class="chord">C</span>
            <span class="chord">Am</span>
            <span class="chord">F</span>
            <span class="chord">G</span>
        </div>
        """
        chords = extract_chords_from_html(html)
        assert chords == ["C", "Am", "F", "G"]

    def test_pre_tag_fallback(self):
        html = """
        <html><body>
        <pre>
        C  Am  F  G
        </pre>
        </body></html>
        """
        chords = extract_chords_from_html(html)
        assert chords == ["C", "Am", "F", "G"]

    def test_plain_text_fallback(self):
        html = """
        <html><body>
        <p>C Am F G</p>
        </body></html>
        """
        chords = extract_chords_from_html(html)
        assert chords == ["C", "Am", "F", "G"]


class TestNormalizeChord:
    def test_major_passthrough(self):
        assert normalize_chord("C") == "C"

    def test_minor_passthrough(self):
        assert normalize_chord("Am") == "Am"

    def test_maj7_variants(self):
        assert normalize_chord("CM7") == "Cmaj7"
        assert normalize_chord("CΔ7") == "Cmaj7"
        assert normalize_chord("CMaj7") == "Cmaj7"

    def test_min7_variants(self):
        assert normalize_chord("Amin7") == "Am7"
        assert normalize_chord("A-7") == "Am7"

    def test_minor_variants(self):
        assert normalize_chord("Amin") == "Am"
        assert normalize_chord("A-") == "Am"

    def test_diminished(self):
        assert normalize_chord("B°") == "Bdim"

    def test_augmented(self):
        assert normalize_chord("C+") == "Caug"

    def test_dom7_passthrough(self):
        assert normalize_chord("G7") == "G7"

    def test_slash_chord(self):
        assert normalize_chord("C/E") == "C/E"
        assert normalize_chord("Am7/G") == "Am7/G"

    def test_normalize_list(self):
        result = normalize_chord_list(["CM7", "Amin", "G7", "C"])
        assert result == ["Cmaj7", "Am", "G7", "C"]

    def test_unknown_passthrough(self):
        assert normalize_chord("Csus4") == "Csus4"
