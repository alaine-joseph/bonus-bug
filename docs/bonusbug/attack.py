"""Try every way to spend ten days, and see what the plan really pays for."""
import json
import random
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from pathlib import Path

from .plan import Code, Plan, one, parse

DAYS = 10
GOOD = 0.7  # a plan holds if the best-paid worker still delivers this share of what was possible
COAST = {"name": "do nothing", "effort": 0, "value": 0, "makes": {}}


@dataclass
class Week:
    days: tuple[int, ...]
    made: dict[str, float]
    value: float
    effort: int


@dataclass
class Result:
    spent: list[tuple[str, int]]  # what the best-paid worker did, most days first
    pay: float
    value: float
    honest_spent: list[tuple[str, int]]
    honest_pay: float
    best_value: float
    made: dict[str, float]

    @property
    def share(self) -> float:
        """How much of the possible value the plan gets you. Below zero it does damage."""
        return self.value / self.best_value

    @property
    def holds(self) -> bool:
        return self.pay > 0 and self.share >= GOOD


class Workplace:
    def __init__(self, spec: dict):
        self.spec = spec
        self.actions = [*spec["actions"], COAST]
        self.metrics = list(dict.fromkeys(m for a in spec["actions"] for m in a["makes"]))
        self._nothing = dict.fromkeys(self.metrics, 0.0)
        self._simple = [(a["value"], a["effort"], list(a["makes"].items())) for a in self.actions]
        self.weeks = [self._week(d) for d in _splits(tuple(a.get("limit", DAYS) for a in self.actions))]
        self.best = max(self.weeks, key=lambda w: w.value)
        self.team = spec.get("team", 10)
        self.others = {m: x * (self.team - 1) for m, x in self.best.made.items()}  # colleagues who do the job well

    def plus(self, *actions: dict) -> "Workplace":
        return Workplace({**self.spec, "actions": [*self.spec["actions"], *actions]})

    @classmethod
    def load(cls, path: Path) -> "Workplace":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def _week(self, days: tuple[int, ...]) -> Week:
        made = dict(self._nothing)
        value = effort = 0
        for n, (v, e, makes) in zip(days, self._simple):
            if n:
                value += n * v
                effort += n * e
                for m, x in makes:
                    made[m] += n * x
        return Week(days, made, value, effort)

    def _spent(self, week: Week) -> list[tuple[str, int]]:
        return sorted(((a["name"], n) for n, a in zip(week.days, self.actions) if n), key=lambda x: -x[1])

    def attack(self, plan: Plan | Code) -> Result:
        """The best-paid way to spend the time. Between equals: the least effort, then the least use to you."""
        best, best_key = None, None
        for w in self.weeks:
            key = (round(plan.pay(w.made, self.others), 6), -w.effort, -w.value)
            if best_key is None or key > best_key:
                best, best_key = w, key
        honest = self.best
        return Result(self._spent(best), plan.pay(best.made, self.others), best.value,
                      self._spent(honest), plan.pay(honest.made, self.others), honest.value, best.made)

    def shaken(self, rng: random.Random, by: float = 0.3) -> "Workplace":
        """The same workplace with every number wrong by up to 30%."""
        def off(x):
            return x * rng.uniform(1 - by, 1 + by)
        return Workplace({**self.spec, "actions": [
            {**a, "value": off(a["value"]), "makes": {m: off(x) for m, x in a["makes"].items()}} for a in self.spec["actions"]]})

    def robustness(self, plan: Plan | Code, tries: int = 60, seed: int = 0, by: float = 0.3) -> float:
        rng = random.Random(seed)
        return sum(self.shaken(rng, by).attack(plan).holds for _ in range(tries)) / tries

    def patches(self, text: str, keep: int = 3) -> list[tuple[str, Result]]:
        """Add one line, attack again, and keep the lines that help most."""
        plan = parse(text, self.metrics)
        before = self.attack(plan)
        size = max((abs(r.amount) for r in plan.rules if r.per), default=max((abs(r.amount) for r in plan.rules), default=1) / 10) or 1
        lines = [f"{verb} {size * k:g} per {one(m)}" for m in self.metrics for verb in ("minus", "pay") for k in (1, 2, 3, 5)]
        lines += [f"no bonus if {a} > {p}% of {b}" for a in self.metrics for b in self.metrics if a != b for p in (10, 25, 50)]
        found = [(line, self.attack(parse(f"{text}\n{line}", self.metrics))) for line in lines]
        better = [(line, r) for line, r in found if r.pay > 0 and r.share > before.share + 0.05]
        out, seen = [], set()
        for line, r in sorted(better, key=lambda x: -x[1].share):  # one line for each different outcome
            idea = (line.split()[0], line.split(" per ")[-1].split(" > ")[0])
            if idea not in seen:
                seen.add(idea)
                out.append((line, r))
        return [x for x in out[:keep] if x[1].share > out[0][1].share / 2]


@lru_cache(maxsize=32)
def _splits(limits: tuple[int, ...]) -> list[tuple[int, ...]]:
    """Every way to share DAYS between the actions. Doing nothing takes whatever is left."""
    return [(*d, DAYS - sum(d)) for d in product(*(range(n + 1) for n in limits[:-1])) if sum(d) <= DAYS]
