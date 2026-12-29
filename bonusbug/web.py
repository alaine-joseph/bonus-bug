"""Glue for the browser page."""
import json
from functools import lru_cache

from .attack import Workplace
from .plan import PlanError, parse
from .stress import fakes, hidden, interval, tipping
from .team import spread


@lru_cache(maxsize=32)
def _place(spec: str) -> Workplace:
    return Workplace(json.loads(spec))


def describe(w: Workplace, text: str) -> dict:
    r = w.attack(parse(text, w.metrics))
    return {"spent": r.spent, "pay": r.pay, "value": r.value, "honest_spent": r.honest_spent, "honest_pay": r.honest_pay,
            "best_value": r.best_value, "share": r.share, "holds": r.holds, "made": {k: v for k, v in r.made.items() if v}}


def run(spec: str, text: str) -> str:
    place = _place(spec)
    try:
        out = describe(place, text)
    except PlanError as e:
        return json.dumps({"error": str(e)})
    if out["holds"]:
        out["robust"] = place.robustness(parse(text, place.metrics))
        out["between"] = interval(out["robust"], 60)
    return json.dumps(out)


def stress(spec: str, text: str) -> str:
    """What the plan relies on, if it holds, and what a team does with it in a year."""
    place = _place(spec)
    try:
        plan = parse(text, place.metrics)
    except PlanError as e:
        return json.dumps({"error": str(e)})
    out = {"team": [vars(m) for m in spread(place, plan)], "size": place.team}
    if place.attack(plan).holds:
        t = tipping(place, plan)
        out |= {"fakes": [vars(f) for f in fakes(place, plan) if f.times <= 3], "hidden": [vars(h) for h in hidden(place, plan) if h.part < 1],
                "tipping": t and vars(t)}
    return json.dumps(out)


def hint(spec: str, text: str) -> str:
    place = _place(spec)
    try:
        return json.dumps([{"line": line, "share": r.share} for line, r in place.patches(text)])
    except PlanError as e:
        return json.dumps({"error": str(e)})
