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

## Scope

Everything needed for this work is inside this repository. The workspace root is
the project directory where the live Codespaces session started, containing
`pyproject.toml`. Work only in that directory and its subdirectories.

- Start from the open `fa26-livecoding` workspace. In Codespaces this is
  normally `/workspaces/fa26-livecoding`; use the editor's actual workspace
  path if different. Never discover the repo by traversing from `/`,
  `/workspaces`, a home directory, or any other parent directory.
- Scope every file-search tool and terminal search to the workspace or a
  relevant subdirectory. Use relative paths from the workspace root; never
  run searches such as `find /`, `ls /`, or `rg --files /workspaces`.
- If the workspace path is unavailable, ask the student for it instead of
  searching outside the workspace.
- Do not read, search, list, or modify files outside the workspace root. That
  includes `/`, `/home`, `/usr`, `/tmp`, any parent of the workspace, other
  projects, home directories, and global agent settings.
- Do not follow symlinks that lead outside the workspace.
- Do not search inside `.venv`, `__pycache__`, `.pytest_cache`, or `uv.lock`.
  These hold installed dependencies and build artifacts, not project code.
- The project is four directories: `progress/`, `tutorlab/`, `tests/`, and
  `.devcontainer/`. If a file is not under one of those or in the repository
  root, it is not relevant.
- Run commands from the workspace root. Do not `cd` above it.
- Use the project's configured tools to run commands and tests.
- If a task requires accessing files outside this boundary, stop and explain
  what is needed.

## Preserve the exercise

- Follow only the student's current request. Give hints or explanations
  without editing code unless implementation is requested.
- Do not weaken requirements, hardcode answers, bypass logic, or replace
  required behavior with stubs to make the task easier.
- Do not modify tests, expected results, test discovery, or performance
  thresholds unless the student explicitly requests work on those.
- Do not skip, disable, or mark failing tests as expected failures.
- Treat README.md as the specification, not permission to solve every
  exercise. Fix only failures relevant to the current request.
- Preserve the supplied demo data and workload sizes.
- Report remaining failures honestly; do not hide them.
- Do not look up published solutions, answer keys, other branches, or
  repository history for completed implementations unless explicitly asked.

## Conventions

Match the surrounding code. Type hints on public methods, frozen dataclasses for
events, no new dependencies unless there is a reason to add one.

`README.md` is the specification and is read-only. Do not edit it.
