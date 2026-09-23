from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class MasteryLevel(str, Enum):
    UNSEEN = "unseen"
    PRACTICING = "practicing"
    MASTERED = "mastered"


class Source(str, Enum):
    """What generated an attempt."""

    TEACHER = "teacher"
    AI_TUTOR = "ai_tutor"


@dataclass(frozen=True)
class Attempt:
    seq: int
    learner_id: str
    skill_id: str
    correct: bool
    source: Source
    actor_id: str
    at: datetime


@dataclass(frozen=True)
class Void:
    seq: int
    learner_id: str
    voided_seq: int
    reason: str
    actor_id: str
    at: datetime


@dataclass(frozen=True)
class SkillChange:
    skill_id: str
    before: MasteryLevel
    after: MasteryLevel


@dataclass(frozen=True)
class ProgressDiff:
    learner_id: str
    from_seq: int
    to_seq: int
    improved: tuple[SkillChange, ...]
    regressed: tuple[SkillChange, ...]
    newly_seen: tuple[SkillChange, ...]
