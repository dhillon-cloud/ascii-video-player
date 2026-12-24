# Contributing

For a bug report, include the shortest command that reproduces it, the
Python version, the operating system and the expected result. Prefer the
bundled sample over personal footage.

## Local checks

Activate a virtual environment from the repository root and run

```sh
python -m pip install -r requirements-dev.txt
ruff check .
python -m pytest -q
```

Keep a pull request focused on one change. Add a regression test for a bug
fix. For a rendering change, compare the same frame at the same column count.
Only submit material you have permission to share.
