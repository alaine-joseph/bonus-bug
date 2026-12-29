"""Tests for bonus plans: a file that says what must never pay, for people and for CI.

    python -m bonusbug.check examples/
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

from .attack import Workplace
from .plan import Code, Plan, PlanError, parse
from .stress import fakes
from .team import spread

BUILT_IN = Path(__file__).resolve().parent.parent / "workplaces"
EXPECT = {"holds", "never", "never makes", "relies only on", "pays the good worker", "holds when numbers are wrong", "useful after a year"}


def find_workplace(name: str, near: Path = Path()) -> Workplace:
    for path in (near / name, BUILT_IN / f"{name}.json"):
        if path.is_file():
            return Workplace.load(path)
    raise PlanError(f"There is no workplace {name!r}. Built in: {', '.join(sorted(f.stem for f in BUILT_IN.glob('*.json')))}.")


def load_reward(where: str, near: Path = Path()) -> Code:
    """"rewards.py:reward" is the function `reward` in that file. This runs the file."""
    file, _, name = where.rpartition(":")
    path = near / file
    if not file or not path.is_file():
        raise PlanError(f'I can\'t find {where!r}. Write it as "rewards.py:reward".')
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not callable(getattr(module, name, None)):
        raise PlanError(f"{file} has no function {name!r}.")
    return Code(getattr(module, name))


def failures(place: Workplace, plan: Plan | Code, expect: dict) -> list[str]:
    if unknown := set(expect) - EXPECT:
        raise PlanError(f"I don't know the check {min(unknown)!r}. You can use: {', '.join(sorted(EXPECT))}.")
    names = {a["name"] for a in place.actions}
    if wrong := [n for n in expect.get("never", []) if n not in names] + [m for m in [*expect.get("never makes", []), *expect.get("relies only on", [])] if m not in place.metrics]:
        raise PlanError(f"{wrong[0]!r} isn't in this workplace, so the check would always pass.")
    r, out = place.attack(plan), []
    did = {name for name, _ in r.spent}
    if expect.get("holds") and not r.holds:
        out.append(f"the best-paid {place.spec['worker']} delivers {r.share:.0%} of what was possible: {', '.join(f'{d} days {n}' for n, d in r.spent)}")
    out += [f"the best pay goes to: {n}" for n in expect.get("never", []) if n in did]
    out += [f"the best-paid week makes {r.made[m]:g} {m}" for m in expect.get("never makes", []) if r.made[m] > 0]
    if "relies only on" in expect and not r.holds:
        out.append("it is already broken, so it relies on nothing")
    elif "relies only on" in expect:
        out += [f"it breaks if someone can make up {f.per_day:.1f} {f.metric} a day" for f in fakes(place, plan) if f.times <= 3 and f.metric not in expect["relies only on"]]
    if r.honest_pay < expect.get("pays the good worker", 0):
        out.append(f"the worker you want earns only {r.honest_pay:,.0f}")
    if (least := expect.get("holds when numbers are wrong", 0)) and (got := place.robustness(plan, tries=200)) < least:
        out.append(f"with every number wrong by up to 30%, it holds in {got:.0%} of 200 tries, not {least:.0%}")
    if (least := expect.get("useful after a year", 0)) and (got := spread(place, plan)[-1].value) < least:
        out.append(f"after a year the simulated team delivers {got:.0%} of what was possible, not {least:.0%}")
    return out


def run(path: Path) -> list[tuple[str, list[str]]]:
    """Every case in one file, with what went wrong."""
    try:
        cases = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise PlanError(f"{path} is not valid JSON: {e}") from None
    out = []
    for case in cases if isinstance(cases, list) else [cases]:
        missing = [k for k in ("name", "workplace", "expect") if not case.get(k)] or ([] if ("plan" in case) != ("reward" in case) else ["plan or reward"])
        if missing:
            raise PlanError(f"{path}: a case needs {missing[0]!r}.")
        place = find_workplace(case["workplace"], path.parent)
        plan = load_reward(case["reward"], path.parent) if "reward" in case else parse("\n".join(case["plan"]), place.metrics)
        out.append((case["name"], failures(place, plan, case["expect"])))
    return out


def main() -> int:
    p = argparse.ArgumentParser(prog="bonusbug.check", description="Test bonus plans and reward functions.")
    p.add_argument("paths", nargs="+", type=Path, help="*.plan.json files, or folders with them")
    files = [f for x in p.parse_args().paths for f in (sorted(x.rglob("*.plan.json")) if x.is_dir() else [x])]
    good = bad = 0
    try:
        for f in files:
            for name, wrong in run(f):
                good, bad = good + (not wrong), bad + bool(wrong)
                print(f"{'FAIL' if wrong else 'ok  '}  {name}")
                for line in wrong:
                    print(f"        {line}")
    except (OSError, PlanError) as e:
        print(e, file=sys.stderr)
        return 2
    if not good + bad:
        print("No tests found. Name the files something.plan.json.", file=sys.stderr)
        return 2
    print(f"\n{good} passed, {bad} failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
