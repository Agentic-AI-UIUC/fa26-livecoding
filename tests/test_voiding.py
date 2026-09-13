"""Voiding. Specified last spring, never implemented."""

from datetime import datetime, timedelta, timezone

import pytest

from progress.models import Attempt, MasteryLevel, Source, Void
from progress.store import ProgressStore

T0 = datetime(2026, 9, 1, tzinfo=timezone.utc)


def at(n: int) -> datetime:
    return T0 + timedelta(minutes=n)


@pytest.fixture
def store() -> ProgressStore:
    return ProgressStore()


def attempt(store, learner, skill, correct, n=0):
    return store.record_attempt(learner, skill, correct, Source.AI_TUTOR, "tutor-1", at(n))


def void(store, learner, seq, n=0):
    return store.void_attempt(
        learner_id=learner,
        seq=seq,
        reason="wrong student",
        actor_id="teacher-9",
        at=at(n),
    )


def test_void_returns_a_new_event_seq(store):
    a = attempt(store, "ana", "fractions", True, n=0)
    v = void(store, "ana", a, n=1)
    assert v > a
    assert isinstance(store.history("ana")[v], Void)


def test_voided_attempt_stops_counting(store):
    for i in range(3):
        attempt(store, "ana", "fractions", True, n=i)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.MASTERED

    void(store, "ana", 1, n=3)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.PRACTICING


def test_void_does_not_erase_history(store):
    a = attempt(store, "ana", "fractions", True, n=0)
    void(store, "ana", a, n=1)

    log = store.history("ana")
    assert len(log) == 2
    assert isinstance(log[0], Attempt)
    assert log[0].seq == a
    assert log[1].voided_seq == a
    assert log[1].actor_id == "teacher-9"
    assert log[1].reason == "wrong student"


def test_void_applies_retroactively_to_earlier_points_in_history(store):
    """Voids apply to every point in history, including earlier points.

    The void is recorded at seq 3. A query about seq 2 must already reflect
    it. History is append-only. The answers computed from history are not.
    """
    for i in range(3):
        attempt(store, "ana", "fractions", True, n=i)
    assert store.mastery_at("ana", 2)["fractions"] is MasteryLevel.MASTERED

    void(store, "ana", 1, n=3)

    assert store.mastery_at("ana", 2)["fractions"] is MasteryLevel.PRACTICING


def test_voiding_only_skill_attempt_makes_it_unseen(store):
    a = attempt(store, "ana", "fractions", True, n=0)
    attempt(store, "ana", "decimals", True, n=1)
    void(store, "ana", a, n=2)

    assert "fractions" not in store.current_mastery("ana")


def test_void_can_restore_mastery_by_removing_a_wrong_answer(store):
    for i in range(3):
        attempt(store, "ana", "fractions", True, n=i)
    bad = attempt(store, "ana", "fractions", False, n=3)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.PRACTICING

    void(store, "ana", bad, n=4)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.MASTERED


def test_compare_across_a_void_shows_no_change(store):
    """Voids are retroactive, so both sides of the comparison already see it.

    Before the void, mastery at seq 2 was MASTERED. After the void is recorded
    at seq 3, mastery at seq 2 is PRACTICING, and so is mastery at seq 3.
    Comparing 2 to 3 therefore reports nothing, even though the number a
    teacher saw yesterday for seq 2 has changed.
    """
    for i in range(3):
        attempt(store, "ana", "fractions", True, n=i)
    assert store.mastery_at("ana", 2)["fractions"] is MasteryLevel.MASTERED

    v = void(store, "ana", 1, n=3)

    assert store.mastery_at("ana", 2)["fractions"] is MasteryLevel.PRACTICING
    diff = store.compare("ana", from_seq=2, to_seq=v)
    assert diff.improved == ()
    assert diff.regressed == ()
    assert diff.newly_seen == ()


def test_double_void_is_rejected(store):
    a = attempt(store, "ana", "fractions", True, n=0)
    void(store, "ana", a, n=1)
    with pytest.raises(ValueError):
        void(store, "ana", a, n=2)


def test_voiding_unknown_seq_is_rejected(store):
    attempt(store, "ana", "fractions", True, n=0)
    with pytest.raises(ValueError):
        void(store, "ana", 99, n=1)


def test_voiding_a_void_is_rejected(store):
    a = attempt(store, "ana", "fractions", True, n=0)
    v = void(store, "ana", a, n=1)
    with pytest.raises(ValueError):
        void(store, "ana", v, n=2)


def test_voiding_for_a_learner_with_no_history_is_rejected(store):
    attempt(store, "ana", "fractions", True, n=0)
    with pytest.raises(ValueError):
        void(store, "ben", 0, n=1)
