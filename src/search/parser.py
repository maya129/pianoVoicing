"""Extract chord symbols from HTML or plain text."""

from __future__ import annotations

import re

from bs4 import BeautifulSoup

# Regex for detecting a chord-like token
CHORD_PATTERN = re.compile(
    r"^[A-G][#b♯♭]?"
    r"(m|maj|min|dim|aug|sus|add|7|maj7|min7|dim7|m7|M7|Δ7?|°|\+|-7?)?"
    r"(/[A-G][#b♯♭]?)?$"
)


def _is_chord_token(token: str) -> bool:
    """Check if a token looks like a chord symbol."""
    return bool(CHORD_PATTERN.match(token.strip()))


def _is_chord_line(line: str) -> bool:
    """Heuristic: a line is a chord line if most tokens are chord-like."""
    tokens = line.split()
    if not tokens:
        return False
    # Filter out bar lines and common separators
    clean_tokens = [t for t in tokens if t not in ("|", "/", "-", "||", "|:")]
    if not clean_tokens:
        return False
    chord_count = sum(1 for t in clean_tokens if _is_chord_token(t))
    return chord_count / len(clean_tokens) >= 0.5


def extract_chords_from_text(text: str) -> list[str]:
    """Extract chord symbols from plain text (e.g., pasted chord sheet).

    Identifies chord lines (lines where most tokens look like chords)
    and extracts individual chord symbols.
    """
    chords: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if _is_chord_line(line):
            tokens = line.split()
            for token in tokens:
                clean = token.strip("|/:;,()[]")
                if clean and _is_chord_token(clean):
                    chords.append(clean)
    return chords


def extract_chords_from_html(html: str) -> list[str]:
    """Extract chord symbols from HTML content.

    Tries two strategies:
    1. Look for elements with chord-related class names
    2. Fall back to text extraction and chord line detection
    """
    soup = BeautifulSoup(html, "html.parser")

    # Strategy 1: look for chord-annotated elements
    chord_selectors = [
        {"class_": re.compile(r"chord", re.IGNORECASE)},
        {"class_": re.compile(r"chrd", re.IGNORECASE)},
        {"attrs": {"data-chord": True}},
    ]

    for selector in chord_selectors:
        elements = soup.find_all(**selector)
        if elements:
            chords = []
            for el in elements:
                text = el.get_text(strip=True)
                if text and _is_chord_token(text):
                    chords.append(text)
            if chords:
                return chords

    # Strategy 2: extract text and use line-based detection
    # Look in <pre> tags first (common for chord sheets)
    pre_tags = soup.find_all("pre")
    if pre_tags:
        all_text = "\n".join(pre.get_text() for pre in pre_tags)
        chords = extract_chords_from_text(all_text)
        if chords:
            return chords

    # Last resort: full page text
    return extract_chords_from_text(soup.get_text(separator="\n"))
