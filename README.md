# A placebo-covariance test of CORAL

An independent reproduction and placebo test of CORAL from "Return of Frustratingly Easy Domain Adaptation" (Sun, Feng and Saenko, AAAI 2016, arXiv 1511.05547v2), with a small static site that shows the result.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/coral-placebo-covariance/)
- [GitHub repository](https://github.com/Harsh23Kashyap/coral-placebo-covariance)

## The question

CORAL aligns a source domain to a target domain by whitening the source features and re-coloring them with the target's covariance. If the target's own covariance is what helps, swapping in the covariance of an unrelated domain (a placebo) should cost accuracy. The registered hypothesis predicted a drop of at least 1.0 point.

## The finding

Setting: Office-Caltech10 SURF features, the 12 shifts of the paper's Table 1, 20 trials per shift (240 trials), a linear SVM in every arm.

- CORAL minus placebo, the 12-shift mean of per-trial accuracy differences: 0.73 points (95 percent interval 0.48 to 0.98) over 240 trials.
- Registered decision: a tie. The interval lies inside the 1.0-point equivalence margin, and its half-width (0.25) is under the 0.5-point precision floor. The predicted drop of at least 1.0 point was not found. The interval excludes 0, so the target's own covariance helps by less than a point.
- The control: against no adaptation (NA), CORAL gains 1.76 points (1.46 to 2.06) and the placebo gains 1.03 points (0.79 to 1.27). A covariance from the wrong domain recovers 1.03 of CORAL's 1.76-point gain here.
- CORAL beat the placebo on 8 of 12 shifts and in 159 of 240 trials.

The main limit is the baseline. Our linear NA averages 43.32 percent, 5.5 points above the 37.8 printed in Table 1 and outside the 3.0-point tolerance written before the baseline ran. Our CORAL averages 45.09, 1.6 points below the printed 46.7 and inside the tolerance. The paper describes a linear SVM; the released code calls LIBSVM without a kernel flag, which defaults to an RBF kernel, and that RBF NA gave 39.98 on a 60-trial development slice. So the CORAL gain over a linear NA here is 1.76 points, not the printed 8.9. FINDINGS.md has the full list, including what did not go as registered.

## What is in this folder

- Reproduced: NA and CORAL on the 12 shifts (BASELINE_FIDELITY.md), with the code's RBF NA and kernel CORAL on a development slice of 60 trials.
- Extended and measured: the placebo test (PROTOCOL.md, sealed in results/freeze.json before the run), run once on 240 trials (results/extension-run-1/), checked by a separately written validator (validate/) and by a clean rerun that matched byte for byte (results/rerun.json).
- The application (website/): pick two of four contrasts from the 240-trial run, see them on one chart against the 1.0-point margin, and download the comparison as JSON with the data sha256 and claim ids.
- Claims: every number meant for the site is in CLAIMS.md and claims.json with its evidence label and a pointer into results/.

## How to run it

Every command runs from this folder.

Environment (uv, Python 3.12; expected versions numpy 2.2.6, scipy 1.15.3, scikit-learn 1.7.2):

```
cd environment && UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12 && cd ..
```

Data: the four `*_SURF_L10.mat` files are in `code/CORAL_Source_Code.zip` of https://github.com/VisionLearningGroup/CORAL at commit 339844fa3336b74a51a170b6c2848056931c0311. They carry no license, so they are not included here. Unzip the archive, check the files against the sha256 values in FEASIBILITY.md, and pass the `data/` folder with `--data-dir`.

Tests (11 tests):

```
environment/.venv/bin/python -m pytest -q tests
```

Validator on the saved outputs (standard library only; the last line should read `{"passed": true, "failed": [], "corruptions_rejected": 8, "corruptions": 8}`; its data check expects the four files at the default data path named in validate/README.md):

```
python3 validate/validate_extension.py --dry-run
```

The extension run (about 210 s on one laptop CPU), then a comparison against the first run. Write to new folders, never over results/extension-run-1:

```
environment/.venv/bin/python scripts/run_extension.py --out results/my-rerun --data-dir <data folder>
python3 validate/compare_rerun.py --rerun results/my-rerun --command "<the command you ran>" --out results/my-rerun.json
```

The scripts import a small integrity helper (`prt`) from `../../toolkit`; environment/README.md says how to supply it elsewhere.

Site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

`npm run preview` serves `dist/` on 127.0.0.1 only.

## Evidence labels

Each claim carries one label: `actual local execution` (run here once), `clean rerun` (rerun in the same locked environment, matched exactly), `separately implemented local validation` (recomputed by code that imports nothing from the producer), `authored diagnostic` (counts read from the trial records after the run), `unrun` (not run; the command is given).

## Limits

- One benchmark, 12 shifts, 800-bin SURF features. The shifts share domains, so the result is claimed for these 12 shifts only.
- A linear SVM in every arm. The placebo test was not run with the code's RBF NA, its kernel CORAL, or deep features.
- On D->A and D->C the placebo covariance came within an alignment residual of 0.5 of the target in 40 of 480 placebo pairs; without those 2 shifts the result is 0.70 points (0.41 to 0.99), still a tie.
- Cross-validation picked C = 0.001 or 0.01 in every arm and trial, and 0.001 is the lowest grid value.
- The rerun reused the existing environment, so it does not test a rebuild from uv.lock.

## Licenses and credits

Our code and text: MIT (LICENSE). The paper is by Baochen Sun, Jiashi Feng and Kate Saenko. CORAL is reimplemented in Python here; none of the authors' MATLAB release is copied. DATA_AND_LICENSES.md covers the data and dependencies, and THIRD_PARTY_NOTICES.md the tools and the design review method.

Built by Harsh Kashyap.

An independent study of Return of Frustratingly Easy Domain Adaptation (Sun, Feng and Saenko, AAAI 2016); not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
