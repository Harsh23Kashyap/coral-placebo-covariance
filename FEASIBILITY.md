# Feasibility

Checked 2026-12-02 on an Apple M4 Pro laptop (14 cores, 48 GB RAM, macOS 26.7.3), CPU only, no GPU used.

## Tools and versions

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- Python packages, pinned in `environment/pyproject.toml` and locked in `environment/uv.lock` (13 entries: the project plus 12 packages): numpy 2.2.6, scipy 1.15.3, scikit-learn 1.7.2, pytest 9.0.2. Transitive pins in the lock: joblib 1.6.0, threadpoolctl 3.8.0, cloudpickle 3.1.3, iniconfig 2.3.1, pluggy 1.7.0, packaging 26.4, pygments 2.21.0, and colorama 0.4.6 (Windows only).
- No MATLAB, no compiler, no Docker, no paid service.

## Install commands run

```
cd environment
uv lock --python 3.12
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12
```

All wheels came from PyPI through the local uv cache.

## Pinned inputs

| File | sha256 | Origin |
|---|---|---|
| environment/uv.lock | cf49be8ec44799f823f93e647065e33a71410adc8ed6bb4c04fa74b4fb419a34 | written by uv lock |
| data/amazon_SURF_L10.mat | df32548b994e18d364c99e1f317e1fae100597259f0423a41b90f4f68187bb1f | code/CORAL_Source_Code.zip, VisionLearningGroup/CORAL@339844fa3336b74a51a170b6c2848056931c0311 |
| data/Caltech10_SURF_L10.mat | 4f9334c8ced489d5054de97a5fd51a61f017f3bcd1f38c9a85c6d78cb9d7bda5 | same zip |
| data/dslr_SURF_L10.mat | 44d673c68e1d07b837893aa74dba3b986e4a6cc3fd66f0dd357683bdef059216 | same zip |
| data/webcam_SURF_L10.mat | a6a9c78b4b7181dfbb58bcfd351d4ebd737f171c31247b8884948aa156d3f700 | same zip |

The data files sit in `private/upstream/` because no license is stated for them; they are read in place and not redistributed. The hashes match SOURCES.md.

## Preflight results

- Data load: 4 of 4 files load with scipy.io.loadmat. Shapes 958, 1,123, 157 and 295 by 800; no all-zero rows and no NaN after preprocessing. Class sizes per domain: Amazon 82 to 100, Caltech10 85 to 151, DSLR 8 to 24, Webcam 21 to 43.
- Unit tests: `environment/.venv/bin/python -m pytest -q tests` gave 11 passed in 3.63 s. numpy 2.2.6 on this machine prints RuntimeWarnings from matmul inside one test (divide by zero, overflow) while the asserted values are correct to 1e-8; the warnings are recorded, not hidden.
- Disk: 20 GB free on the data volume at the start. The environment (.venv) is 162 MB by du; the package's own data is 306 KB.
- Runtime: not yet measured. The development-slice baseline was queued through `python3 -m prt heavy` and its timing goes into BASELINE_FIDELITY.md once it has run.

## Fit

- Primary experiment: 12 shifts, at most 200 training images per trial, linear SVMs on 800 dimensions, two 800 x 800 eigendecompositions per arm per trial. Expected well under 30 minutes for the sealed cohort; this is an estimate until the baseline timing exists.
