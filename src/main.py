"""Orchestrator: ties search → parse → optimize → present."""

from __future__ import annotations

from dataclasses import dataclass

from .model.chord import Chord, parse_chord_symbol
from .model.left_hand import LHPattern, generate_lh_notes
from .model.note import Note
from .model.optimizer import OptimizationResult, optimize_voicing_sequence
from .model.voicing import Voicing
from .search.fetcher import FetchError, fetch_page
from .search.normalizer import normalize_chord_list
from .search.parser import extract_chords_from_html, extract_chords_from_text


@dataclass
class VoicingChoice:
    """One step in the tutorial: chord + RH voicing + LH notes."""
    chord_symbol: str
    chord: Chord
    rh_voicing: Voicing
    lh_notes: tuple[Note, ...]
    common_tones_with_prev: list[int]  # MIDI numbers of RH notes shared with previous


@dataclass
class Solution:
    """Complete solution for a chord progression."""
    chord_symbols: list[str]
    voicing_sequence: list[VoicingChoice]
    total_cost: float


def parse_progression(text: str) -> list[str]:
    """Parse a chord progression from raw text input.

    Accepts either:
    - Space/comma-separated chord symbols: "C Am F G"
    - Multi-line chord sheet format
    """
    # Try simple space/comma separated first
    symbols = [s.strip() for s in text.replace(",", " ").split() if s.strip()]

    # Check if they all look like chords by trying to parse
    valid = []
    for s in symbols:
        try:
            parse_chord_symbol(s)
            valid.append(s)
        except ValueError:
            pass

    if valid:
        return valid

    # Fall back to chord sheet extraction
    return extract_chords_from_text(text)


def fetch_and_parse_url(url: str) -> list[str]:
    """Fetch a URL and extract chord symbols from it."""
    html = fetch_page(url)
    raw_chords = extract_chords_from_html(html)
    return normalize_chord_list(raw_chords)


def compute_solution(
    chord_symbols: list[str],
    lh_pattern: LHPattern = LHPattern.ROOT_FIFTH,
) -> Solution:
    """Compute optimized voicing sequence for a list of chord symbols."""
    # Parse all chord symbols
    chords: list[Chord] = []
    for sym in chord_symbols:
        chords.append(parse_chord_symbol(sym))

    # Optimize RH voicing sequence
    result: OptimizationResult = optimize_voicing_sequence(chords)

    # Build solution with LH and common tone tracking
    sequence: list[VoicingChoice] = []
    prev_midi: set[int] = set()

    for i, (sym, chord, voicing) in enumerate(
        zip(chord_symbols, chords, result.voicings)
    ):
        lh = generate_lh_notes(chord, pattern=lh_pattern)

        # Find common tones with previous RH voicing
        curr_midi = set(voicing.midi_tuple())
        common = sorted(curr_midi & prev_midi)

        sequence.append(VoicingChoice(
            chord_symbol=sym,
            chord=chord,
            rh_voicing=voicing,
            lh_notes=lh,
            common_tones_with_prev=common,
        ))

        prev_midi = curr_midi

    return Solution(
        chord_symbols=chord_symbols,
        voicing_sequence=sequence,
        total_cost=result.total_cost,
    )
