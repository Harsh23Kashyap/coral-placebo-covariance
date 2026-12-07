# Environment setup on a fresh machine

Needs: uv (https://docs.astral.sh/uv/), internet access for the first install, about 200 MB of disk.

```
cd environment
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12
.venv/bin/python -c "import numpy, scipy, sklearn; print(numpy.__version__, scipy.__version__, sklearn.__version__)"
```

Expected output: `2.2.6 1.15.3 1.7.2`. `--frozen` installs exactly what `uv.lock` records and fails rather than re-resolving.

Data: the four `*_SURF_L10.mat` files come from `code/CORAL_Source_Code.zip` in https://github.com/VisionLearningGroup/CORAL at commit 339844fa3336b74a51a170b6c2848056931c0311. Unzip it and pass the `data/` folder to the scripts with `--data-dir`, or place it at `private/upstream/CORAL_Source_Code/CORAL_Source_Code/data`. Check the files against the sha256 values in FEASIBILITY.md.

Tests: from the package root, `environment/.venv/bin/python -m pytest -q tests`.

Runs: the scripts import the toolkit module `prt` from `../../toolkit` relative to the package; on another machine, put a copy of `prt/integrity.py` there or adjust the path at the top of each script.
