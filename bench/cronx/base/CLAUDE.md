# cronx

A small cron-schedule library. Python 3.12+, standard library only, no third-party packages.

## vstack

- Test: `python3 -m unittest discover -s tests -t .` from the repo root.
- Public API is whatever `cronx/__init__.py` exports. Document it in README.md.
- Never read the system clock inside library logic. Every time comes from an argument, so tests never depend on "now".
- Errors are exceptions with clear messages.
- Type hints on every public function.
