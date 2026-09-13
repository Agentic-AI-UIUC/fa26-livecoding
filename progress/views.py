from django.http import Http404
from django.shortcuts import render

from progress.demo_data import demo_store
from progress.models import MasteryLevel

TIMELINE_POINTS = 400


def _store():
    return demo_store()


def learner_index(request):
    store = _store()
    rows = []
    for learner_id in store.learners():
        mastery = store.current_mastery(learner_id)
        rows.append(
            {
                "learner_id": learner_id,
                "attempts": len(store.history(learner_id)),
                "mastered": sum(
                    1 for lvl in mastery.values() if lvl is MasteryLevel.MASTERED
                ),
                "practicing": sum(
                    1 for lvl in mastery.values() if lvl is MasteryLevel.PRACTICING
                ),
            }
        )
    return render(request, "progress/index.html", {"rows": rows})


def learner_detail(request):
    store = _store()
    learner_id = request.GET.get("id", "")
    log = store.history(learner_id)
    if not log:
        raise Http404(f"no such learner: {learner_id!r}")

    at = int(request.GET.get("at", len(log) - 1))
    at = max(-1, min(at, len(log) - 1))

    mastery = sorted(store.mastery_at(learner_id, at).items())
    return render(
        request,
        "progress/learner.html",
        {
            "learner_id": learner_id,
            "at": at,
            "last_seq": len(log) - 1,
            "mastery": mastery,
            "recent": list(reversed(log[max(0, at - 19) : at + 1])),
        },
    )


def learner_timeline(request):
    """Mastery counts sampled across the whole term.

    Teachers open this page at the start of each week.
    """
    store = _store()
    learner_id = request.GET.get("id", "")
    log = store.history(learner_id)
    if not log:
        raise Http404(f"no such learner: {learner_id!r}")

    last = len(log) - 1
    step = max(1, (last + 1) // TIMELINE_POINTS)
    points = []
    for seq in range(0, last + 1, step):
        mastery = store.mastery_at(learner_id, seq)
        points.append(
            {
                "seq": seq,
                "mastered": sum(
                    1 for lvl in mastery.values() if lvl is MasteryLevel.MASTERED
                ),
                "touched": len(mastery),
            }
        )

    peak = max((p["touched"] for p in points), default=1) or 1
    for p in points:
        p["mastered_pct"] = round(100 * p["mastered"] / peak)
        p["touched_pct"] = round(100 * p["touched"] / peak)

    return render(
        request,
        "progress/timeline.html",
        {"learner_id": learner_id, "points": points, "samples": len(points)},
    )
