"""Demo cohort, built at startup. There is no database. All data is in memory."""

from __future__ import annotations

import random
from datetime import UTC, datetime, timedelta
from functools import lru_cache

from progress.models import Source
from progress.store import ProgressStore

T0 = datetime(2026, 1, 12, tzinfo=UTC)

SKILLS = [
    "fractions",
    "decimals",
    "ratios",
    "percent",
    "neg-numbers",
    "exponents",
    "linear-eq",
    "slope",
    "systems",
    "quadratics",
    "factoring",
    "functions",
]

COHORT = [
    ("ana", 20000),
    ("ben", 900),
    ("chidi", 60),
    ("dara", 5),
]


@lru_cache(maxsize=1)
def demo_store() -> ProgressStore:
    store = ProgressStore()
    rng = random.Random(20260912)

    for learner_id, n in COHORT:
        skill_skill = rng.random() * 0.3 + 0.5
        for i in range(n):
            skill = SKILLS[rng.randrange(len(SKILLS))]
            store.record_attempt(
                learner_id=learner_id,
                skill_id=skill,
                correct=rng.random() < skill_skill + min(i / max(n, 1) * 0.25, 0.25),
                source=Source.AI_TUTOR if rng.random() < 0.8 else Source.TEACHER,
                actor_id="tutor-1" if rng.random() < 0.8 else "ms-okafor",
                at=T0 + timedelta(minutes=12 * i),
            )
    return store
