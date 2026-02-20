# Piano Voicing

A tool for exploring and generating piano voicings. Combines chord/voicing modeling, interactive UI, and internet search for reference material.

## How to Run

```bash
pip install -r requirements.txt
python -m src.main
```

> Not yet functional — project is in scaffolding phase.

## Architecture

```
src/
  model/    — Chord and voicing logic
  ui/       — Interactive user interface
  search/   — Internet search integration
data/       — Static data files (scales, chord definitions, etc.)
notebooks/  — Exploratory Jupyter notebooks
notes/      — Design notes and references
```

The three layers (model, ui, search) are kept separate. The model layer has no dependencies on UI or search. The UI layer calls into the model. The search layer is independent and provides supplementary data.
