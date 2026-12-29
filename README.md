# Bonus Bug

**You test your software before launch. Did you test your bonus plan?**

Pay support staff per ticket closed and tickets get closed, solved or not. Pay a bank branch per account opened and accounts get opened, wanted or not. Bonus Bug puts a simulated employee in front of your plan, tries every way they could spend ten days, and shows you what the best-paid one would do. Then you patch the plan and launch it again.

**[Write a plan it can't cheat](https://alaine-joseph.github.io/bonus-bug/)**: a support desk, a bank branch, a hospital waiting list, a software team, an AI boat race and an AI coding agent. Three of them are based on [real cases](CASE-STUDIES.md).

```
pay 5 per ticket closed

THE BEST-PAID SUPPORT AGENT EARNS $1,500 AND WILL:
  10 days  close tickets without solving them
You would be better off if they did nothing.

THE ONE YOU WANTED EARNS $210:
   7 days  solve problems properly
   3 days  train a new colleague
```

## The part about AI

AI models trained with rewards have the same problem, called reward hacking. The AI coding agent shows it:

1. `reward 1 per test passed`: the agent deletes the failing tests.
2. Add `minus 5 per test deleted`: it stops, and writes code that only fools the test.
3. Add `pay 5 per hidden test passed`: it fixes the code.

Closing one loophole moved the cheat to another. Measuring something it couldn't fake ended it.

## Run it

```bash
git clone https://github.com/alaine-joseph/bonus-bug && cd bonus-bug
pip install -e ".[dev]"
python -m bonusbug support "pay 5 per ticket closed" "minus 15 per ticket reopened"
```

No dependencies. It exits with 1 if the plan can be cheated. To test your own workplace, copy a file from `workplaces/` and pass its path.

## What it found

In these six workplaces (`python survey.py`):

| Plans | How many hold |
|---|---|
| Pay for one number | 4 of 24 |
| Pay for one number, with one penalty | 33 of 219 |

A plan holds if the best-paid worker still delivers at least 70% of the value that was possible.

## Where it fails

- **I invented the workplaces and their numbers.** The results show how plans break. They are not measurements of real companies.
- **It only knows the cheats someone listed.** It finds every combination of them and nothing outside them. A plan that holds here isn't proven safe.
- It assumes one worker who cares about pay first and effort second. Most people are better than that.
- To answer the first point in part, it re-tests a plan that holds with every number wrong by up to 30%. The example plan above still held in 82% of 60 tries.

## Has this been done before?

There are many tools that calculate what a bonus plan will cost, several projects that test AI agents for reward hacking, and simulators that look for exploits in games. I didn't find one that attacks an employee bonus plan before launch. If you know of one, please open an issue.

More detail: [DOCUMENTATION.md](DOCUMENTATION.md). MIT licence.
