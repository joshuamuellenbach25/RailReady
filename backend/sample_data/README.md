# Sample data

`tie_old_rotten_analysis.json` is the saved photo-model answer for `backend/test_photos/tie_old_rotten.jpg`
(prompt img-v1.3.1, run 2026-10-24). It is a copy of
`eval/tie_fastener/results/img-v1.3.1__p1-tie_old_rotten.json`.

`seed.py` loads it into a fixture workspace so the public demo (`/demo`) works on a fresh install with no
AI key. Demo findings copied from it carry `sample_data: true`, and the review card labels them as sample data, not as a new analysis.
Photo: Per Erik Strandberg, CC BY-SA 2.5 (see `backend/test_photos/SOURCES.md`).
