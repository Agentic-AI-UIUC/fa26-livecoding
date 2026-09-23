"""Scaling tests. Slow to run. The current implementation fails these."""

import random
import time
from datetime import UTC, datetime, timedelta

import pytest

from progress.models import Source
from progress.store import ProgressStore

T0 = datetime(2026, 9, 1, tzinfo=UTC)
N_ATTEMPTS = 20_000
N_SKILLS = 60


@pytest.fixture(scope="module")
def big_store() -> ProgressStore:
    rng = random.Random(1234)
    store = ProgressStore()
    for i in range(N_ATTEMPTS):
        store.record_attempt(
            learner_id="ana",
            skill_id=f"skill-{rng.randrange(N_SKILLS)}",
            correct=rng.random() < 0.7,
            source=Source.AI_TUTOR,
            actor_id="tutor-1",
            at=T0 + timedelta(seconds=i),
        )
    return store


def _fastest(fn, repeats: int = 5) -> float:
    best = float("inf")
    for _ in range(repeats):
        start = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - start)
    return best


def test_mastery_at_does_not_scan_the_whole_history(big_store):
    """Deep queries must not cost proportionally more than shallow ones.

    Replaying from event 0 makes a query at seq 19,000 about 190 times the work
    of a query at seq 100. Any approach that avoids the full replay keeps the
    ratio close to 1.
    """
    shallow = _fastest(lambda: big_store.mastery_at("ana", 100))
    deep = _fastest(lambda: big_store.mastery_at("ana", N_ATTEMPTS - 1_000))

    ratio = deep / max(shallow, 1e-9)
    assert ratio < 10, (
        f"query at seq {N_ATTEMPTS - 1000} cost {ratio:.0f}x a query at seq 100 "
        f"({deep * 1e3:.1f}ms vs {shallow * 1e3:.1f}ms). History is being replayed."
    )


def test_deep_queries_cost_the_same_as_shallow_ones(big_store):
    """Loading a term timeline issues hundreds of these queries.

    This test does not depend on machine speed. It compares a batch of deep
    queries against a batch of shallow queries on the same machine, so a
    faster machine does not change the result.
    """
    rng = random.Random(99)
    deep_targets = [rng.randrange(N_ATTEMPTS // 2, N_ATTEMPTS) for _ in range(200)]
    shallow_targets = [rng.randrange(0, 200) for _ in range(200)]

    def run(targets):
        for seq in targets:
            big_store.mastery_at("ana", seq)

    deep = _fastest(lambda: run(deep_targets), repeats=3)
    shallow = _fastest(lambda: run(shallow_targets), repeats=3)

    ratio = deep / max(shallow, 1e-9)
    assert ratio < 10, (
        f"200 deep queries cost {ratio:.0f}x 200 shallow ones "
        f"({deep * 1e3:.0f}ms vs {shallow * 1e3:.0f}ms)"
    )


def test_recording_stays_fast_as_history_grows(big_store):
    """Whatever you precompute must not make recording attempts slow."""
    store = ProgressStore()

    def write_batch(n: int) -> float:
        start = time.perf_counter()
        for i in range(n):
            store.record_attempt(
                "ben",
                f"skill-{i % N_SKILLS}",
                True,
                Source.AI_TUTOR,
                "tutor-1",
                T0 + timedelta(seconds=i),
            )
        return time.perf_counter() - start

    first = write_batch(2_000)
    for _ in range(8):
        write_batch(2_000)
    last = write_batch(2_000)

    assert last < first * 5 + 0.05, (
        f"writes degraded from {first * 1e3:.0f}ms to {last * 1e3:.0f}ms per 2k"
    )
