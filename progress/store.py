"""In-memory progress tracker for the AI tutoring platform.

Written last term. It is correct. It was fast when each learner had a few
hundred attempts. Learners in the intensive program now have tens of thousands.
"""

from __future__ import annotations

from datetime import datetime, timezone

from progress.models import (
    Attempt,
    MasteryLevel,
    ProgressDiff,
    SkillChange,
    Source,
    Void,
)

MASTERY_STREAK = 3


class ProgressStore:
    def __init__(self) -> None:
        self._events: dict[str, list] = {}

    def _log(self, learner_id: str) -> list:
        return self._events.setdefault(learner_id, [])

    def record_attempt(
        self,
        learner_id: str,
        skill_id: str,
        correct: bool,
        source: Source,
        actor_id: str,
        at: datetime | None = None,
    ) -> int:
        log = self._log(learner_id)
        event = Attempt(
            seq=len(log),
            learner_id=learner_id,
            skill_id=skill_id,
            correct=correct,
            source=source,
            actor_id=actor_id,
            at=at or datetime.now(timezone.utc),
        )
        log.append(event)
        return event.seq

    def void_attempt(
        self,
        learner_id: str,
        seq: int,
        reason: str,
        actor_id: str,
        at: datetime | None = None,
    ) -> int:
        raise NotImplementedError(
            "Voiding was specced but never built. See instructions.md."
        )

    def mastery_at(self, learner_id: str, seq: int) -> dict[str, MasteryLevel]:
        """Mastery of every skill this learner has touched, as of event `seq`."""
        log = self._events.get(learner_id, [])
        if seq < 0:
            return {}

        streaks: dict[str, list[bool]] = {}
        for event in log[: seq + 1]:
            if isinstance(event, Attempt):
                streaks.setdefault(event.skill_id, []).append(event.correct)

        return {
            skill_id: self._level(results)
            for skill_id, results in streaks.items()
        }

    def current_mastery(self, learner_id: str) -> dict[str, MasteryLevel]:
        return self.mastery_at(learner_id, len(self._events.get(learner_id, [])) - 1)

    @staticmethod
    def _level(results: list[bool]) -> MasteryLevel:
        if not results:
            return MasteryLevel.UNSEEN
        recent = results[-MASTERY_STREAK:]
        if len(recent) == MASTERY_STREAK and all(recent):
            return MasteryLevel.MASTERED
        return MasteryLevel.PRACTICING

    def compare(self, learner_id: str, from_seq: int, to_seq: int) -> ProgressDiff:
        before = self.mastery_at(learner_id, from_seq)
        after = self.mastery_at(learner_id, to_seq)

        order = {
            MasteryLevel.UNSEEN: 0,
            MasteryLevel.PRACTICING: 1,
            MasteryLevel.MASTERED: 2,
        }

        improved: list[SkillChange] = []
        regressed: list[SkillChange] = []
        newly_seen: list[SkillChange] = []

        for skill_id, after_level in after.items():
            before_level = before.get(skill_id, MasteryLevel.UNSEEN)
            if before_level == after_level:
                continue
            change = SkillChange(skill_id, before_level, after_level)
            if before_level == MasteryLevel.UNSEEN:
                newly_seen.append(change)
            elif order[after_level] > order[before_level]:
                improved.append(change)
            else:
                regressed.append(change)

        key = lambda c: c.skill_id  # noqa: E731
        return ProgressDiff(
            learner_id=learner_id,
            from_seq=from_seq,
            to_seq=to_seq,
            improved=tuple(sorted(improved, key=key)),
            regressed=tuple(sorted(regressed, key=key)),
            newly_seen=tuple(sorted(newly_seen, key=key)),
        )

    def history(
        self, learner_id: str, *, offset: int = 0, limit: int | None = None
    ) -> list:
        log = self._events.get(learner_id, [])
        end = len(log) if limit is None else offset + limit
        return log[offset:end]

    def learners(self) -> list[str]:
        return sorted(self._events)
