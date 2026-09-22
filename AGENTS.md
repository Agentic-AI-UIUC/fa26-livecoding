# Working in this repo

Python 3.13, managed with `uv`. There is no database. All data lives in memory
and is rebuilt when the server starts.

## Commands

Always prefix with `uv run`. A bare `python` or `pytest` will use the wrong
interpreter.

```
uv sync                                  install dependencies
uv run pytest                            all tests
uv run pytest tests/test_acceptance.py   one file
uv run pytest -k voided                  one test by name
uv run pytest -x                         stop at the first failure
uv run python manage.py runserver        serve on http://localhost:8000
```

Some tests are expected to fail right now. That is the starting state, not a
broken checkout.

`tests/test_performance.py` is slower than the rest because it builds a
20,000-event history. Run it when a change is ready, not on every edit.

## Layout

```
progress/store.py       the attempt log and the mastery queries
progress/models.py      event and result types, all frozen dataclasses
progress/views.py       the teacher-facing pages
progress/demo_data.py   the demo cohort, built once at startup
tutorlab/               Django settings and urls
tests/                  acceptance, voiding, performance
```

## Conventions

Match the surrounding code. Type hints on public methods, frozen dataclasses for
events, no new dependencies unless there is a reason to add one.

`README.md` is the specification and is read-only. Do not edit it.
