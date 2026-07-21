# Reproduce — RetryLedger

Self-contained bundle. API keys are read from the environment: `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` / `GEMINI_API_KEY`.

## Files
- `code/ei_retryledger.py` — episode + deterministic oracle (the benchmark logic)
- `code/ei_common.py`, `code/direct_backend.py` — multi-turn agent loop + 4-vendor SDK backend
- `code/ei_fullrun.py` — matrix runner (incremental JSONL, tier sweep)
- `code/finalize_rl.py` — stats (Wilson 95% CI) -> results_table.tex + macros json
- `code/make_rl_figure.py` — publication figures
- `data/RetryLedger_full.jsonl` — full-run episode records ; `data/RetryLedger_pilot.jsonl` — pilots
- `figures/` — the figures used in the paper

## Regenerate (from repo root ~/paper/EI-agent-6/code)
```bash
# full run (writes data/RetryLedger_full.jsonl incrementally)
python ei_fullrun.py RetryLedger --seeds 18 --tiers small,mid --temp 0.7   # (CompletenessCliff/UnitChain also take --ns/--hops)
# stats + table + macros, then figures
python finalize_rl.py && python make_rl_figure.py
# compile the paper
cd ../papers/RetryLedger && pdflatex main && pdflatex main
```
See ../README.md for the headline results and the exact axes used.
