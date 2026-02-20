"""Flask web application for the piano voicing tutorial."""

from __future__ import annotations

from flask import Flask, render_template, request

from ..main import (
    Solution,
    compute_solution,
    fetch_and_parse_url,
    parse_progression,
)
from ..model.note import pitch_class_name
from ..search.fetcher import FetchError

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static",
)


def _solution_to_json(solution: Solution) -> list[dict]:
    """Convert a Solution to a JSON-serializable list for the template."""
    steps = []
    for vc in solution.voicing_sequence:
        rh_notes = [
            {"midi": n.midi, "name": n.name}
            for n in vc.rh_voicing.notes
        ]
        lh_notes = [
            {"midi": n.midi, "name": n.name}
            for n in vc.lh_notes
        ]
        steps.append({
            "chord": vc.chord_symbol,
            "rh_notes": rh_notes,
            "lh_notes": lh_notes,
            "common_tones": vc.common_tones_with_prev,
        })
    return steps


@app.route("/")
def index():
    """Home page with search input."""
    return render_template("index.html")


@app.route("/search", methods=["POST"])
def search():
    """Parse chord progression from text or URL."""
    input_text = request.form.get("input", "").strip()
    input_type = request.form.get("type", "text")
    error = None
    chords: list[str] = []

    if not input_text:
        error = "Please enter a chord progression or URL."
    elif input_type == "url":
        try:
            chords = fetch_and_parse_url(input_text)
        except FetchError as e:
            error = str(e)
        if not chords and not error:
            error = "No chords found at that URL. Try pasting the chords directly."
    else:
        chords = parse_progression(input_text)
        if not chords:
            error = "No valid chord symbols found. Try something like: C Am F G7"

    if error:
        return render_template("index.html", error=error, input_text=input_text)

    return render_template("edit.html", chords=chords, chords_text=" ".join(chords))


@app.route("/optimize", methods=["POST"])
def optimize():
    """Take edited chord progression and compute optimal voicings."""
    chords_text = request.form.get("chords", "").strip()
    if not chords_text:
        return render_template("index.html", error="No chords provided.")

    chord_symbols = parse_progression(chords_text)
    if not chord_symbols:
        return render_template("index.html", error="No valid chord symbols found.")

    try:
        solution = compute_solution(chord_symbols)
    except ValueError as e:
        return render_template(
            "edit.html",
            chords=chord_symbols,
            chords_text=chords_text,
            error=f"Error computing voicings: {e}",
        )

    steps = _solution_to_json(solution)
    return render_template(
        "tutorial.html",
        steps=steps,
        total_cost=round(solution.total_cost, 1),
    )


def run():
    """Run the development server."""
    app.run(debug=True, port=5001)
