# Grading Pipeline — `04_canada_commercial_auto`

- `rubric/rubric.json`: 40-item unified rubric (`6` embedded 0-point fatal gates `G1–G6` + `34` scored items / `90` binary checkpoints in `{1, 3, 5}` point tiers = `182.0` raw points, with global narrative-contradiction deductions of 2 raw points each capped at 16 raw points).
- `rubric/grader_reference.json` & `audit/`: grader-only numerical anchors across matched, include-2020-terms, and indemnity-only backtest bases.
- `run_grading.py` & `scripts/`: Step 1 deterministic gate/triangle checks and compact view builder, 4-part LLM judge runner (`judge_parts.py`), and final score aggregator (`aggregate.py`).
