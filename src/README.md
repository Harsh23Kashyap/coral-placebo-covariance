# src

- `coral_da.py`: CORAL (whitening with the source covariance, re-coloring with a target or placebo covariance, lambda 1) and the no-adaptation baseline, with a linear SVM and C chosen by cross-validation on the source. Written in Python from the paper's Algorithm 1 and Section 4.1; no upstream code is copied.
- `analysis.py`: the primary-endpoint arithmetic from PROTOCOL.md (shift-stratified mean of paired per-trial differences, its standard error and 95 percent interval).

Both files are sealed in results/freeze.json; editing them makes scripts/run_extension.py refuse to start. Tests: `environment/.venv/bin/python -m pytest -q tests` from the package folder.
