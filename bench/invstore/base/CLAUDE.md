# invstore

An in-memory inventory library. Python 3.12+, standard library only, no third-party packages.

## vstack

- Test: `python3 -m unittest discover -s tests -t .` from the repo root.
- Public API is whatever `invstore/__init__.py` exports. Document it in README.md.
- Time comes from an injected clock, never from `time` directly inside logic, so tests never sleep.
- Errors are exceptions with clear messages, never silent no-ops, unless the spec says so.
- Type hints on every public function.
