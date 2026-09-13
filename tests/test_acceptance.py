"""The contract. These pass today and must keep passing."""

from datetime import datetime, timedelta, timezone

import pytest

from progress.models import MasteryLevel, Source
from progress.store import ProgressStore

T0 = datetime(2026, 9, 1, tzinfo=timezone.utc)


def at(n: int) -> datetime:
    return T0 + timedelta(minutes=n)


@pytest.fixture
def store() -> ProgressStore:
    return ProgressStore()


def attempt(store, learner, skill, correct, n=0, source=Source.AI_TUTOR):
    return store.record_attempt(
        learner_id=learner,
        skill_id=skill,
        correct=correct,
        source=source,
        actor_id="tutor-1" if source is Source.AI_TUTOR else "teacher-9",
        at=at(n),
    )


def test_unseen_skill_is_absent(store):
    attempt(store, "ana", "fractions", True)
    assert "decimals" not in store.current_mastery("ana")


def test_one_correct_attempt_is_practicing(store):
    attempt(store, "ana", "fractions", True)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.PRACTICING


def test_three_consecutive_correct_is_mastered(store):
    for i in range(3):
        attempt(store, "ana", "fractions", True, n=i)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.MASTERED


def test_mastery_regresses_after_incorrect(store):
    for i in range(3):
        attempt(store, "ana", "fractions", True, n=i)
    attempt(store, "ana", "fractions", False, n=3)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.PRACTICING


def test_streak_is_the_three_most_recent_not_any_three(store):
    attempt(store, "ana", "fractions", True, n=0)
    attempt(store, "ana", "fractions", True, n=1)
    attempt(store, "ana", "fractions", False, n=2)
    attempt(store, "ana", "fractions", True, n=3)
    assert store.current_mastery("ana")["fractions"] is MasteryLevel.PRACTICING


def test_mastery_at_is_point_in_time(store):
    for i in range(3):
        attempt(store, "ana", "fractions", True, n=i)
    attempt(store, "ana", "fractions", False, n=3)

    assert store.mastery_at("ana", 2)["fractions"] is MasteryLevel.MASTERED
    assert store.mastery_at("ana", 3)["fractions"] is MasteryLevel.PRACTICING


def test_mastery_at_before_any_event_is_empty(store):
    attempt(store, "ana", "fractions", True)
    assert store.mastery_at("ana", -1) == {}


def test_learners_are_independent(store):
    for i in range(3):
        attempt(store, "ana", "fractions", True, n=i)
    attempt(store, "ben", "fractions", False, n=0)

    assert store.current_mastery("ana")["fractions"] is MasteryLevel.MASTERED
    assert store.current_mastery("ben")["fractions"] is MasteryLevel.PRACTICING
    assert store.learners() == ["ana", "ben"]


def test_attempt_records_who_and_when(store):
    seq = attempt(store, "ana", "fractions", True, n=7, source=Source.TEACHER)
    event = store.history("ana")[seq]
    assert event.source is Source.TEACHER
    assert event.actor_id == "teacher-9"
    assert event.at == at(7)


def test_history_is_ordered_and_paginated(store):
    for i in range(5):
        attempt(store, "ana", f"skill-{i}", True, n=i)

    assert [e.seq for e in store.history("ana")] == [0, 1, 2, 3, 4]
    assert [e.seq for e in store.history("ana", offset=1, limit=2)] == [1, 2]
    assert store.history("ana", offset=99) == []


def test_compare_reports_improved_regressed_and_new(store):
    for i in range(3):
        attempt(store, "ana", "fractions", True, n=i)
    for i in range(3):
        attempt(store, "ana", "decimals", True, n=3 + i)
    before = store.record_attempt(
        "ana", "ratios", True, Source.AI_TUTOR, "tutor-1", at(6)
    )
    attempt(store, "ana", "fractions", False, n=7)

    diff = store.compare("ana", from_seq=before, to_seq=7)

    assert [c.skill_id for c in diff.regressed] == ["fractions"]
    assert diff.regressed[0].before is MasteryLevel.MASTERED
    assert diff.regressed[0].after is MasteryLevel.PRACTICING
    assert diff.improved == ()
    assert diff.newly_seen == ()


def test_compare_flags_first_encounter_as_newly_seen(store):
    attempt(store, "ana", "fractions", True, n=0)
    attempt(store, "ana", "decimals", True, n=1)

    diff = store.compare("ana", from_seq=0, to_seq=1)
    assert [c.skill_id for c in diff.newly_seen] == ["decimals"]
    assert diff.newly_seen[0].before is MasteryLevel.UNSEEN


def test_compare_ignores_unchanged_skills(store):
    for i in range(20):
        attempt(store, "ana", f"skill-{i}", True, n=i)
    attempt(store, "ana", "skill-0", True, n=20)
    attempt(store, "ana", "skill-0", True, n=21)

    diff = store.compare("ana", from_seq=19, to_seq=21)
    assert [c.skill_id for c in diff.improved] == ["skill-0"]
    assert diff.regressed == ()
    assert diff.newly_seen == ()
