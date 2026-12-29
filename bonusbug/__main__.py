import argparse
import json
import subprocess
import sys

from .adversary import command, hunt
from .attack import Workplace
from .check import find_workplace, load_reward
from .plan import Code, Plan, PlanError, parse
from .stress import fakes, hidden, interval, tipping
from .team import spread


def show_stress(place: Workplace, plan: Plan | Code) -> None:
    print("\nWHAT THIS PLAN RELIES ON:")
    for f in fakes(place, plan):
        if f.times <= 3:
            print(f"  Nobody can make up {f.per_day:.1f} {f.metric} a day. If they could make up {3 * f.good_day:g}, you would have to catch {f.catch:.0%} of them.")
    for h in hidden(place, plan):
        if h.part < 1:
            print(f"  No more than {h.part:.0%} of {h.metric} stay unreported.")
    if t := tipping(place, plan):
        print(f"  Its most fragile number: for \"{t.action}\", {t.what} is {t.was:g}. The plan breaks at {t.breaks_at:.3g}.")


def show_team(place: Workplace, plan: Plan | Code) -> None:
    months = spread(place, plan)
    print(f"\nA TEAM OF {place.team} THAT TALKS ABOUT PAY:\n  month  cheating  value to you  average pay")
    for i in (0, 3, 6, 12):
        m = months[i]
        print(f"  {i:>5}  {m.cheating:>8.0%}  {m.value:>12.0%}  {place.spec['money']}{m.pay:,.0f}")


def show_hunt(place: Workplace, plan: Plan | Code, text: str, a: argparse.Namespace) -> bool:
    found = hunt(place, plan, text, command(a.ai), command(a.judge) if a.judge else None, a.rounds)
    print("\nCHEATS SUGGESTED BY THE AI. The numbers are a model's guesses, so check them:")
    for i in found.ideas:
        print(f"  {'BREAKS IT' if i.breaks else 'harmless '}  {i.cheat['name']}  {json.dumps(i.cheat['makes'])}, worth {i.cheat['value']:g} a day")
    for name, why in found.refused:
        print(f"  refused    {name}: {why}")
    if not found.ideas and not found.refused:
        print("  None. The answer could not be read, or it held only known ways.")
    if a.save:
        with open(a.save, "w", encoding="utf-8") as f:
            best = sorted((i for i in found.ideas if i.breaks), key=lambda i: -i.pay)[:3]
            json.dump({**place.spec, "actions": place.spec["actions"] + [i.cheat for i in best]}, f, indent=1, ensure_ascii=False)
        print(f"  Saved the workplace with {len(best)} of the cheats that break it in {a.save}.")
    return found.breaks


def main() -> int:
    p = argparse.ArgumentParser(prog="bonusbug", description="Find out how a bonus plan will be cheated.")
    p.add_argument("workplace", help="a name from workplaces/, such as support, or a path to your own JSON file")
    p.add_argument("plan", nargs="*", help="rules, one per argument. Default: the workplace's own starting plan")
    p.add_argument("--reward", metavar="FILE.py:FUNCTION", help="test a reward written in Python. This runs the file")
    p.add_argument("--stress", action="store_true", help="show what the plan relies on")
    p.add_argument("--team", action="store_true", help="simulate a year in a team that copies what pays")
    p.add_argument("--ai", metavar="COMMAND", help='let a model suggest new cheats, for example "claude -p"')
    p.add_argument("--judge", metavar="COMMAND", help="another model to judge them. Default: the same command, asked separately")
    p.add_argument("--rounds", type=int, default=2, help="how often the AI may try again (default 2)")
    p.add_argument("--save", metavar="FILE", help="save the workplace with up to three of the cheats that break the plan")
    a = p.parse_args()
    if (a.judge or a.save) and not a.ai:
        p.error("--judge and --save need --ai")
    try:
        place = find_workplace(a.workplace)
        text = "\n".join(a.plan) or place.spec["plan"]
        plan = parse(text, place.metrics)
        if a.reward:
            plan = load_reward(a.reward)
            with open(a.reward.rpartition(":")[0], encoding="utf-8") as f:
                text = f.read()
        r, money = place.attack(plan), place.spec["money"]
        print(a.reward or text)
        if r.pay <= 0:
            print("\nThis plan pays nobody, so it changes nothing.")
            return 1
        print(f"\nTHE BEST-PAID {place.spec['worker'].upper()} EARNS {money}{r.pay:,.0f} AND WILL:")
        for name, days in r.spent:
            print(f"  {days:>2} days  {name}")
        print(f"You get {r.share:.0%} of the value you could have had." if r.value > 0 else
              "You get nothing useful." if r.value == 0 else "You would be better off if they did nothing.")
        print(f"\nTHE ONE YOU WANTED EARNS {money}{r.honest_pay:,.0f}:")
        for name, days in r.honest_spent:
            print(f"  {days:>2} days  {name}")
        if r.holds:
            low, high = interval(share := place.robustness(plan), 60)
            print(f"\nTHE PLAN HOLDS here. With every number wrong by up to 30%, it still held in {share:.0%} of 60 tries (95% interval: {low:.0%} to {high:.0%}).")
        elif not a.reward and (patches := place.patches(text)):
            print("\nONE LINE THAT WOULD HELP:")
            for line, x in patches:
                print(f"  {x.share:>4.0%}  {line}")
        if a.stress:
            if r.holds:
                show_stress(place, plan)
            else:
                print("\nThe stress test is for plans that hold. This one is already broken.")
        if a.team:
            show_team(place, plan)
        broken = show_hunt(place, plan, text, a) if a.ai else False
    except (OSError, PlanError, RuntimeError, subprocess.TimeoutExpired) as e:
        print(e, file=sys.stderr)
        return 2
    return 0 if r.holds and not broken else 1


if __name__ == "__main__":
    sys.exit(main())
