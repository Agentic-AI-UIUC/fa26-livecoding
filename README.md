# TutorLab: learner progress tracker

TutorLab is an internal tool for an AI tutoring platform. It records learners'
practice attempts and uses them to determine which skills each learner has
mastered.

Learners complete exercises assigned by a teacher or selected by the AI tutor.
Teachers use TutorLab to review a learner's progress, look back at earlier
reports, and see what has changed. Researchers replay learners' histories to
evaluate whether the tutor's exercise choices helped them learn.

All data is held in memory, so there is no database. There is also an optional web interface that will
load a demo cohort when the server starts.

## Layout

```
progress/store.py       attempt log and mastery queries; the main implementation
progress/models.py      event and result types
progress/views.py       teacher-facing pages
progress/demo_data.py   the demo cohort
tests/                  acceptance, voiding, performance
```

## How it works

Each learner's history is an ordered list of events. An event's position is
identified by `seq`, which starts at 0 for each learner. The existing model
defines two event types:

- `Attempt` records a correct or incorrect answer for a particular skill.
- `Void` records a correction that excludes an earlier attempt from mastery.

Every event includes its `seq` and `learner_id`, along with an `actor_id`
identifying who recorded it and an `at` timestamp. Each event type also has
the following fields:

| Event | Additional fields |
|---|---|
| `Attempt` | `skill_id`, `correct`, `source` which is either a teacher or the AI tutor |
| `Void` | `voided_seq` for the attempt it voids, and `reason` |

Histories are append-only: new events are added at the end, and existing events
are never removed.

`ProgressStore` stores these histories and provides the following operations.
The correction operation, `void_attempt`, is not yet implemented.

| Method | Returns |
|---|---|
| `record_attempt(...)` | the new event's `seq` |
| `void_attempt(learner, seq, ...)` | the new void event's `seq` |
| `mastery_at(learner, seq)` | every skill's level as of that position |
| `current_mastery(learner)` | every skill's level as of the latest event |
| `compare(learner, from_seq, to_seq)` | which skills improved, regressed, or were newly seen |
| `history(learner, offset, limit)` | the events, in order |

`tests/test_acceptance.py` provides concrete examples of the existing behavior,
which must continue to work as corrections and performance improvements are
added.

## How mastery works

Mastery is calculated separately for each skill, using the learner's non-voided
attempts in their original order:

| Level | Condition |
|---|---|
| `UNSEEN` | no non-voided attempts on this skill |
| `PRACTICING` | at least one non-voided attempt, and not `MASTERED` |
| `MASTERED` | the three most recent non-voided attempts are all correct |

Mastery can decrease as well as increase. A learner who has reached `MASTERED`
returns to `PRACTICING` after an incorrect answer on that skill.

For example, consider a learner who makes five attempts at fractions:

```
seq  event
0    fractions  correct
1    fractions  correct
2    fractions  correct      mastery_at(2) -> MASTERED
3    fractions  incorrect    mastery_at(3) -> PRACTICING
4    fractions  correct      mastery_at(4) -> PRACTICING  (last three: correct, incorrect, correct)
```

## Worked example

The history below shows a learner making eight attempts across two skills: **fractions** and **decimals**

| seq | skill | result |
|---|---|---|
| 0 | fractions | correct |
| 1 | fractions | correct |
| 2 | decimals | incorrect |
| 3 | fractions | correct |
| 4 | decimals | correct |
| 5 | decimals | correct |
| 6 | fractions | incorrect |
| 7 | decimals | correct |

In this example, which has no corrections, `mastery_at` looks only at events
from 0 up to and including the requested position. A skill with no attempts in
that range does not appear in the result.

For readability, the calls below omit the learner argument.

| Call | Result | Why |
|---|---|---|
| `mastery_at(1)` | fractions PRACTICING | There are only two correct fractions attempts and no decimals attempts yet. |
| `mastery_at(2)` | fractions PRACTICING, decimals PRACTICING | The learner has now made one decimals attempt. |
| `mastery_at(3)` | fractions MASTERED, decimals PRACTICING | Fractions attempts 0, 1, and 3 are all correct. |
| `mastery_at(6)` | fractions PRACTICING, decimals PRACTICING | The last three fractions attempts, 1, 3, and 6, include an incorrect answer. |
| `mastery_at(7)` | fractions PRACTICING, decimals MASTERED | Decimals attempts 4, 5, and 7 are all correct. |

