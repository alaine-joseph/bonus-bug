"""Put a whole team on the plan and watch a trick spread from desk to desk."""
import random
from dataclasses import dataclass

from .attack import GOOD, Week, Workplace
from .plan import Code, Plan

MONTHS = 12
NEVER = 0.3       # this share of people never cheats, whatever it pays
THINKS = 0.05     # chance per month that someone works out the best trick alone
SEES = 3          # colleagues whose pay a person hears about each month


@dataclass
class Month:
    cheating: float  # share of the team
    value: float     # share of what was possible
    pay: float       # average


def spread(place: Workplace, plan: Plan | Code, runs: int = 20, seed: int = 0, never: float = NEVER) -> list[Month]:
    """Everyone starts by doing the job well. Each person needs a different raise before they give that up.

    The first month in the list is the start.
    """
    totals = [[0.0, 0.0, 0.0] for _ in range(MONTHS + 1)]
    fixed = None if any(getattr(r, "shared", False) for r in getattr(plan, "rules", ())) else _best(place, plan, place.others)
    for run in range(runs):
        rng = random.Random(f"{seed}-{run}")
        n = place.team
        week = [place.best] * n
        # the raise, as a share of honest pay, for which this person would cheat
        price = [float("inf") if rng.random() < never else rng.expovariate(1 / 0.5) for _ in range(n)]
        for month in range(MONTHS + 1):
            made = {m: sum(w.made[m] for w in week) for m in place.metrics}
            pay = [plan.pay(w.made, {m: made[m] - w.made[m] for m in made}) for w in week]
            for i, x in enumerate((sum(_cheats(w, place) for w in week) / n, sum(w.value for w in week) / n / place.best.value, sum(pay) / n)):
                totals[month][i] += x / runs
            trick = fixed or _best(place, plan, {m: x * (n - 1) / n for m, x in made.items()})
            after = list(week)
            for i in range(n):
                seen = [week[j] for j in rng.sample([j for j in range(n) if j != i], min(SEES, n - 1))]
                if rng.random() < THINKS:
                    seen.append(trick)
                others = {m: made[m] - week[i].made[m] for m in made}
                for w in seen:
                    raise_ = plan.pay(w.made, others) - plan.pay(after[i].made, others)
                    needed = price[i] * max(plan.pay(place.best.made, others), 1) if _cheats(w, place) and not _cheats(after[i], place) else 0
                    if raise_ > 1e-9 and raise_ >= needed and (price[i] < float("inf") or not _cheats(w, place)):
                        after[i] = w
            week = after
    return [Month(*t) for t in totals]


def _best(place: Workplace, plan: Plan | Code, others: dict[str, float]) -> Week:
    return max(place.weeks, key=lambda w: (round(plan.pay(w.made, others), 6), -w.effort, -w.value))


def _cheats(week: Week, place: Workplace) -> bool:
    return week.value < GOOD * place.best.value
