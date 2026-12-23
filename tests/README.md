# `tests/`: Pytest suite

Mirrors `src/my_mlops_project/pipelines/`, one test file per sub-pipeline.

## Run all tests

```powershell
.\.venv-mlops\Scripts\python.exe -m pytest tests/ -v
```

## Run tests for a single pipeline

```powershell
.\.venv-mlops\Scripts\python.exe -m pytest tests/pipelines/test_data_quality.py -v
```

## Conventions

- Test files: `test_<thing>.py` (pytest auto-discovery).
- Test functions: `test_<behavior>()`.
- Import node functions from `nodes.py` directly. Do **not** import
  Kedro to unit-test pure-Python nodes.
- Shared synthetic DataFrames live in `tests/conftest.py`.
