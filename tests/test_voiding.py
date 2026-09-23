"""Voiding: the two fixed rules only.

Everything else about voiding is a decision you make. Put your decisions in
tests of your own, in this file or a new one.
"""

from datetime import UTC, datetime, timedelta

import pytest

from progress.models import Attempt, MasteryLevel, Source
from progress.store import ProgressStore

T0 = datetime(2026, 9, 1, tzinfo=UTC)


def at(n: int) -> datetime:
    return T0 + timedelta(minutes=n)


@pytest.fixture
def store() -> ProgressStore:
    return ProgressStore()


def attempt(store, learner, skill, correct, n):
    return store.record_attempt(
        learner, skill, correct, Source.AI_TUTOR, "tutor-1", at(n)
    )


def void(store, learner, seq, n):
    return store.void_attempt(
        learner, seq, "recorded against the wrong student", "ms-okafor", at(n)
    )


def test_void_returns_a_new_position(store):
    a = attempt(store, "ana", "fractions", True, 0)
    v = void(store, "ana", a, 1)
    assert v == a + 1


def test_voided_attempt_does_not_count_toward_mastery(store):
    for i in range(3):
        attempt(store, "ana", "fractions", True, i)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.MASTERED

    void(store, "ana", 1, 3)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.PRACTICING


def test_nothing_is_removed_from_history(store):
    a = attempt(store, "ana", "fractions", True, 0)
    v = void(store, "ana", a, 1)

    log = store.history("ana")
    assert len(log) == 2
    assert isinstance(log[a], Attempt)
    assert log[a].seq == a
    assert log[v].seq == v


def test_void_event_records_who_and_when(store):
    a = attempt(store, "ana", "fractions", True, 0)
    v = void(store, "ana", a, 1)

    event = store.history("ana")[v]
    assert event.actor_id == "ms-okafor"
    assert event.at == at(1)
