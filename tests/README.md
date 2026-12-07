# tests

`test_coral_da.py` checks the CORAL transform and the endpoint arithmetic in src/ (11 tests). Run from the package folder:

```
environment/.venv/bin/python -m pytest -q tests
```

Expected: `11 passed`. The tests use synthetic arrays and do not need the SURF files.
