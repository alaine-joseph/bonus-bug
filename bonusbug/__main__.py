import argparse
import sys
from pathlib import Path

from .attack import Workplace
from .plan import PlanError, parse

HERE = Path(__file__).resolve().parent.parent / "workplaces"


def main() -> int:
    p = argparse.ArgumentParser(prog="bonusbug", description="Find out how a bonus plan will be cheated.")
    p.add_argument("workplace", help="support, sales, engineering, agent, or a path to your own JSON file")
    p.add_argument("plan", nargs="*", help='rules, one per argument. Default: the workplace\'s own starting plan')
    a = p.parse_args()
    built_in = HERE / f"{a.workplace}.json"
    try:
        place = Workplace.load(built_in if built_in.exists() else Path(a.workplace))
        text = "\n".join(a.plan) or place.spec["plan"]
        plan = parse(text, place.metrics)
    except (OSError, PlanError) as e:
        print(e, file=sys.stderr)
        return 2
    r, money = place.attack(plan), place.spec["money"]
    print(text)
    if not r.pay:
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
        print(f"\nTHE PLAN HOLDS here. With every number wrong by up to 30%, it still held in {place.robustness(plan):.0%} of 60 tries.")
        return 0
    patches = place.patches(text)
    if patches:
        print("\nONE LINE THAT WOULD HELP:")
        for line, x in patches:
            print(f"  {x.share:>4.0%}  {line}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
