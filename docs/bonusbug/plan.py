"""The language of bonus plans: one rule per line, close to how people write them."""
import math
import re
from collections.abc import Callable
from dataclasses import dataclass

NUM = r"[$€£₹]?\s*(\d[\d,]*(?:\.\d+)?)"
OPS = {">": lambda a, b: a > b, ">=": lambda a, b: a >= b, "<": lambda a, b: a < b, "<=": lambda a, b: a <= b}
WORDS = [(r"is )?(?:more|higher|greater) than", ">"), (r"is )?(?:less|lower|fewer) than", "<"), (r"is )?at least", ">="), (r"is )?at most", "<="),
         (r"is )?(?:above|over)", ">"), (r"is )?(?:below|under)", "<")]


class PlanError(ValueError):
    pass


@dataclass
class Test:
    metric: str
    op: str
    amount: float
    of: str | None  # "10% of tickets closed"

    def holds(self, made: dict[str, float]) -> bool:
        limit = self.amount if self.of is None else self.amount / 100 * made[self.of]
        return OPS[self.op](made[self.metric], limit)


@dataclass
class Rule:
    amount: float = 0          # negative takes money away
    per: str | None = None     # None is a one-off payment
    cap: float | None = None
    test: Test | None = None
    veto: bool = False         # "no bonus if ..."
    shared: bool = False       # "share 1000 by tickets closed": the team divides one pot


@dataclass
class Plan:
    rules: list[Rule]

    def pay(self, made: dict[str, float], others: dict[str, float] | None = None) -> float:
        """`others` is what the rest of the team made. It only matters for a shared pot."""
        total = 0.0
        for r in self.rules:
            if r.test and not r.test.holds(made):
                continue
            if r.veto:
                return 0.0
            if r.shared:
                everyone = made[r.per] + (others or {}).get(r.per, 0)
                total += r.amount * made[r.per] / everyone if everyone else 0
                continue
            earned = r.amount * (1 if r.per is None else made[r.per])
            total += earned if r.cap is None else min(earned, r.cap)
        return max(total, 0.0)


@dataclass
class Code:
    """A reward written in Python, such as the one an AI is trained on."""
    reward: Callable[[dict[str, float]], float]

    def pay(self, made: dict[str, float], others: dict[str, float] | None = None) -> float:
        x = float(self.reward(dict(made)))
        if not math.isfinite(x):
            raise PlanError(f"The reward function returned {x} for {made}.")
        return x


def one(name: str) -> str:
    """'tickets closed' -> 'ticket closed', to read well after 'per'."""
    return re.sub(r"\b(\w+(?:sh|ch|ss|x))es\b|\b(\w*[^\Ws])s\b", lambda m: m[1] or m[2], name)


def _singular(name: str) -> str:
    return one(name.lower().replace("-", " "))


def _metric(text: str, metrics: list[str], line: str) -> str:
    for m in metrics:
        if _singular(m) == _singular(text):
            return m
    raise PlanError(f'"{text.strip()}" is not measured here. You can use: {", ".join(metrics)}.')


def _test(text: str, metrics: list[str], line: str) -> Test:
    for words, op in WORDS:
        text = re.sub(rf"\b(?:{words}\b", op, text)
    m = re.fullmatch(rf"(.+?)\s*(>=|<=|>|<)\s*{NUM}\s*(?:%\s*of\s+(.+))?", text.strip())
    if not m:
        raise PlanError(f'I can\'t read the condition in "{line}". Try "if tickets reopened > 10% of tickets closed".')
    return Test(_metric(m[1], metrics, line), m[2], float(m[3].replace(",", "")), _metric(m[4], metrics, line) if m[4] else None)


def parse(text: str, metrics: list[str]) -> Plan:
    rules = []
    for raw in text.splitlines():
        line = raw.strip().rstrip(".").lower()
        if not line or line.startswith("#"):
            continue
        line, _, condition = line.partition(" if ")
        test = _test(condition, metrics, raw.strip()) if condition else None
        if re.fullmatch(r"(?:no|zero) (?:bonus|pay|reward)", line) and test:
            rules.append(Rule(test=test, veto=True))
            continue
        if m := re.fullmatch(rf"share\s*{NUM}\s+by\s+(.+)", line):
            rules.append(Rule(float(m[1].replace(",", "")), _metric(m[2], metrics, raw), test=test, shared=True))
            continue
        m = re.fullmatch(rf"(pay|reward|minus|deduct|take)\s*{NUM}(?:\s+(?:per|for each|for every)\s+(.+?))?(?:,?\s+up to\s*{NUM})?", line)
        if not m:
            raise PlanError(f'I can\'t read "{raw.strip()}". Try "pay 5 per ticket closed", "minus 10 per complaint" '
                            f'or "no bonus if complaints > 3".')
        sign = 1 if m[1] in ("pay", "reward") else -1
        rules.append(Rule(sign * float(m[2].replace(",", "")), _metric(m[3], metrics, raw) if m[3] else None,
                          float(m[4].replace(",", "")) if m[4] and sign > 0 else None, test))
    if not rules:
        raise PlanError("The plan is empty.")
    return Plan(rules)
