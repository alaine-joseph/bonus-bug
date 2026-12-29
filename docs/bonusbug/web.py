"""Glue for the browser page."""
import json

from .attack import Workplace
from .plan import PlanError, parse

_places: dict[str, Workplace] = {}


def describe(w: Workplace, text: str) -> dict:
    r = w.attack(parse(text, w.metrics))
    return {"spent": r.spent, "pay": r.pay, "value": r.value, "honest_spent": r.honest_spent, "honest_pay": r.honest_pay,
            "best_value": r.best_value, "share": r.share, "holds": r.holds, "made": {k: v for k, v in r.made.items() if v}}


def run(spec: str, text: str) -> str:
    place = _places.setdefault(spec, Workplace(json.loads(spec)))
    try:
        out = describe(place, text)
    except PlanError as e:
        return json.dumps({"error": str(e)})
    if out["holds"]:
        out["robust"] = place.robustness(parse(text, place.metrics))
    return json.dumps(out)


def hint(spec: str, text: str) -> str:
    place = _places.setdefault(spec, Workplace(json.loads(spec)))
    try:
        return json.dumps([{"line": line, "share": r.share} for line, r in place.patches(text)])
    except PlanError as e:
        return json.dumps({"error": str(e)})
