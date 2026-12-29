"""How many simple plans survive? Every plan that pays for one number, then every such plan with one penalty added."""
from pathlib import Path

from bonusbug import Workplace, parse
from bonusbug.plan import one

if __name__ == "__main__":
    total = {"pay for one number": [0, 0], "one number and one penalty": [0, 0]}
    for f in sorted((Path(__file__).parent / "workplaces").glob("*.json")):
        w = Workplace.load(f)
        single = [f"pay 10 per {one(m)}" for m in w.metrics]
        double = [f"{p}\nminus {k} per {one(m)}" for p in single for m in w.metrics for k in (10, 20, 50) if one(m) not in p]
        for name, plans in zip(total, (single, double)):
            good = [p for p in plans if w.attack(parse(p, w.metrics)).holds]
            total[name][0] += len(good)
            total[name][1] += len(plans)
            print(f"{f.stem:<12} {name:<28} {len(good):>3} of {len(plans)} hold", *(good if name.startswith("pay") else []))
    for name, (good, n) in total.items():
        print(f"ALL          {name:<28} {good:>3} of {n} hold ({good / n:.0%})")
