# Bonus Bug: documentation

## The idea

"When a measure becomes a target, it ceases to be a good measure" is known as Goodhart's law. Everyone who has run a bonus plan has met it, usually after launch. Security teams attack their own systems first. This does the same for a bonus plan.

## How it works

1. **A workplace** is a list of things a worker can do with a day. Each has what it produces in the numbers you measure, what it is really worth to you, how much effort it takes, and sometimes a limit on days. Some good work, like training a colleague, shows up in no number at all.
2. **A plan** is a few lines of text, read by `parse`.
3. **The attack** tries every way of sharing ten days between the actions, between 286 and 7,546 per workplace. It keeps the best-paid one. Between equals it takes the least effort, then the least value to you.
4. **The comparison** is with the way of spending ten days that is worth most to you.
5. **The verdict.** The plan holds if the best-paid way delivers at least 70% of that value.

Because it tries everything, no cheat that exists in the model is missed. A test checks that random plans and random workers never beat it.

## Writing a plan

| Rule | Example |
|---|---|
| Pay for each | `pay 5 per ticket closed` |
| Take away for each | `minus 10 per complaint` |
| One-off | `pay 500 if tickets closed > 40` |
| Limit | `pay 5 per ticket closed, up to 200` |
| Condition | `pay 5 per ticket closed if complaints < 3` |
| One pot for the team | `share 1000 by tickets closed` |
| Lose everything | `no bonus if tickets reopened > 10% of tickets closed` |

`reward` means `pay`, and `deduct` means `minus`. "More than", "at least", "below" and similar words work too. Pay never goes below zero. In a shared pot, the others are assumed to do the job well, except in the team simulation. A line it can't read is refused with an example, never skipped.

## Your own workplace

```json
{"name": "Clinic", "worker": "doctor", "money": "$", "plan": "pay 20 per patient seen",
 "want": "Patients who get better.",
 "actions": [
  {"name": "see patients properly", "effort": 3, "value": 10, "makes": {"patients seen": 8}},
  {"name": "rush every visit", "effort": 1, "value": -4, "makes": {"patients seen": 20, "return visits": 9}}]}
```

The most useful step is filling in the list: ask the people who do the job how they would cheat.

`"team": 10` sets the size of the team.

## What the plan relies on

`bonusbug/stress.py` asks three questions about a plan that holds.

| Question | Method |
|---|---|
| How much of a number must someone make up to break it? | Add a day that makes only this number, takes little effort and is worth nothing. Search for the smallest amount, up to ten times a good day |
| How much of a bad number must stay hidden to break it? | Lower that number for everyone in steps of 10% |
| Which single guess breaks it first? | Change one number at a time, a little more each round, up to double or half |

**The share to catch** assumes that a day of faking makes three times a good day, and that a person who is caught gets nothing. Then faking stops paying once `catch > 1 - best useful pay / best faked pay`.

A test adds the cheat to the workplace for real and checks that the plan breaks at the reported amount, and holds at 80% of it.

## The AI that looks for cheats

`bonusbug/adversary.py` runs in rounds:

1. **The finder** gets the workplace, the plan, the numbers that the plan relies on, and what was tried before. It returns names of cheats, and no numbers.
2. **The judge** gets the workplace and one name. It doesn't see the plan and isn't told why it is asked. It says whether this is possible, and what a day of it produces.
3. **The engine** checks the answer. Unknown numbers, negative ones, and more than twenty times the best known day are refused. The new cheat is then combined with every listed way to spend a day. New cheats are not combined with each other, because that would mean millions of schedules.

The two calls are separate because a finder that also sets the numbers can win by exaggerating. For more independence, use another model with `--judge`. `--save` writes the workplace with up to three of the cheats that break the plan to a file, so that a person can review it.

Your command gets the prompt on standard input. The prompt contains your workplace and your plan, so choose a model you trust with them.

## The team

`bonusbug/team.py` starts with ten people who do the job well. Each month, everyone hears what three colleagues earn. With a chance of 5%, a person also works out the best trick alone. People switch to whatever pays more. Before they start to cheat, the raise must be big enough: 30% never do it, and the others need half their honest pay on average, some much less and some much more. The result is the average of 20 runs.

"Cheating" means delivering less than 70% of what was possible.

## Tests for incentives

`python -m bonusbug.check` reads files that end in `.plan.json`. Each case has a `name`, a `workplace`, a `plan` or a `reward`, and `expect`:

| Check | Passes if |
|---|---|
| `"holds": true` | The best-paid worker delivers at least 70% |
| `"never": [actions]` | None of these is part of the best-paid ten days |
| `"never makes": [numbers]` | The best-paid ten days make none of these |
| `"relies only on": [numbers]` | No other number breaks the plan when made up, at up to three times a good day |
| `"pays the good worker": 1000` | The worker you want earns at least this |
| `"holds when numbers are wrong": 0.7` | It holds in this share of 200 tries with every number wrong by up to 30% |
| `"useful after a year": 0.7` | The simulated team still delivers this share |

A misspelled check or action is an error, because it would always pass. The exit code is 0 if everything passes, 1 if a test fails and 2 if a file can't be read.

`"reward": "rewards.py:name"` runs that Python file and calls the function with the numbers one episode made. Only use files you trust.

## Can it warn about a hidden cheat?

`python -m evals.unseen` hides each listed cheat in turn and looks for plans that hold only while it is hidden. The README has the results. With `--ai`, a model gets one plan for each hidden cheat, and the eight strongest plans I know. It runs the finder and the judge for each, in up to two rounds of four ideas. It also checks the judge with eight impossible days and eight useful ones.

`evals/claude.json` holds one full run with Claude, from December 2026: every idea, number and refusal. An earlier run of the first part, without the eight strongest plans, also gave 13 of 13. Whether a hidden cheat was found again is my own reading of the ideas. A model may also know some of these cases from its training.

## The files

| File | What it does |
|---|---|
| `bonusbug/plan.py` | The plan language: `parse`, `Plan`, `Rule`, `Test`, `PlanError` |
| `bonusbug/attack.py` | `Workplace` with `attack`, `patches` and `robustness`, and `Result` |
| `bonusbug/stress.py`, `team.py`, `adversary.py`, `check.py` | Described above |
| `bonusbug/web.py` | Entry points for the browser page |
| `bonusbug/__main__.py` | Command line |
| `workplaces/*.json` | The eight workplaces. `real` holds the source of a real case |
| `examples/` | Tests for four plans and two AI rewards |
| `evals/unseen.py` | The test with hidden cheats |
| `evals/claude.json` | The answers of a real model |
| `survey.py` | Counts how many simple plans hold |
| `build_docs.py` | Copies the engine and data into `docs/`. A test fails if the copy is out of date |

## Suggested lines

`patches` adds one line at a time, attacks again, and keeps up to three that help most. It is a search, not advice: a line can work in the model for a strange reason.

## Design decisions

- **Try everything instead of training an agent.** The space is small enough, the answer is exact, and it takes a fraction of a second.
- **No plan is called safe.** The page says "it holds" and shows how often it holds when the numbers are wrong.
- **70%, not 100%.** Good work that shows in no number can't be paid for by a formula. That is a finding, not a flaw.

## What I would add next

1. Workplaces built with people who do those jobs.
2. The hidden-cheat test with several models, and people who judge the ideas.
3. Teams that agree on a cheat together.
