"""Bonus: restoring a voided attempt. Skipped until restore_attempt exists.

These assert only the rules the README fixes. Everything else about restore
is the candidate's decision.
"""

from datetime import datetime, timedelta, timezone

import pytest

from progress.models import Attempt, MasteryLevel, Source
from progress.store import ProgressStore

pytestmark = pytest.mark.skipif(
    not hasattr(ProgressStore, "restore_attempt"),
    reason="bonus: restore_attempt is not implemented",
)

T0 = datetime(2026, 9, 1, tzinfo=timezone.utc)


def at(n: int) -> datetime:
    return T0 + timedelta(minutes=n)


@pytest.fixture
def store() -> ProgressStore:
    s = ProgressStore()
    try:
        seq = s.record_attempt("probe", "x", True, Source.AI_TUTOR, "t", at(0))
        s.void_attempt("probe", seq, "probe", "t", at(1))
    except NotImplementedError:
        pytest.skip("bonus: voiding is not implemented yet")
    return ProgressStore()


def attempt(store, learner, skill, correct, n):
    return store.record_attempt(learner, skill, correct, Source.AI_TUTOR, "tutor-1", at(n))


def void(store, learner, seq, n):
    return store.void_attempt(learner, seq, "wrong student", "ms-okafor", at(n))


def restore(store, learner, seq, n):
    return store.restore_attempt(learner, seq, "voided in error", "ms-okafor", at(n))


def test_restore_adds_an_event_and_removes_nothing(store):
    a = attempt(store, "ana", "fractions", True, 0)
    v = void(store, "ana", a, 1)
    before = len(store.history("ana"))

    r = restore(store, "ana", a, 2)

    log = store.history("ana")
    assert r == before
    assert len(log) == before + 1
    assert isinstance(log[a], Attempt) and log[a].seq == a
    assert log[v].voided_seq == a


def test_restored_attempt_counts_toward_mastery_again(store):
    for i in range(3):
        attempt(store, "ana", "fractions", True, i)
    void(store, "ana", 1, 3)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.PRACTICING

    restore(store, "ana", 1, 4)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.MASTERED


def test_restore_records_who_and_when(store):
    a = attempt(store, "ana", "fractions", True, 0)
    void(store, "ana", a, 1)
    r = restore(store, "ana", a, 2)

    event = store.history("ana")[r]
    assert event.actor_id == "ms-okafor"
    assert event.at == at(2)


def test_restoring_an_attempt_that_is_not_voided_is_an_error(store):
    a = attempt(store, "ana", "fractions", True, 0)
    with pytest.raises(ValueError):
        restore(store, "ana", a, 1)


def test_restoring_twice_is_an_error(store):
    a = attempt(store, "ana", "fractions", True, 0)
    void(store, "ana", a, 1)
    restore(store, "ana", a, 2)
    with pytest.raises(ValueError):
        restore(store, "ana", a, 3)
