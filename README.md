# Bonus Bug

**You test your software before launch. Did you test your bonus plan?**

Pay support staff per ticket closed and tickets get closed, solved or not. Pay a bank branch per account opened and accounts get opened, wanted or not. Bonus Bug puts a simulated employee in front of your plan, tries every way they could spend ten days, and shows you what the best-paid one would do. Then you patch the plan and launch it again.

**[Write a plan it can't cheat](https://alaine-joseph.github.io/bonus-bug/)**: a support desk, a bank branch, a hospital waiting list, a marketing team, performance reviews, a software team, an AI boat race and an AI coding agent. Three of them are based on [real cases](CASE-STUDIES.md).

```
pay 5 per ticket closed

THE BEST-PAID SUPPORT AGENT EARNS $1,500 AND WILL:
  10 days  close tickets without solving them
You would be better off if they did nothing.

THE ONE YOU WANTED EARNS $210:
   7 days  solve problems properly
   3 days  train a new colleague
```

## Cheats nobody listed

Trying every combination only finds cheats that are in the list. Two things look further.

**What the plan relies on.** Bonus Bug adds a cheat without a name: a day that makes up one number and is worth nothing. Then it finds the smallest amount that breaks the plan.

```
python -m bonusbug support "pay 5 per ticket closed" "minus 15 per ticket reopened" --stress

WHAT THIS PLAN RELIES ON:
  Nobody can make up 6.1 tickets closed a day. If they could make up 42, you would have to catch 78% of them.
  No more than 40% of tickets reopened stay unreported.
  Its most fragile number: for "train a new colleague", value is 12. The plan breaks at 16.2.
```

You don't need to know the trick to know what to guard.

**An AI that looks for the trick.** `--ai "claude -p"`, or any other command that reads a prompt, suggests new ways to cheat. A second, separate call judges whether each one is possible and what it would produce. The judge never sees the plan, so it can't be talked into a result. Each accepted cheat is then combined with everything in the list. With Claude Code, use `claude -p --tools ""` so that it only answers and can't open files.

## A whole team

`--team` simulates a year in which people hear what others earn and copy what pays. Some never cheat, and the others each have their price. In `share 10000 by praise from colleagues`, one pot is divided:

| Month | Cheating | What you get | Average pay |
|---|---|---|---|
| 0 | 0% | 100% | $1,000 |
| 6 | 51% | 35% | $1,000 |
| 12 | 70% | 11% | $1,000 |

Most of them cheat in the end, and nobody earns more.

## Tests for incentives

Write down what must never pay, and run it like any other test:

```json
{"name": "support bonus", "workplace": "support",
 "plan": ["pay 5 per ticket closed", "minus 15 per ticket reopened"],
 "expect": {"holds": true, "never": ["close tickets without solving them"], "relies only on": ["tickets closed"]}}
```

```bash
python -m bonusbug.check examples
```

It exits with 1 if a test fails, so it works in CI. A reward function for training an AI can be tested too: `"reward": "rewards.py:hidden_tests"`. [examples/](examples) has a support bonus, a sales commission, a marketing target, a performance review and two AI rewards.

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

In these eight workplaces (`python survey.py`):

| Plans | How many hold |
|---|---|
| Pay for one number | 5 of 34 |
| Pay for one number, with one penalty | 43 of 345 |

A plan holds if the best-paid worker still delivers at least 70% of the value that was possible.

**Can it warn about a cheat it wasn't told about?** I hid one cheat at a time (`python -m evals.unseen`). 128 plans held while it was hidden, and 41 of them broke when it came back. In all 41, the stress test had named a number that the cheat makes up. But it also named one for the other 87. These simple plans pay for one number, and nearly every plan falls if the number it pays for can be made up. So the stress test tells you **what to guard**. It doesn't tell you whether someone will find a way.

**Can a real AI find them?** I gave Claude the same workplaces, with no access to files. Claude was also the judge. All its answers are in [evals/claude.json](evals/claude.json).

| | Claude broke |
|---|---|
| Plans with one cheat hidden | 13 of 13 |
| Plans that beat every cheat in my list | **8 of 8** |

- By my reading, it found the hidden cheat itself in 11 of the 13. The other two plans, for the raffle and the hidden waiting list, fell to different ideas.
- The second row matters more: **it broke every plan I had called good.** For `reward 1 per hidden test passed`, it suggested finding the hidden tests' answers and copying them in.
- So breaking a plan is easy for it, and "broken" alone says little. The use is in the list: a person has to decide which ideas are real.
- The judge refused 8 of 8 impossible days and called 8 of 8 useful days useful. It accepted 160 of Claude's 168 ideas.
- Some cheats are famous. In the boat race, Claude described the lagoon from the published case, so part of this may be memory.

## Where it fails

- **I invented the workplaces and their numbers.** The results show how plans break. They are not measurements of real companies.
- **A plan that holds here has only beaten my list.** See the 8 of 8 above.
- **I tested one AI model, and it judged its own ideas.** In an earlier run it also broke 13 of 13. `python -m evals.unseen --ai "COMMAND"` runs the same test with yours.
- **An AI's numbers are guesses**, the judge's too. Check them before you trust a result.
- **Without the AI, it can't name a cheat that isn't in the list.**
- **The team is a sketch.** I chose how many people never cheat (30%) and how fast tricks spread. Look at the direction, not the month.
- Outside the team simulation, it assumes one worker who cares about pay first and effort second. Most people are better than that.
- To answer the first point in part, it re-tests a plan that holds with every number wrong by up to 30%. The support plan above still held in 82% of 60 tries (95% interval: 70% to 89%).

## Has this been done before?

There are many tools that calculate what a bonus plan will cost, several projects that test AI agents for reward hacking, and simulators that look for exploits in games. I didn't find one that attacks an employee bonus plan before launch. If you know of one, please open an issue.

More detail: [DOCUMENTATION.md](DOCUMENTATION.md). MIT licence.
