# scripts

Run from the package folder with the locked environment (environment/README.md).

- `run_extension.py`: the sealed placebo-covariance run (240 trials, seed 157900). It refuses to start if any sealed file changed and refuses to write into an existing folder. `environment/.venv/bin/python scripts/run_extension.py --out results/<new folder> [--data-dir <folder with the four .mat files>]`, about 210 s on one laptop CPU.
- `run_baseline_dev.py`: NA and CORAL as the paper describes them plus the released code's variants (RBF NA, kernel CORAL, DSLR at 20 images per class), on the development slice (seed 157001). `--trials` sets trials per shift (default 5).
- `with_receipt.py`: `python3 scripts/with_receipt.py <receipt.json.gz> -- <command ...>` runs one command and keeps a gzip receipt (exit code, time, output).

The runners import a small integrity helper from `../../toolkit`; environment/README.md says how to supply it elsewhere.
