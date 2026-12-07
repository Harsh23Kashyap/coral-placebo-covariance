# validate

Standard library only; neither file imports anything from src/ or scripts/.

- `validate_extension.py`: recomputes the primary endpoint, the decision and every count in summary.json from trials.jsonl alone, checks per-row identities, the seal and the data hashes, and runs 8 planted corruptions that must each fail. `python3 validate/validate_extension.py --dry-run` prints the record instead of writing it; the last line should be `{"passed": true, "failed": [], "corruptions_rejected": 8, "corruptions": 8}`. Use `--run results/rerun-1` for the rerun output. The data check looks for the four .mat files in `private/upstream/CORAL_Source_Code/CORAL_Source_Code/data`.
- `compare_rerun.py`: compares a rerun folder with the first run under the PROTOCOL.md rerun tolerance (primary within 0.05 points, the same decision, at most 1 of 240 trials off by more than one test image in any arm). `python3 validate/compare_rerun.py --rerun results/<rerun folder> --command "<the rerun command>" --out results/<new record>.json`; it will not overwrite an existing record.