`compare` reports only the skills whose level differs between the two positions.

| Call | Result |
|---|---|
| `compare(3, 7)` | Decimals improved from PRACTICING to MASTERED; fractions regressed from MASTERED to PRACTICING. |
| `compare(1, 2)` | Decimals is newly seen, moving from UNSEEN to PRACTICING. |

## The tasks

### I. Correcting the record

An attempt may be recorded against the wrong learner, or the tutor may present
a broken exercise. Teachers need a way to exclude these attempts from mastery
calculations while preserving a record of what happened.

Corrections must satisfy two requirements:

- An excluded attempt does not count toward mastery while the correction is in effect.
- Nothing is removed from the learner's history, so researchers can reconstruct
  the original attempt and any subsequent corrections.

Make sure your corrections work throughout the progress tracker, including current
mastery, historical reports, and comparisons.

For example, the following learner answers three fractions questions correctly
before a teacher excludes the second attempt. Each row shows current mastery
immediately after the event is recorded:

| seq | event | current fractions mastery |
|---|---|---|
| 0 | correct attempt | PRACTICING |
| 1 | correct attempt | PRACTICING |
| 2 | correct attempt | MASTERED |
| 3 | correction: attempt 1 no longer counts | PRACTICING |

All four events remain in the history. After the correction, only attempts 0
and 2 count, leaving the learner with two correct attempts and a current level
of PRACTICING.

Teachers need to view mastery at earlier positions and compare progress
between two positions, including after corrections have been recorded.
Researchers need to reconstruct the original attempts and subsequent
corrections from the learner's history.

### II. A slow progress report

A teacher's progress report shows mastery at different points in a learner's
history. Generating these reports has become slow as histories have grown.
Improve performance while keeping the results correct, including after
corrections.

For example, Ana's report samples mastery at 400 positions across her
20,000-attempt history. Generating those points involves the following work:

```python
# store already contains Ana's 20,000 attempts.
points = []
for seq in range(0, 20_000, 50):
    mastery = store.mastery_at("ana", seq)
    points.append((seq, mastery))
```

Each point must reflect mastery at that position under the correction policy.
Generating this report must be fast the first time as well as on repeated
requests.

### III. Bonus: undoing a correction

Teachers sometimes make a correction by mistake and need to reverse it.
Support undoing a correction so the original attempt counts again, while
preserving the record of both the correction and its reversal.

For example, a teacher excludes Ana's second fractions attempt and later
realizes it was valid. By then, Ana has completed several more attempts.
Restoring the excluded attempt should make it count in its original position,
with her progress reports reflecting the change.

Each row shows current fractions mastery immediately after the event is
recorded:

| seq | event | counted fractions attempts | current fractions mastery |
|---|---|---|---|
| 0 | correct attempt | 0 | PRACTICING |
| 1 | correct attempt | 0, 1 | PRACTICING |
| 2 | correction: attempt 1 no longer counts | 0 | PRACTICING |
| 3 | incorrect attempt | 0, 3 | PRACTICING |
| 4 | correct attempt | 0, 3, 4 | PRACTICING |
| 5 | correct attempt | 0, 3, 4, 5 | PRACTICING |
| 6 | undo correction 2: attempt 1 counts again | 0, 1, 3, 4, 5 | PRACTICING |

All seven events remain in the history, including both the correction and its
reversal. The restored attempt counts at seq 1, not seq 6:

```
original position:  0, 1, 3, 4, 5   last three: incorrect, correct, correct  -> PRACTICING
appended at undo:   0, 3, 4, 5, 1   last three: correct, correct, correct    -> MASTERED (wrong)
```

## Tests

The acceptance tests describe existing behavior and must continue to pass.
The voiding and performance tests cover the requested changes; failures in
those suites are expected in the starting implementation. Add tests for any
additional behavior your solution introduces.

```
uv run pytest                            # all tests
uv run pytest tests/test_acceptance.py   # existing behavior
uv run pytest tests/test_voiding.py      # correction requirements
uv run pytest tests/test_performance.py  # performance requirements
```

The performance suite builds a 20,000-event history and takes longer to run
than the other tests.

## Setup

The project uses Python 3.13 and `uv`. Install the dependencies with:

```
uv sync
```

Run Python and pytest through `uv run` to use the project's environment. The
tasks can be completed using the store and tests alone. To explore the optional
web interface, start the development server:

```
uv run python manage.py runserver
```
