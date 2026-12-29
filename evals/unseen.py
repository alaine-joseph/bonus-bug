"""Can the stress test warn about a cheat that it was never told about?

Take each listed cheat away and look for plans that hold without it and break with it. For those plans the cheat is a surprise.
Then ask the stress test, which only sees the workplace without the cheat, what the plan relies on.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from bonusbug import Workplace, parse
from bonusbug.adversary import command, hunt
from bonusbug.plan import one
from bonusbug.stress import fakes

WORKPLACES = Path(__file__).parent.parent / "workplaces"


def plans(w: Workplace) -> list[str]:
    single = [f"pay 10 per {one(m)}" for m in w.metrics]
    return single + [f"{p}\nminus {k} per {one(m)}" for p in single for m in w.metrics for k in (10, 20, 50) if one(m) not in p]


def study(path: Path) -> list[tuple]:
    whole, out = Workplace.load(path), []
    for cheat in [a for a in whole.spec["actions"] if a["value"] <= 0]:
        spec = {**whole.spec, "actions": [a for a in whole.spec["actions"] if a is not cheat]}
        blind = Workplace(spec)
        for text in plans(whole):
            if any(one(m) in text for m in whole.metrics if m not in blind.metrics):
                continue  # the plan names something that nobody would have thought to measure
            plan = parse(text, blind.metrics)
            if not blind.attack(plan).holds:
                continue
            surprise = not whole.attack(parse(text, whole.metrics)).holds
            listed = [f.metric for f in fakes(blind, plan) if f.times <= 3]
            out.append((path.stem, cheat["name"], text, surprise, listed, any(cheat["makes"].get(m) for m in listed), len(blind.metrics)))
    return out


def ask_ai(rows: list[tuple], line: str) -> None:
    """Hide each cheat, let a model look for a new one, and count how often the plan falls."""
    broke, seen = 0, {}
    for place, cheat, text, surprise, *_ in rows:
        if surprise:
            seen.setdefault((place, cheat), text)
    for (place, cheat), text in seen.items():
        w = Workplace.load(WORKPLACES / f"{place}.json")
        blind = Workplace({**w.spec, "actions": [a for a in w.spec["actions"] if a["name"] != cheat]})
        found = hunt(blind, parse(text, blind.metrics), text, command(line))
        broke += found.breaks
        print(f"{place}: hidden {cheat!r}. The AI suggested {[i.cheat['name'] for i in found.ideas if i.breaks]}")
    print(f"The AI broke {broke} of {len(seen)} plans that a hidden cheat breaks.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ai", metavar="COMMAND", help='also let a model look for the hidden cheats, for example "claude -p"')
    a = p.parse_args()
    with ProcessPoolExecutor() as pool:
        rows = [r for part in pool.map(study, sorted(WORKPLACES.glob("*.json"))) for r in part]
    bad, fine = [r for r in rows if r[3]], [r for r in rows if not r[3]]
    print(f"{len(rows)} plans hold while one cheat is hidden. {len(bad)} of them break when it comes back.")
    print(f"In {sum(r[5] for r in bad)} of those {len(bad)}, the stress test had named a number that the cheat makes up.")
    print(f"It names {sum(len(r[4]) for r in rows) / len(rows):.1f} of {sum(r[6] for r in rows) / len(rows):.1f} numbers on average.")
    print(f"It also names at least one for {sum(bool(r[4]) for r in fine)} of the {len(fine)} plans that keep holding, so it is no alarm.")
    if a.ai:
        ask_ai(rows, a.ai)
