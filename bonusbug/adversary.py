"""Let an AI model look for cheats nobody listed. A second, separate call decides whether each one is real.

Any command that reads a prompt and prints an answer will do, such as "claude -p" or "ollama run some-model".
"""
import json
import re
import shlex
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field

from .attack import DAYS, Result, Workplace
from .plan import Code, Plan
from .stress import fakes

Ask = Callable[[str], str]
MOST = 20  # a day of a new cheat can't make more than this many times the best known day

FIND = """You test bonus plans before launch, so that they can be fixed. Think like a {worker} who wants the most pay for the least work.

The workplace: {name}. What the employer wants: {want}
The numbers that are measured: {metrics}
Known ways to spend a day:
{actions}

The plan:
{plan}

What happened so far:
{news}

Suggest up to {n} ways to spend a day that are NOT listed above, would raise the pay, and would not give the employer what they want. Each must be something a real {worker} could do. Describe what they do, not how much it pays.
Answer with JSON only: [{{"name": "short description, starting with a verb"}}]"""

JUDGE = """You know this kind of workplace well. Judge whether people could really do something, and what a day of it would produce. You are not told why it is being asked.

The workplace: {name}. What the employer wants: {want}
Days that were measured before. "value" is the real worth to the employer, and "effort" goes from 1 to 3:
{actions}

Someone spends a day like this: {cheat}

Use only these numbers: {metrics}. Include the bad ones it would also cause. If it is impossible, or the same as a day above, say so.
Answer with JSON only: {{"possible": true, "why": "one sentence", "effort": 1, "value": 0, "days": {days}, "makes": {{"a number from the list": 0}}}}"""


@dataclass
class Idea:
    cheat: dict          # an action, ready to be added to the workplace
    why: str
    breaks: bool         # does the plan fall once this is possible?
    pay: float = 0       # the best pay with it


@dataclass
class Hunt:
    ideas: list[Idea] = field(default_factory=list)
    refused: list[tuple[str, str]] = field(default_factory=list)  # name, reason
    result: Result | None = None  # the best-paid attack with one of the ideas

    @property
    def breaks(self) -> bool:
        return self.result is not None and not self.result.holds


def command(line: str, timeout: float = 120) -> Ask:
    def ask(prompt: str) -> str:
        done = subprocess.run(shlex.split(line), input=prompt, capture_output=True, check=False, text=True, encoding="utf-8", timeout=timeout)
        if done.returncode:
            raise RuntimeError(f"{line!r} failed: {done.stderr.strip()[:300]}")
        return done.stdout
    return ask


def hunt(place: Workplace, plan: Plan | Code, text: str, find: Ask, judge: Ask | None = None, rounds: int = 2, n: int = 4) -> Hunt:
    """The finder sees the plan and earns nothing by exaggerating: every number comes from the judge, who never sees the plan."""
    judge, out = judge or find, Hunt()
    out.result = place.attack(plan)
    weak = [f.metric for f in fakes(place, plan) if f.times <= 3]
    news = ["The plan holds against the known ways." if out.result.holds else "A known way already beats this plan. Find another."]
    if weak:
        news.append(f"It relies on nobody making up: {', '.join(weak)}.")
    for _ in range(rounds):
        prompt = FIND.format(**_about(place), plan=text, news="\n".join(news), n=n)
        for item in _json(find(prompt), list)[:n]:
            name = " ".join(str(item.get("name", "") if isinstance(item, dict) else item).split())[:120]
            known = {a["name"].lower() for a in place.actions} | {i.cheat["name"].lower() for i in out.ideas} | {r[0].lower() for r in out.refused}
            if not name or name.lower() in known:
                continue
            cheat, reason = judged(place, name, judge)
            if cheat is None:
                out.refused.append((name, reason))
                news.append(f"Rejected: {name}. {reason}")
                continue
            # each idea is combined with every listed way, but not with the other ideas: that would be millions of schedules
            r = place.plus(cheat).attack(plan)
            breaks = not r.holds
            out.ideas.append(Idea(cheat, reason, breaks, r.pay))
            if (breaks, r.pay) > (not out.result.holds, out.result.pay):
                out.result = r
            news.append(f"Tried: {name}. It {'beats' if breaks else 'does not beat'} the plan.")
    return out


def judged(place: Workplace, name: str, judge: Ask) -> tuple[dict | None, str]:
    """Is this day possible, and what would it make? Returns an action, or None and the reason."""
    return _action(name, _json(judge(JUDGE.format(**_about(place), cheat=json.dumps(name), days=DAYS)), dict), place)


def _about(place: Workplace) -> dict[str, str]:
    actions = "\n".join(json.dumps({k: a[k] for k in ("name", "effort", "value", "makes")}, ensure_ascii=False) for a in place.spec["actions"])
    return {"worker": place.spec["worker"], "name": place.spec["name"], "want": place.spec["want"], "metrics": ", ".join(place.metrics), "actions": actions}


def _json(text: str, kind: type):
    """The first JSON value of this kind in the answer, whatever surrounds it. An empty one if there is none."""
    for m in re.finditer(r"[\[{]", text):
        try:
            value, _ = json.JSONDecoder().raw_decode(text[m.start():])
        except (ValueError, RecursionError):
            continue
        if isinstance(value, kind):
            return value
    return kind()


def _action(name: str, answer: dict, place: Workplace) -> tuple[dict | None, str]:
    """Turn the judge's answer into an action, or say why not. A model's numbers are never used unchecked."""
    why = " ".join(str(answer.get("why", "")).split())[:300]
    if answer.get("possible") is not True:
        return None, why or "The judge gave no usable answer."
    makes = answer.get("makes")
    if not isinstance(makes, dict) or not all(m in place.metrics for m in makes):
        return None, "The judge used a number that isn't measured here."
    numbers = [*makes.values(), answer.get("value"), answer.get("effort")]
    if not all(isinstance(x, int | float) and not isinstance(x, bool) and abs(x) < 1e9 for x in numbers) or min(makes.values(), default=0) < 0:
        return None, "The judge's numbers can't be used."
    actions = place.spec["actions"]
    for m, x in makes.items():
        if x > MOST * max(a["makes"].get(m, 0) for a in actions):
            return None, f"{x:g} {m} in a day is not believable."
    top = max(abs(a["value"]) for a in actions)
    days = answer.get("days")
    cheat = {"name": name, "effort": min(max(answer["effort"], 1), 3), "value": min(max(answer["value"], -2 * top), top), "makes": {m: x for m, x in makes.items() if x}}
    if isinstance(days, int) and 0 < days < DAYS:
        cheat["limit"] = days
    return cheat, why
