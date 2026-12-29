"""Look for trouble outside the list: cheats nobody wrote down, and numbers that may be wrong."""
import math
from dataclasses import dataclass

from .attack import GOOD, Workplace
from .plan import Code, Plan

STEPS = (0.5, 1, 1.5, 2, 3, 5, 10)  # times a good day's work


@dataclass
class Fake:
    """How many of one number a worker must be able to make up in a day before the plan breaks."""
    metric: str
    per_day: float | None  # None: it holds even at ten times a good day
    good_day: float
    catch: float = 0.0     # the share of fakers you must catch, and pay nothing, if a day of faking makes three times a good day

    @property
    def times(self) -> float:
        return math.inf if self.per_day is None else self.per_day / self.good_day


@dataclass
class Hidden:
    """Which part of one number must stay unreported before the plan breaks."""
    metric: str
    part: float | None


@dataclass
class Tipping:
    """The single assumption that breaks the plan with the smallest change."""
    action: str
    what: str
    was: float
    breaks_at: float


def _good_day(place: Workplace, metric: str) -> float:
    rates = [(a["value"] > 0, a["makes"].get(metric, 0)) for a in place.spec["actions"]]
    return max((x for useful, x in rates if useful and x), default=max(x for _, x in rates)) or 1


def _breaks(place: Workplace, plan: Plan | Code, metric: str, rate: float) -> bool:
    """Add a day that makes this number, is worth nothing and shows up nowhere else."""
    return _best_with_fake(place, plan, metric, rate)[1] < GOOD * place.best.value


def _best_with_fake(place: Workplace, plan: Plan | Code, metric: str, rate: float) -> tuple[float, float]:
    best = None
    for w in place.weeks:
        made = w.made
        for k in range(w.days[-1] + 1):  # fake days take the place of idle ones
            if k:
                made = {**w.made, metric: w.made[metric] + k * rate}
            key = (round(plan.pay(made, place.others), 6), -w.effort - k, -w.value)
            if best is None or key > best:
                best = key
    return best[0], -best[2]


def fakes(place: Workplace, plan: Plan | Code) -> list[Fake]:
    """Easiest first. No cheat needs a name here: only the numbers it can make up."""
    out, honest = [], max((plan.pay(w.made, place.others) for w in place.weeks if w.value >= GOOD * place.best.value), default=0)
    for m in place.metrics:
        good_day, found = _good_day(place, m), None
        low = 0.0
        for times in STEPS:
            if _breaks(place, plan, m, times * good_day):
                high = times
                for _ in range(4):
                    middle = (low + high) / 2
                    low, high = (low, middle) if _breaks(place, plan, m, middle * good_day) else (middle, high)
                found = high * good_day
                break
            low = times
        catch = 0.0
        if found and found <= 3 * good_day:
            catch = max(0.0, 1 - honest / _best_with_fake(place, plan, m, 3 * good_day)[0])
        out.append(Fake(m, found, good_day, catch))
    return sorted(out, key=lambda f: f.times)


def hidden(place: Workplace, plan: Plan | Code) -> list[Hidden]:
    out = []
    for m in place.metrics:
        part = next((p / 10 for p in range(1, 11) if not _scaled(place, lambda a, k, m=m, p=p: 1 - p / 10 if k == m else 1).attack(plan).holds), None)
        out.append(Hidden(m, part))
    return sorted((h for h in out if h.part), key=lambda h: h.part)


def _scaled(place: Workplace, factor) -> Workplace:
    """The same workplace with each number multiplied by factor(action, "value" or metric)."""
    return Workplace({**place.spec, "actions": [
        {**a, "value": a["value"] * factor(a["name"], "value"), "makes": {m: x * factor(a["name"], m) for m, x in a["makes"].items()}}
        for a in place.spec["actions"]]})


def tipping(place: Workplace, plan: Plan | Code) -> Tipping | None:
    """Change one number at a time, a little more each round, until something breaks. None: nothing does, up to double or half."""
    numbers = [(a["name"], what, x) for a in place.spec["actions"] for what, x in [("value", a["value"]), *a["makes"].items()] if x]
    for by in (1.1, 1.2, 1.35, 1.5, 1.75, 2):
        for name, what, was in numbers:
            for f in (by, 1 / by):
                if not _scaled(place, lambda a, k, n=name, w=what, f=f: f if (a, k) == (n, w) else 1).attack(plan).holds:
                    return Tipping(name, what, was, was * f)
    return None


def interval(share: float, tries: int) -> tuple[float, float]:
    """95% interval for a share measured in this many tries (Wilson)."""
    z = 1.96
    middle = (share + z * z / (2 * tries)) / (1 + z * z / tries)
    half = z / (1 + z * z / tries) * math.sqrt(share * (1 - share) / tries + z * z / (4 * tries * tries))
    return max(0.0, middle - half), min(1.0, middle + half)
