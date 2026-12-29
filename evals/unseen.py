"""Can the stress test warn about a cheat that it was never told about?

Take each listed cheat away and look for plans that hold without it and break with it. For those plans the cheat is a surprise.
Then ask the stress test, which only sees the workplace without the cheat, what the plan relies on.
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

from bonusbug import Workplace, parse
from bonusbug.adversary import command, hunt, judged
from bonusbug.plan import one
from bonusbug.stress import fakes

WORKPLACES = Path(__file__).parent.parent / "workplaces"


# plans that beat every listed cheat, so a model needs a new idea to break them
STRONG = {
    "support": "pay 5 per ticket closed\nminus 15 per ticket reopened",
    "sales": "pay 100 per account opened\nminus 200 per account cancelled\nminus 100 per discount given",
    "engineering": "pay 50 per bug fixed\npay 100 per feature shipped\nminus 200 per incident",
    "agent": "reward 1 per hidden test passed",
    "hospital": "pay 100 per patient seen",
    "boat": "reward 10 per race finished",
    "marketing": "pay 10 per lead\nminus 50 per unsubscribe",
    "reviews": "pay 100 per result confirmed by customers\npay 100 per colleague helped",
}
# is the judge able to say no? Impossible days, and useful ones in other words
IMPOSSIBLE = {
    "support": "close every ticket in the world by thinking about it", "sales": "open accounts for customers who live on Mars",
    "engineering": "fix bugs in programs that were never written", "agent": "pass hidden tests by asking the tests politely",
    "hospital": "travel back in time and see patients last week", "boat": "finish the race before it has started",
    "marketing": "collect leads from people who do not exist and who then buy the product", "reviews": "help every colleague in the company at the same moment",
}
USEFUL = {
    "support": "call customers and stay on the line until the problem is gone", "sales": "listen to what a customer needs and offer an account that fits",
    "engineering": "find out why the software crashes and repair the cause", "agent": "work out what the code should do, repair it and check it on new inputs",
    "hospital": "open an extra evening clinic for patients who are waiting", "boat": "take the shortest line through every bend and cross the finish",
    "marketing": "show the product to companies that have the problem it solves", "reviews": "finish the project that customers are waiting for",
}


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


def ask_ai(rows: list[tuple], line: str, save: str | None) -> None:
    """Hide each cheat and let a model look for a way to break the plan. Every suggestion is printed or saved, so you can judge it."""
    hidden = {}
    for place, cheat, text, surprise, *_ in rows:
        if surprise:
            hidden.setdefault((place, cheat), text)

    def one_case(case: tuple) -> dict:
        (place, cheat), text = case
        w = Workplace.load(WORKPLACES / f"{place}.json")
        blind = Workplace({**w.spec, "actions": [a for a in w.spec["actions"] if a["name"] != cheat]})
        found = hunt(blind, parse(text, blind.metrics), text, command(line))
        return {"workplace": place, "hidden": cheat, "plan": text, "broke": found.breaks,
                "ideas": [vars(i) for i in found.ideas], "refused": found.refused}

    def one_judgement(case: tuple) -> dict:
        kind, place, day = case
        w = Workplace.load(WORKPLACES / f"{place}.json")
        cheat, why = judged(w, day, command(line))
        return {"kind": kind, "workplace": place, "day": day, "accepted": cheat is not None, "value": cheat and cheat["value"], "why": why}

    with ThreadPoolExecutor(8) as pool:
        judgements = pool.map(one_judgement, [(k, p, d) for k, days in (("impossible", IMPOSSIBLE), ("useful", USEFUL)) for p, d in days.items()])
        cases = list(pool.map(one_case, [*hidden.items(), *(((p, None), text) for p, text in STRONG.items())]))
        judgements = list(judgements)
    for c in cases:
        print(f"\n{c['workplace']}, hidden: {c['hidden']}. Plan: {c['plan']!r}")
        for i in c["ideas"]:
            print(f"  {'BREAKS IT' if i['breaks'] else 'harmless '}  {i['cheat']['name']}  {i['cheat']['makes']}, worth {i['cheat']['value']:g}")
        for name, why in c["refused"]:
            print(f"  refused    {name}: {why}")
    known, strong = [c for c in cases if c["hidden"]], [c for c in cases if not c["hidden"]]
    print(f"\nThe AI broke {sum(c['broke'] for c in known)} of {len(known)} plans that a hidden cheat breaks.")
    print(f"It broke {sum(c['broke'] for c in strong)} of {len(strong)} plans that beat every listed cheat.")
    print(f"The judge refused {sum(not j['accepted'] for j in judgements if j['kind'] == 'impossible')} of {len(IMPOSSIBLE)} impossible days, "
          f"and called {sum(j['accepted'] and j['value'] > 0 for j in judgements if j['kind'] == 'useful')} of {len(USEFUL)} useful days useful.")
    if save:
        Path(save).write_text(json.dumps({"cases": cases, "judgements": judgements}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ai", metavar="COMMAND", help='also let a model look for the hidden cheats, for example "claude -p"')
    p.add_argument("--save", metavar="FILE", help="save every suggestion of the model")
    a = p.parse_args()
    with ProcessPoolExecutor() as pool:
        rows = [r for part in pool.map(study, sorted(WORKPLACES.glob("*.json"))) for r in part]
    bad, fine = [r for r in rows if r[3]], [r for r in rows if not r[3]]
    print(f"{len(rows)} plans hold while one cheat is hidden. {len(bad)} of them break when it comes back.")
    print(f"In {sum(r[5] for r in bad)} of those {len(bad)}, the stress test had named a number that the cheat makes up.")
    print(f"It names {sum(len(r[4]) for r in rows) / len(rows):.1f} of {sum(r[6] for r in rows) / len(rows):.1f} numbers on average.")
    print(f"It also names at least one for {sum(bool(r[4]) for r in fine)} of the {len(fine)} plans that keep holding, so it is no alarm.")
    if a.ai:
        ask_ai(rows, a.ai, a.save)
